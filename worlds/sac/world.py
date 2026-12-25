import logging
import os
from typing import Any, ClassVar

from BaseClasses import CollectionState, ItemClassification
from Options import OptionError
from rule_builder.rules import Has, Rule
from worlds.AutoWorld import World
from worlds.sac.constants import (
    ALL_CASES,
    ALL_FILLER,
    CASE_NAME_TO_INFOBOT,
    CASE_NAME_TO_OPERATIVE,
    CASES_BY_PLANET,
    EQUIPMENT_BY_NAME,
    GADGETS_FROM_WEAPON_TABLE,
    PLANET_NAMES,
    PROGRESSIVE_CHALLENGE_MODE,
    PROGRESSIVE_PLANET_ITEM_NAME,
    PROGRESSIVE_WRENCH,
    RATCHET_WEAPONS,
    WEAPONS_BY_PROGRESSIVE,
    SACCases,
    SACFiller,
    SACOperatives,
    SACWeaponMods,
    Source,
    Weapon,
    WeaponMod,
    enabled_challenge_mods,
)
from worlds.sac.constants.options import InfobotsOptions, ProgressiveWeaponsOptions, ProgressiveWrenchOptions
from worlds.sac.iso_patcher import SACPatch, add_release_patch
from worlds.sac.items import (
    ALL_ITEMS,
    CASE_GADGET_ITEMS,
    EQUIPMENT_ITEMS,
    ITEM_NAME_GROUPS,
    ITEM_NAME_TO_ID,
    KEYCARD_ITEMS,
    RATCHET_PACK_ITEMS,
    TRAP_ITEMS,
    WRENCH_ITEMS,
)
from worlds.sac.locations import (
    CASE_REGIONS,
    LOCATION_NAME_TO_ID,
    LOCATIONS,
    SACLocation,
    SACLocationType,
    stealth_case_counts,
)
from worlds.sac.options import GOAL_OPERATIVES, SLOT_DATA_OPTIONS, SecretAgentClankOptions
from worlds.sac.rules import (
    VENDOR_ONLY_ITEM_NAMES,
    HasRatchetWeapon,
    enabled_operatives,
    region_names,
    set_entrance_rules,
)
from worlds.sac.vendor_logic import export_vendor_rules

from .entities import SACItem, SACProgressiveItem
from .regions import GOAL_TITLES, create_regions
from .settings import SecretAgentClankSettings
from .tracker import setup_options_from_slot_data
from .web_world import SACWeb

try:
    from worlds.dynamicpine import DynamicPineGame
    _DYNAMIC_PINE_SPEC = DynamicPineGame(
        game_ids="SCUS-97623",
        client_component="Secret Agent Clank Client",
        launcher_options="simple",
    )
except ImportError:
    _DYNAMIC_PINE_SPEC = None

ISO_PATCH_ABI = 1
RATCHET_CHALLENGE_TYPES = frozenset({SACLocationType.RATCHET_CHALLENGE, SACLocationType.TREEHOUSE_CHALLENGE})
MISSION_TYPES = frozenset({SACLocationType.MISSION, SACLocationType.CASE_COMPLETE})
MIN_START_ROOM = 4
WRENCH_LEVELS = 5


def _levelled(name: str) -> Weapon | None:
    equipment = EQUIPMENT_BY_NAME.get(name)
    return equipment if isinstance(equipment, Weapon) and equipment.levelled else None


def _ng_plus_vendor_item(name: str) -> bool:
    equipment = EQUIPMENT_BY_NAME.get(name)
    return equipment is not None and equipment.challenge_mode and equipment.source == Source.VENDOR


