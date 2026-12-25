from typing import TYPE_CHECKING

from BaseClasses import Region
from Options import OptionError
from rule_builder.rules import And, CanReachLocation, CanReachRegion, False_, Has, HasAll
from worlds.sac.constants import (
    ALL_CASES,
    CASE_NAME_TO_CASE,
    CASE_NAME_TO_OPERATIVE,
    CASES_BY_OPERATIVE,
    KEYCARD_ITEMS,
    SKILL_POINTS_BY_NAME,
    VENDOR_CASES,
    VENDOR_ITEMS,
    WEAPONS,
    SACCases,
    SACClankGadgets,
    SACOperatives,
    enabled_mods,
)
from worlds.sac.constants.options import GoalOptions, SkillPointsOptions
from worlds.sac.locations import (
    ALIEN_CODE_LOCATIONS,
    ALL_ALIEN_CODES_EVENT,
    BASE_VENDOR_LOCATIONS,
    CASE_REGIONS,
    KEYCARD_LOCATIONS,
    RATCHET_CHALLENGE_LOCATIONS,
    SKILL_POINT_LOCATIONS,
    TREEHOUSE_LOCATIONS,
    create_nanotech_locations,
    create_ratchet_nanotech_locations,
    create_stealth_locations,
    create_weapon_level_locations,
)
from worlds.sac.options import GOAL_OPERATIVES
from worlds.sac.rules import VENDOR_REQUIREMENTS, CaseAccessRule, disabled_operatives, enabled_operatives

from .entities import SACItem, SACLocation

if TYPE_CHECKING:
    from .world import SecretAgentClankWorld

INDIVIDUAL_GOALS: tuple[int, ...] = (
    GoalOptions.DEFEAT_KLUNK, GoalOptions.QWARK_OPERA, GoalOptions.ALL_GADGETBOTS,
    GoalOptions.RATCHET_PRISON_ESCAPE, GoalOptions.THESE_ARE_THE_REAL_ADVENTURES_OF_CAPTAIN_QWARK,
    GoalOptions.ALIEN_CODES, GoalOptions.CHALICE_OF_POWER,
)
GOAL_TITLES: dict[int, str] = {
    GoalOptions.DEFEAT_KLUNK: "Defeat Klunk",
    GoalOptions.QWARK_OPERA: "Qwark Opera",
    GoalOptions.ALL_GADGETBOTS: "All Gadgetbots",
    GoalOptions.RATCHET_PRISON_ESCAPE: "Ratchet Prison Escape",
    GoalOptions.THESE_ARE_THE_REAL_ADVENTURES_OF_CAPTAIN_QWARK: "These Are the Real Adventures of Captain Qwark",
    GoalOptions.ALIEN_CODES: "All Alien Codes",
    GoalOptions.CHALICE_OF_POWER: "Collect the Chalice of Power",
}


def _picked_skill_points(world: "SecretAgentClankWorld") -> list[str]:
    """The picked skill points, minus any whose operative is disabled."""
    picked = (SKILL_POINTS_BY_NAME[name].location
              for name, amount in world.options.pick_and_mix_skill_points.value.items() if amount)
    return sorted(name for name in picked if SKILL_POINT_LOCATIONS[name].available(world.options))


def select_skill_points(world: "SecretAgentClankWorld") -> frozenset[str]:
    if world.using_ut:
        return frozenset(world.passthrough["selected_skill_points"])
    if world.options.skill_points == SkillPointsOptions.PICK_AND_MIX:
        eligible = _picked_skill_points(world)
    else:
        eligible = sorted(name for name, definition in SKILL_POINT_LOCATIONS.items()
                          if definition.available(world.options))
    count = world.options.random_skill_points.value
    if not world.options.skill_points or not count:
        return frozenset(eligible)
    if count > len(eligible):
        raise OptionError(
            f"{world.player_name}: Random Skill Points requests {count}, "
            f"but only {len(eligible)} are available with difficulty "
            f"{world.options.skill_points.current_key} and the enabled operatives. "
            "Lower Random Skill Points, raise the difficulty, or enable more operatives."
        )
    return frozenset(world.random.sample(eligible, count))