class SecretAgentClankWorld(World):
    """Secret Agent Clank is a 2008 PS2 action-platformer spin-off following Ratchet, Clank, Qwark,
    and the Gadgetbots on an undercover mission across the galaxy.
    """

    game = "Secret Agent Clank"
    web = SACWeb()
    options_dataclass = SecretAgentClankOptions
    options: SecretAgentClankOptions
    settings: ClassVar[SecretAgentClankSettings]
    settings_key = "secret_agent_clank_options"

    item_name_to_id: ClassVar[dict[str, int]] = ITEM_NAME_TO_ID
    item_name_groups = ITEM_NAME_GROUPS
    location_name_to_id: ClassVar[dict[str, int]] = LOCATION_NAME_TO_ID
    dynamic_pine = _DYNAMIC_PINE_SPEC

    using_ut: bool = False
    passthrough: dict[str, Any]
    ut_can_gen_without_yaml: bool = True

    has_vendor: bool
    weapon_mod_catalog: tuple[WeaponMod, ...]
    selected_skill_points: frozenset[str]
    starting_case: str
    second_starting_case: str

    def create_item(self, name: str) -> SACItem:
        data = ALL_ITEMS[name]
        stages = self.progressive_stages(name)
        if stages is not None:
            return SACProgressiveItem(name, data.classification, data.code, self.player, stages)
        if name == SACWeaponMods.PORK_BOMB_GUN_TASTY_PIGS and self.options.treehouse_ratchet_challenges:
            return SACItem(name, ItemClassification.progression, data.code, self.player)
        return SACItem(name, data.classification, data.code, self.player)

    def progressive_stages(self, name: str) -> list[str] | None:
        """What each copy of a progressive item unlocks, in order. None if `name` isn't progressive."""
        if name in WEAPONS_BY_PROGRESSIVE:
            return list(WEAPONS_BY_PROGRESSIVE[name].stages(self.options.ng_plus.value))
        for planet, item in PROGRESSIVE_PLANET_ITEM_NAME.items():
            if name == item:
                return self.planet_cases.get(planet, [])
        if name == PROGRESSIVE_WRENCH:
            return [f"Wrench Level {level}" for level in range(1, WRENCH_LEVELS + 1)]
        if name == PROGRESSIVE_CHALLENGE_MODE:
            return [f"Challenge Mode {level}" for level in range(1, self.options.ng_plus.value + 1)]
        return None

    def collect(self, state, item):
        changed = super().collect(state, item)
        if changed and item.name in WEAPONS_BY_PROGRESSIVE:
            state.add_item(WEAPONS_BY_PROGRESSIVE[item.name].name, self.player)
        return changed

    def remove(self, state, item):
        changed = super().remove(state, item)
        if changed and item.name in WEAPONS_BY_PROGRESSIVE:
            state.remove_item(WEAPONS_BY_PROGRESSIVE[item.name].name, self.player)
        return changed

    def generate_early(self) -> None:
        setup_options_from_slot_data(self)
        if not self.using_ut:
            self._enforce_options()

    def _enforce_options(self) -> None:
        """Reject option combinations that can't generate, and correct ones that would quietly misbehave."""
        options = self.options
        if options.enforce_pick_and_mix_skillpoints_when_none:
            raise OptionError(f"{self.player_name}: skill_points is pick_and_mix, "
                              "but no skill points are picked in pick_and_mix_skill_points.")
        if options.enforce_pick_and_mix_goal_when_none:
            raise OptionError(f"{self.player_name}: goal is pick_and_mix, "
                              "but no goals are picked in pick_and_mix_goal.")
        if options.enforce_goal_operatives:
            for goal in sorted(options.selected_goals):
                operative = GOAL_OPERATIVES.get(goal)
                if operative is not None and not options.operatives.value.get(operative, 0):
                    logging.warning(f"{self.player_name}: the {GOAL_TITLES[goal]} goal needs {operative}, "
                                    f"so {operative} has been turned on in operatives.")
                    options.operatives.value[operative] = 1
        if options.enforce_keycard_checks:
            logging.warning(f"{self.player_name}: the Chalice of Power goal needs the keycards, so "
                            "keycards_and_alien_codes has been turned on.")
            options.keycards_and_alien_codes.value = True
        if options.treehouse_ratchet_challenges and not options.verify_ratchet_exists_for_treehouse_challenges:
            logging.warning(f"{self.player_name}: treehouse_ratchet_challenges needs Ratchet, who is disabled in "
                            "operatives, so it has been turned off.")
            options.treehouse_ratchet_challenges.value = False

    def create_regions(self) -> None:
        create_regions(self)

    @property
    def planet_cases(self) -> dict[str, list[str]]:
        if self.using_ut:
            return {planet: list(cases) for planet, cases in self.passthrough["planet_cases"].items()}
        regions = region_names(self)
        cases = {planet: [case.name for case in CASES_BY_PLANET[planet] if case.name in regions]
                 for planet in PLANET_NAMES}
        return {planet: names for planet, names in cases.items() if names}

    def set_rules(self) -> None:
        self.set_completion_rule(Has("Victory"))
        set_entrance_rules(self)
        locations = {location.name: location for location in self.multiworld.get_locations(self.player)}
        for definition in LOCATIONS:
            location = locations.get(definition.name)
            rule = self._location_rule(definition) if location is not None else None
            if rule is not None:
                self.set_rule(location, rule)

    def _location_rule(self, definition: SACLocation) -> Rule | None:
        rule = definition.resolve_rule(self)
        if definition.type in RATCHET_CHALLENGE_TYPES or (
                definition.type in MISSION_TYPES and definition.case is not None
                and CASE_NAME_TO_OPERATIVE[definition.case] == SACOperatives.RATCHET):
            rule = HasRatchetWeapon() if rule is None else rule & HasRatchetWeapon()
        return rule

    def generate_basic(self) -> None:
        if self.using_ut:
            return
        state = CollectionState(self.multiworld)
        if any(location.item is None for location in self.multiworld.get_reachable_locations(state, self.player)):
            return
        if any(location.item is None for location in self.multiworld.get_reachable_locations(state)):
            return
        raise OptionError(
            f"{self.player_name}'s Secret Agent Clank has no locations reachable from the starting inventory "
            f"(starting case: {self.starting_case}), so items cannot be placed. Enable more operatives or cases, "
            "raise starting_weapons / starting_gadgets, or turn on more location checks "
            "(such as missions: all_missions, all_cutscenes, skill_points, keycards_and_alien_codes, "
            "weapon_level_checks, clank_nanotech_checks or ratchet_nanotech_checks)."
        )

    def _start_room(self, case) -> int:
        """Locations inside `case` reachable from the precollected inventory and its Case File."""
        state = CollectionState(self.multiworld)
        for name in self._starting_items((case,)):
            state.collect(self.create_item(name), prevent_sweep=True)
        existing = {location.name for location in self.multiworld.get_region(case.name, self.player).locations}
        room = 0
        for definition in CASE_REGIONS[case.name].locations:
            if definition.name not in existing:
                continue
            rule = self._location_rule(definition)
            if rule is None or rule.resolve(self)(state):
                room += 1
        return room

    def _starting_items(self, cases) -> list[str]:
        if self.options.infobots == InfobotsOptions.PROGRESSIVE_PLANET:
            planet_cases = self.planet_cases
            counts: dict[str, int] = {}
            for case in cases:
                order = planet_cases[case.planet]
                counts[case.planet] = max(counts.get(case.planet, 0), order.index(case.name) + 1)
            return [PROGRESSIVE_PLANET_ITEM_NAME[planet] for planet, count in counts.items() for _ in range(count)]
        return [CASE_NAME_TO_INFOBOT[case.name] for case in cases]

    def _choose_starting_cases(self, candidates):
        """Two random distinct starting cases, at least one Clank's, preferring pairs that open
        at least MIN_START_ROOM locations between them before any item is received."""
        # Region reachability decides some rules (vendors need enemy access), so the
        # case entrances need their rules before the starts are scored.
        set_entrance_rules(self)
        if self.options.infobots == InfobotsOptions.PROGRESSIVE_PLANET:
            # A later case would also open every case before it on its planet,
            # so start on cases that are first in their planet's unlock order.
            planet_cases = self.planet_cases
            firsts = [case for case in candidates if planet_cases[case.planet][0] == case.name]
            if len(firsts) > 1 and any(case.operative == SACOperatives.CLANK for case in firsts):
                candidates = firsts
        room = {case.name: self._start_room(case) for case in candidates}
        pairs = [(first, second) for first in candidates for second in candidates
                 if first is not second and SACOperatives.CLANK in (first.operative, second.operative)]
        roomy = [pair for pair in pairs if all(room[case.name] for case in pair)
                 and sum(room[case.name] for case in pair) >= MIN_START_ROOM]
        if not roomy:
            best = max(sum(room[case.name] for case in pair) for pair in pairs)
            roomy = [pair for pair in pairs if sum(room[case.name] for case in pair) == best]
        return self.random.choice(roomy)

    def _equipment_pool(self, ratchet_enabled: bool) -> list[str]:
        ng_plus = self.options.ng_plus.value
        pool: list[str] = []
        for item in EQUIPMENT_ITEMS:
            name = item.name
            if name in RATCHET_WEAPONS and not ratchet_enabled:
                continue
            if _ng_plus_vendor_item(name) and not ng_plus:
                continue
            if not self.has_vendor and name in VENDOR_ONLY_ITEM_NAMES:
                continue
            weapon = _levelled(name)
            if self.options.progressive_weapons and weapon is not None:
                pool += [weapon.progressive] * weapon.max_level(ng_plus)
            else:
                pool.append(name)
        return pool

    def _wrench_pool(self) -> list[str]:
        mode = self.options.progressive_wrench
        if mode == ProgressiveWrenchOptions.WRENCH_AS_ITEM:
            return [item.name for item in WRENCH_ITEMS]
        if not mode:
            return []
        if mode == ProgressiveWrenchOptions.START_WITH_WRENCH:
            self.multiworld.push_precollected(self.create_item(PROGRESSIVE_WRENCH))
            return [PROGRESSIVE_WRENCH] * (WRENCH_LEVELS - 1)
        return [PROGRESSIVE_WRENCH] * WRENCH_LEVELS

    def _push_starting_equipment(self, pool: list[str]) -> None:
        operatives = enabled_operatives(self.options)
        case_gadgets = [item.name for item in CASE_GADGET_ITEMS]
        starting_groups = (
            (SACOperatives.RATCHET, self.options.starting_weapons.value,
             [name for name in RATCHET_WEAPONS if _levelled(name)]),
            (SACOperatives.CLANK, self.options.starting_gadgets.value,
             list(dict.fromkeys([*GADGETS_FROM_WEAPON_TABLE, *case_gadgets]))),
        )
        for operative, count, names in starting_groups:
            if operative not in operatives:
                continue
            if self.options.progressive_weapons:
                choices = [weapon.progressive if (weapon := _levelled(name)) else name for name in names]
            else:
                choices = names
            eligible = [name for name in choices if name in pool]
            if count > len(eligible):
                raise OptionError(f"Not enough eligible {operative} starting items for {count} selections")
            for name in self.random.sample(eligible, count):
                pool.remove(name)
                self.multiworld.push_precollected(self.create_item(name))

    def create_items(self) -> None:
        existing = region_names(self)
        operatives = enabled_operatives(self.options)
        active_cases = [case for case in ALL_CASES if case.name in existing]
        candidates = [case for case in active_cases
                      if case.operative in operatives and case.name != SACCases.KLUNKS_LAIR]
        if not candidates:
            raise OptionError("Secret Agent Clank requires at least one enabled operative")
        ratchet_enabled = SACOperatives.RATCHET in operatives

        pool: list[str] = []
        if self.options.keycard_hunt:
            pool += [item.name for item in KEYCARD_ITEMS]
        if self.options.progressive_challenge_mode:
            pool += [PROGRESSIVE_CHALLENGE_MODE] * self.options.ng_plus.value
        pool += [mod.name for mod in self.weapon_mod_catalog]
        pool += [mod.name for mod in enabled_challenge_mods(operatives)]
        if ratchet_enabled:
            pool += self._wrench_pool()
        pool += self._equipment_pool(ratchet_enabled)
        pool += [item.name for item in CASE_GADGET_ITEMS]
        if ratchet_enabled:
            pool += [item.name for item in RATCHET_PACK_ITEMS]
        self._push_starting_equipment(pool)

        if self.using_ut:
            names = (self.passthrough["starting_case"], self.passthrough["second_starting_case"])
            starting_case, second_starting_case = (
                next(case for case in candidates if case.name == name) for name in names
            )
        else:
            starting_case, second_starting_case = self._choose_starting_cases(candidates)
        self.starting_case = starting_case.name
        self.second_starting_case = second_starting_case.name
        starting_items = self._starting_items((starting_case, second_starting_case))
        for name in starting_items:
            self.multiworld.push_precollected(self.create_item(name))
        starting_cases = {self.starting_case, self.second_starting_case}

        if self.options.infobots == InfobotsOptions.PROGRESSIVE_PLANET:
            for planet, cases in self.planet_cases.items():
                item = PROGRESSIVE_PLANET_ITEM_NAME[planet]
                pool += [item] * (len(cases) - starting_items.count(item))
        else:
            pool += [CASE_NAME_TO_INFOBOT[case.name] for case in active_cases if case.name not in starting_cases]

        unfilled = len(self.multiworld.get_unfilled_locations(self.player))
        if len(pool) > unfilled:
            raise OptionError(
                f"Secret Agent Clank needs {len(pool)} item locations, but only {unfilled} are enabled. "
                f"Enable at least {len(pool) - unfilled} more optional locations (such as missions: all_missions, "
                "all_cutscenes, skill_points or keycards_and_alien_codes)."
                + (" progressive_weapons can also increase the required pool size."
                   if self.options.progressive_weapons else "")
            )
        pool += [self.get_filler_item_name() for _ in range(unfilled - len(pool))]
        self.multiworld.itempool += [self.create_item(name) for name in pool]

    def fill_slot_data(self) -> dict[str, Any]:
        return {
            **self.options.as_dict(*SLOT_DATA_OPTIONS, toggles_as_bools=True),
            "iso_patch_abi": ISO_PATCH_ABI,
            "vendor_rules": export_vendor_rules(self),
            "planet_cases": self.planet_cases,
            "starting_case": self.starting_case,
            "second_starting_case": self.second_starting_case,
            "weapon_mod_ids": [mod.mod_id for mod in self.weapon_mod_catalog],
            # Every playable operative, Clank included, in place of the raw option.
            "operatives": dict.fromkeys(sorted(enabled_operatives(self.options)), 1),
            "selected_skill_points": sorted(self.selected_skill_points),
            "stealth_cases": stealth_case_counts(self),
        }

    @staticmethod
    def interpret_slot_data(slot_data: dict[str, Any]) -> dict[str, Any]:
        return slot_data

    def generate_output(self, output_directory: str) -> None:
        patch = SACPatch(player=self.player, player_name=self.player_name)
        add_release_patch(patch)
        file_name = self.multiworld.get_out_file_name_base(self.player) + patch.patch_file_ending
        patch.write(os.path.join(output_directory, file_name))

    def get_filler_item_name(self) -> str:
        trap_chance = self.options.trap_chance.value
        if trap_chance and self.random.randint(1, 100) <= trap_chance:
            weights = self.options.trap_weight.value
            names = [item.name for item in TRAP_ITEMS if weights.get(item.name, 0) > 0]
            if names:
                return self.random.choices(names, weights=[weights[name] for name in names])[0]
        filler = list(ALL_FILLER)
        if self.options.progressive_weapons == ProgressiveWeaponsOptions.AUTOMATIC:
            filler.remove(SACFiller.WEAPON_XP)  # weapons only level up from Progressive Weapons
        return self.random.choice(filler)