def _vendor_stock(world: "SecretAgentClankWorld", disabled: set[str]) -> set[str]:
    """Vendor locations this seed stocks, and sets the world's weapon mod catalog."""
    operatives = enabled_operatives(world.options)
    ng_plus = world.options.ng_plus.value

    def stocked(location: str) -> bool:
        return CASE_NAME_TO_OPERATIVE[VENDOR_CASES[location]] not in disabled

    if world.using_ut:
        saved_ids = world.passthrough["weapon_mod_ids"]
        world.weapon_mod_catalog = tuple(mod for mod in enabled_mods(operatives, ng_plus) if mod.mod_id in saved_ids)
    elif world.has_vendor:
        world.weapon_mod_catalog = tuple(mod for mod in enabled_mods(operatives, ng_plus) if stocked(mod.location))
    else:
        world.weapon_mod_catalog = ()
    if not world.has_vendor:
        return set()
    stock = {item.location for item in VENDOR_ITEMS
             if item.operative in operatives
             and BASE_VENDOR_LOCATIONS[item.location].available(world.options)
             and stocked(item.location)}
    stock.update(mod.location for mod in world.weapon_mod_catalog)
    if ng_plus:
        stock.update(weapon.titan_location for weapon in WEAPONS
                     if weapon.can_titan and weapon.operative in operatives and stocked(weapon.titan_location))
    return stock


def create_regions(world: "SecretAgentClankWorld") -> None:
    player = world.player
    multiworld = world.multiworld
    disabled = disabled_operatives(world)
    world.selected_skill_points = select_skill_points(world)
    world.has_vendor = any(
        case.operative not in disabled and not isinstance(VENDOR_REQUIREMENTS.get(case.name, False_()), False_)
        for case in ALL_CASES
    )
    vendor_stock = _vendor_stock(world, disabled)

    def enabled(definition) -> bool:
        if definition.name in SKILL_POINT_LOCATIONS:
            return definition.name in world.selected_skill_points
        if definition.name in VENDOR_CASES:
            return definition.name in vendor_stock
        return definition.available(world.options)

    menu_region = Region("Menu", player, multiworld)
    case_regions: dict[str, Region] = {
        case.name: Region(case.name, player, multiworld)
        for case in ALL_CASES if case.operative not in disabled
    }
    for case_name, region in case_regions.items():
        definitions = sorted(CASE_REGIONS[case_name].locations, key=lambda location: location.region_order)
        region.add_locations({
            definition.name: definition.code for definition in definitions if enabled(definition)
        }, SACLocation)

    multiworld.regions += [menu_region, *case_regions.values()]
    _create_treehouse_event(world, menu_region)
    treehouse_locations = [location for location in TREEHOUSE_LOCATIONS if location.available(world.options)]
    if treehouse_locations:
        treehouse = Region(SACCases.HIGH_TREEHOUSE, player, multiworld)
        multiworld.regions.append(treehouse)
        menu_region.connect(treehouse, "To High Impact Treehouse", Has(SACCases.HIGH_TREEHOUSE))
        treehouse.add_locations({location.name: location.code for location in treehouse_locations}, SACLocation)
    _create_victory(world, case_regions, disabled)

    for case_name, region in case_regions.items():
        menu_region.connect(region, f"To {case_name}")

    create_weapon_level_locations(world, menu_region)
    create_nanotech_locations(world, menu_region)
    create_ratchet_nanotech_locations(world, menu_region)
    create_stealth_locations(world, menu_region)


def _create_treehouse_event(world: "SecretAgentClankWorld", menu_region: Region) -> None:
    """The native Case Files menu opens High Impact Treehouse once all 27 Alien Codes are scanned."""
    reach = [CanReachLocation(location.name) if world.options.keycards_and_alien_codes
             else CanReachRegion(location.case) for location in ALIEN_CODE_LOCATIONS.values()]
    menu_region.add_event(ALL_ALIEN_CODES_EVENT, SACCases.HIGH_TREEHOUSE,
                          Has(SACClankGadgets.THERM_OPTIC_SHADES) & And(*reach),
                          location_type=SACLocation, item_type=SACItem)


def _create_victory(world: "SecretAgentClankWorld", case_regions: dict[str, Region], disabled: set[str]) -> None:
    def add_victory(name, region, rule):
        region.add_event(name, "Victory", rule, location_type=SACLocation, item_type=SACItem)

    if world.options.goal != GoalOptions.PICK_AND_MIX:
        _create_goal_conditions(world, case_regions, disabled, world.options.goal.value, add_victory)
        return
    conditions = []
    for goal in sorted(world.options.selected_goals):
        _create_goal_conditions(world, case_regions, disabled, goal,
                                lambda title, region, rule: conditions.append((region, rule)))
    rule = And(*(CanReachRegion(region.name) & condition for region, condition in conditions))
    add_victory("Victory: Pick and Mix", conditions[0][0], rule)


def _collectibles(goal: int, keycard_hunt: bool = False) -> tuple:
    """Physical keycards the Chalice needs inside the Treehouse, unless they are shuffled."""
    if goal == GoalOptions.CHALICE_OF_POWER and not keycard_hunt:
        return tuple(KEYCARD_LOCATIONS.values())
    return ()


def _goal_unavailable(goal: int, case_regions: dict[str, Region], disabled: set[str],
                      keycard_hunt: bool = False) -> str | None:
    """Why `goal` cannot be completed with these options, or None when it can."""
    operative = GOAL_OPERATIVES.get(goal)
    if operative in disabled:
        return f"requires {operative}, but {operative} is disabled via the Operatives option"
    for location in _collectibles(goal, keycard_hunt):
        if location.case not in case_regions:
            return f"requires disabled case {location.case}"
    return None


def _create_goal_conditions(world: "SecretAgentClankWorld", case_regions: dict[str, Region], disabled: set[str],
                            goal: int, add_victory) -> None:
    keycard_hunt = bool(world.options.keycard_hunt)
    if goal == GoalOptions.ANY:
        goals = [g for g in INDIVIDUAL_GOALS if _goal_unavailable(g, case_regions, disabled, keycard_hunt) is None]
        if not goals:
            raise OptionError(f"{world.player_name}'s Secret Agent Clank: Goal is Any, but no goal can be "
                              "completed with the enabled operatives.")
        for g in goals:
            _add_goal_victory(world, case_regions, g, add_victory)
        return
    reason = _goal_unavailable(goal, case_regions, disabled, keycard_hunt)
    if reason is not None:
        raise OptionError(f"{world.player_name}'s Secret Agent Clank: Goal is {GOAL_TITLES[goal]}, which {reason}.")
    _add_goal_victory(world, case_regions, goal, add_victory)


def _add_goal_victory(world: "SecretAgentClankWorld", case_regions: dict[str, Region], goal: int,
                      add_victory) -> None:
    title = f"Victory: {GOAL_TITLES[goal]}"
    if goal in (GoalOptions.ALIEN_CODES, GoalOptions.CHALICE_OF_POWER):
        rule = Has(SACCases.HIGH_TREEHOUSE)
        if goal == GoalOptions.CHALICE_OF_POWER:
            if world.options.keycard_hunt:
                rule = rule & HasAll(*KEYCARD_ITEMS)
            else:
                rule = rule & And(*(
                    CanReachLocation(location.name) if world.options.keycards_and_alien_codes
                    else CanReachRegion(location.case)
                    for location in _collectibles(goal)
                ))
        region = case_regions[next(iter(ALIEN_CODE_LOCATIONS.values())).case]
        add_victory(title, region, rule)
    elif goal == GoalOptions.RATCHET_PRISON_ESCAPE:
        rule = And(*(CanReachLocation(name) for name in RATCHET_CHALLENGE_LOCATIONS))
        add_victory(title, case_regions[SACCases.PRISON_BREAKOUT], rule)
    else:
        cases = {
            GoalOptions.DEFEAT_KLUNK: (CASE_NAME_TO_CASE[SACCases.KLUNKS_LAIR],),
            GoalOptions.QWARK_OPERA: (CASE_NAME_TO_CASE[SACCases.MADAM_BUTTERQWARK],),
            GoalOptions.ALL_GADGETBOTS: CASES_BY_OPERATIVE[SACOperatives.GADGETBOTS],
            GoalOptions.THESE_ARE_THE_REAL_ADVENTURES_OF_CAPTAIN_QWARK: CASES_BY_OPERATIVE[SACOperatives.QWARK],
        }[goal]
        rule = And(*(CaseAccessRule(case.name) for case in cases))
        add_victory(title, case_regions[cases[0].name], rule)
