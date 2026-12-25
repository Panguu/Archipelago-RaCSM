import logging
import random
from collections import Counter
from collections.abc import Callable, Iterable

from worlds.sac.constants import (
    BOLTS,
    CASE_ID_TO_CASE,
    CASES_BY_OPERATIVE,
    CHAPTER_ENTRIES,
    HEARTBEAT_FRAMES,
    MISSION_COMPLETE_NAME,
    NATIVE_FINISH_CASES,
    TRAPS_BY_NAME,
    GameState,
    PauseScreen,
    ResidentLoader,
    SACCases,
    SACCheats,
    SACFiller,
    SACMissionLocations,
    SACOperatives,
    SACTraps,
    resolve_owned_cases,
    vendor_unlocked_cases,
)
from worlds.sac.constants.equipment import EQUIPMENT_TABLE
from worlds.sac.constants.options import GoalOptions, OmnikeyOptions
from worlds.sac.core.patches.identity import verify_level
from worlds.sac.core.patches.menu_rewards import MenuRewards
from worlds.sac.core.patches.notifications import ItemNotifications
from worlds.sac.core.patches.progression import Progression
from worlds.sac.core.patches.skins import Skins
from worlds.sac.core.patches.stealth import StealthState
from worlds.sac.core.patches.vendor_catalog import VendorCatalog
from worlds.sac.core.patches.vendor_rewards import VendorRewards
from worlds.sac.core.patches.weapon_mods import WeaponMods
from worlds.sac.core.patches.wrench import WrenchProgression
from worlds.sac.iso_patcher.layouts import LevelLayout, RuntimeBuild, rebase
from worlds.sac.iso_patcher.release import load_runtime_build
from worlds.sac.locations import OMNI_KEY_BY_MODULE

from .bolt_rewards import BoltRewards
from .case_menu import CaseMenu
from .deathlink import DeathTracker
from .inventories import (
    AlienCodeInventory,
    CutsceneInventory,
    GadgetbotChallengeInventory,
    KeycardInventory,
    MissionInventory,
    RatchetChallengeInventory,
    SkillPointInventory,
    SpecialChallengeInventory,
    TitaniumBoltInventory,
)
from .inventories.nanotech import NanotechInventory
from .inventories.vendor import VendorState
from .inventories.weapon_levels import WeaponLevelInventory
from .iso_helpers import IsoHelpers
from .main_menu import MainMenuNotice
from .player import ActivePlayer
from .ring_link import RingLink
from .runtime import FRONTEND, Runtime
from .traps import Traps
from .xp_fillers import boost_nanotech, boost_weapon, equipped_weapon, owned_weapons

ONE_HP = 1.0

logger = logging.getLogger("CommonClient")

_SETTLED = (GameState.CURRENT_MODULE, GameState.REQUESTED_MODULE, ResidentLoader.STATE, GameState.STATE)
_NO_DEATH_STATES = (SACOperatives.QWARK, SACOperatives.GADGETBOTS)


class Core:
    """Binds every RAM-side patch and inventory to the loaded level, and runs them once per worker tick.

    Call verify() before each command that touches memory, then tick().
    """

    def __init__(self, pine, log: Callable[[str], None] | None = None,
                 debug: Callable[[str], None] | None = None, *, build: RuntimeBuild | None = None) -> None:
        self.pine = pine
        self._log = log or logger.info
        self._debug = debug or logger.debug
        self.runtime = Runtime(pine, load_runtime_build() if build is None else build)

        self.loaded: tuple[int, int] | None = None
        self.bound: tuple[int, int] | None = None
        self.layout: LevelLayout | None = None
        self.iso: IsoHelpers | None = None
        self.ready = False
        self._fresh = False

        self.main_menu = MainMenuNotice(pine, self._debug)
        self.player = ActivePlayer(pine)
        self.deaths = DeathTracker(pine, self.player)
        self.deaths.on_death = self._handle_death
        self.case_menu = CaseMenu(pine)
        self.vendor = VendorState(pine)
        self.traps = Traps(pine)
        self.bolt_rewards = BoltRewards(pine, self._debug)
        self.ring_link = RingLink(pine, lambda: self.progression.ng_plus)
        self.bolt_rewards.on_balance_changed = self.ring_link.record
        self.notifications = ItemNotifications()

        self.progression = Progression(pine)
        self.wrench = WrenchProgression(pine)
        self.weapon_mods = WeaponMods(pine)
        self.skins = Skins(pine)
        self.stealth = StealthState(pine)
        self.vendor_catalog = VendorCatalog(pine)
        self.vendor_rewards = VendorRewards(pine, self.vendor, self._debug)
        self.menu_rewards = MenuRewards(pine)

        self.weapon_levels = WeaponLevelInventory(pine)
        self.nanotech = NanotechInventory(pine)
        self.missions = MissionInventory(pine)
        self.cutscenes = CutsceneInventory(pine)
        self.gadgetbot_challenges = GadgetbotChallengeInventory(pine)
        self.special_challenges = SpecialChallengeInventory(pine)
        self.ratchet_challenges = RatchetChallengeInventory(pine)
        self.titanium_bolts = TitaniumBoltInventory(pine)
        self.skill_points = SkillPointInventory(pine)
        self.alien_codes = AlienCodeInventory(pine)
        self.keycards = KeycardInventory(pine)
        self._flag_inventories = (self.gadgetbot_challenges, self.special_challenges, self.ratchet_challenges,
                                  self.titanium_bolts, self.skill_points, self.alien_codes, self.keycards)

        self.ap_connected = False
        self.omni_mode = OmnikeyOptions.OFF
        self.allowed_locations: frozenset[str] | None = None
        self.available_vendor_locations: frozenset[str] | None = None
        self.vendor_logic = None
        self.goal = GoalOptions.DEFEAT_KLUNK
        self.pick_and_mix_goals = None
        self.planet_cases: dict[str, list[str]] | None = None
        self.ratchet_pack = False
        self._ratchet_pack_pending = False
        self._goal_sent = False
        self._inventory_initialized = False
        self._received: frozenset[str] = frozenset()
        self._owned_cases: set[str] = set()
        self._vendor_cases: frozenset[str] = frozenset()
        self._checked: set[str] = set()
        self._death_count = 0

        self.send_location: Callable[[str], bool] = lambda _: False
        self.send_deathlink: Callable[[str], None] = lambda _: None
        self.death_amnesty: Callable[[], int] = lambda: 0
        self.death_link_enabled: Callable[[], bool] = lambda: False
        self.on_goal: Callable[[], None] = lambda: None
        self.missions_all: Callable[[], bool] = lambda: False

    def wire(self, send_location: Callable[[str], bool], *, send_deathlink=None, death_amnesty=None,
             death_link_enabled=None, on_goal=None, missions_all=None, on_bolt_state_changed=None) -> None:
        self.send_location = send_location
        for name, value in (("send_deathlink", send_deathlink), ("death_amnesty", death_amnesty),
                            ("death_link_enabled", death_link_enabled), ("on_goal", on_goal),
                            ("missions_all", missions_all)):
            if value is not None:
                setattr(self, name, value)
        if on_bolt_state_changed is not None:
            self.bolt_rewards.on_state_changed = on_bolt_state_changed

    @property
    def module(self) -> int | None:
        return None if self.bound is None else self.bound[0]

    @property
    def owned_cases(self) -> frozenset[str]:
        return frozenset(self._owned_cases)

    @property
    def vendor_cases(self) -> frozenset[str]:
        return self._vendor_cases

    def apply_inventory(self, received_names: Iterable[str]) -> None:
        names = list(received_names)
        self._inventory_initialized = True
        self._received = frozenset(names)
        self.progression.receive(names)
        self.keycards.hunt.receive(names)
        self.weapon_mods.received = self._received
        self.wrench.receive(names)
        self.bolt_rewards.received = Counter(names)[SACFiller.BOLTS]
        if SACCheats.RATCHET_PACK in self._received and not self.ratchet_pack:
            self.ratchet_pack = self._ratchet_pack_pending = True
        self._owned_cases = resolve_owned_cases(names, planet_cases=self.planet_cases)
        if self.alien_codes.all_found:
            self._owned_cases.add(SACCases.HIGH_TREEHOUSE)
        self._vendor_cases = vendor_unlocked_cases(self._owned_cases, names)
        self.available_vendor_locations = (
            self.vendor_logic.available(names) if self.vendor_logic is not None else None)

    def entitlements(self) -> dict[int, bool]:
        """Ownership by weapon slot for the level's entitlement table."""
        owned = {item.slot: item.name in self._received for item in EQUIPMENT_TABLE}
        owned.update(self.wrench.entitlements())
        owned.update(self.progression.ownership())
        return owned

    def sync_from_ap(self, checked_locations: set[str]) -> None:
        self._checked.update(checked_locations)
        self.missions.sync_from_ap(checked_locations)
        self.cutscenes.sync_from_ap(checked_locations)
        for inventory in self._flag_inventories:
            inventory.sync_from_ap(checked_locations)
        self.stealth.sync_from_ap(checked_locations)

    def verify(self) -> tuple[int, int] | None:
        """Check the patched game before a command touches memory, and whether gameplay can be changed."""
        self.loaded = self.runtime.verify()
        self.ready = (self.loaded is not None and self.loaded == self.bound and self.loaded[0] != FRONTEND
                      and self._settled())
        return self.loaded

    def _settled(self) -> bool:
        """The bound level is running, with no load pending."""
        return self.pine.batch_read_int32(_SETTLED) == [self.module, GameState.NO_PENDING_LOAD, 5, GameState.GAMEPLAY]

    def _bind(self, module: int, base: int) -> None:
        self.bound = (module, base)
        self._fresh = True
        layout = None if module == FRONTEND else rebase(self.runtime.build.levels[module], base)
        if layout is not None:
            verify_level(self.pine, layout)
        self.layout = layout
        self.iso = None if layout is None else IsoHelpers(self.pine, module, layout)
        native = None if layout is None else layout.native
        case = CASE_ID_TO_CASE.get(module)

        self.player.bind(native, detect_deaths=case is not None and case.operative not in _NO_DEATH_STATES)
        self.deaths.bind(None if layout is None else layout.mission_failure)
        self.case_menu.bind(native)
        self.vendor.bind(native, enabled=layout is not None and self.runtime.vendor_enabled(module))
        self.traps.bind(native)
        self.missions.bind(None if native is None else native.mission_list)
        self.nanotech.bind(native, None if layout is None else layout.progression.save_pointer_address)
        hunt = None if layout is None else layout.keycard_hunt
        flags = None if native is None else native.global_flags_pointer
        for inventory in (self.ratchet_challenges, self.titanium_bolts, self.alien_codes, self.keycards):
            inventory.bind(flags)
        if hunt is not None:
            # The Treehouse reads its codes and keycards through the hunt's own pointer.
            self.alien_codes.bind(hunt.pointer_address)
            self.keycards.bind(hunt.pointer_address)

        self.keycards.hunt.bind(hunt)
        self.wrench.bind(module, None if layout is None else layout.wrench)
        self.stealth.bind(module, None if layout is None else layout.stealth)
        self.skins.bind(None if layout is None else layout.skins)
        self.weapon_mods.bind(module, None if layout is None else layout.weapon_mods)
        self.progression.bind(module, None if layout is None else layout.progression)
        self.weapon_levels.bind(module, None if layout is None else layout.progression.base)
        self.vendor_catalog.bind(None if layout is None else layout.vendor_catalog)
        self.vendor_rewards.bind(None if layout is None else layout.presentation)
        self.menu_rewards.bind(None if layout is None else layout.menus)
        self.notifications.bind(self.iso)

    def _config_blocks(self) -> list[tuple[int, bytes]]:
        """What the level's ISO routines read from the moment it starts."""
        blocks = self.progression.config_blocks()
        omni = self.layout.hooks.omni_address
        if omni is not None:
            blocks.append((omni, bytes([self.omni_mode])))
        for patch in (self.wrench, self.skins, self.keycards.hunt, self.stealth):
            blocks += patch.config_blocks()
        return blocks

    def _arm(self, module: int, base: int) -> None:
        """Set a held load up before anything in it spawns, then let it run."""
        self._bind(module, base)
        if module == FRONTEND:
            self.runtime.configure_frontend(base)
        else:
            self.iso.prepare_level(self.entitlements(), self.allowed_locations, self._checked)
            for address, data in self._config_blocks():
                self.pine.write_bytes(address, data)
            self.vendor_catalog.sync(self._vendor_cases, self.available_vendor_locations, self.progression.ng_plus)
        if self.runtime.verify() != (module, base) or self.runtime.barrier.held_module() != module:
            return  # The load moved on; arm it again once it is held.
        self.runtime.barrier.release()

    def tick(self) -> None:
        loaded = self.loaded
        self.deaths.check_failure()
        if not self._inventory_initialized:
            return
        barrier = self.runtime.barrier
        barrier.attach()
        held = barrier.held_module(settled=True)
        if held is not None:
            if loaded is not None and loaded[0] == held:
                self._arm(*loaded)
            return
        if loaded is None:
            return
        if loaded != self.bound:
            # Connected mid-level, or a savestate: the hook tables stay as the level was armed.
            self._bind(*loaded)
        module, base = loaded
        if module == FRONTEND:
            if self.main_menu.poll():
                self.runtime.configure_frontend(base)
            return
        self.main_menu.shown = False
        self.iso.renew_heartbeat(HEARTBEAT_FRAMES if self.ap_connected else 0)
        if not self.ready:
            return
        if self._fresh:
            self._level_ready()
        self.deaths.poll()
        self._play()

    def _level_ready(self) -> None:
        """Once per load, when gameplay first settles."""
        self._fresh = False
        case = CASE_ID_TO_CASE.get(self.module)
        self._debug(f"[SAC] Case changed -> {case.name if case else f'unknown module {self.module}'}")
        for inventory in (self.titanium_bolts, self.skill_points, self.gadgetbot_challenges,
                          self.special_challenges, self.ratchet_challenges, self.alien_codes):
            inventory.sync()
        if self.ratchet_pack:
            self._ratchet_pack_pending = True

    def _play(self) -> None:
        screen = self.pine.read_int32(self.layout.native.pause_screen)
        self.menu_rewards.tick(screen, self.allowed_locations, self._checked, self.vendor_rewards.scouts)
        self.traps.tick(playing=screen == PauseScreen.GAMEPLAY)
        if self.traps.holding(SACTraps.ONE_HP):
            # Only caps health, so enemies can still finish the player off.
            self.player.lower_health(ONE_HP)
        if self._ratchet_pack_pending:
            self._ratchet_pack_pending = not self.traps.grant_ratchet_pack()

        omni = OMNI_KEY_BY_MODULE.get(self.module, ()) if self.omni_mode == OmnikeyOptions.LOCATION else ()
        for name in sorted(self.iso.checked_locations(omni)):
            self._send_once(name)
        if self.iso.mission_completed() and self.module in NATIVE_FINISH_CASES:
            self._record_mission_completion(NATIVE_FINISH_CASES[self.module])

        self._report_checks(self.alien_codes, self.alien_codes.check())
        if self.alien_codes.all_found:
            self._owned_cases.add(SACCases.HIGH_TREEHOUSE)
        newly = self.case_menu.unlock_owned_missions(self._owned_cases)
        if newly and screen == PauseScreen.CASE_FILES:
            self._debug(f"[SAC] New cases available: {', '.join(sorted(newly))}. "
                        "Fully close and reopen Case Files to refresh the list.")
        self.case_menu.apply_access(self._owned_cases)

        self._report_checks(self.missions, self.missions.check_all(all_missions=self.missions_all()))
        for inventory in (self.cutscenes, *self._flag_inventories):
            if inventory is not self.alien_codes:
                self._report_checks(inventory, inventory.check())
        self._check_goal()

        self.iso.sync_items(self.entitlements())
        self.iso.sync_purchases(self._checked)
        self.stealth.poll()
        self.vendor_catalog.sync(self._vendor_cases, self.available_vendor_locations, self.progression.ng_plus)
        self.keycards.hunt.sync()
        self.progression.sync()
        for name in (*self.weapon_levels.check(self.progression.check_mode, self.progression.ng_plus),
                     *self.nanotech.check(self.progression.ng_plus), *self.stealth.checks()):
            self._send_once(name)
        self.weapon_mods.sync()
        self.wrench.sync()
        self.bolt_rewards.deliver()
        self.vendor_rewards.tick()
        self.notifications.tick()

    def _send_once(self, name: str) -> None:
        """Send a location unless already sent; a rejected send is retried on a later tick."""
        if name not in self._checked and self.send_location(name):
            self._checked.add(name)

    def _report_checks(self, inventory, names) -> None:
        """Send each newly found name, confirming it with its inventory only once AP accepts it."""
        for name in names:
            if self.send_location(name):
                inventory.confirm(name)

    def _record_mission_completion(self, case_name: str) -> None:
        mission = CHAPTER_ENTRIES[case_name][0].name
        self.missions.completed[mission] = True
        self._report_checks(self.missions, [mission if self.missions_all() else MISSION_COMPLETE_NAME[case_name]])

    def _case_done(self, case_name: str) -> bool:
        return (MISSION_COMPLETE_NAME[case_name] in self.missions._reported
                or (bool(CHAPTER_ENTRIES.get(case_name))
                    and all(self.missions.completed.get(entry.name, False) for entry in CHAPTER_ENTRIES[case_name])))

    def _check_goal(self) -> None:
        completed, reported = self.missions.completed, self.missions._reported
        conditions = {
            GoalOptions.DEFEAT_KLUNK: MISSION_COMPLETE_NAME[SACCases.KLUNKS_LAIR] in reported
            or completed.get(CHAPTER_ENTRIES[SACCases.KLUNKS_LAIR][-1].name, False),
            GoalOptions.QWARK_OPERA: MISSION_COMPLETE_NAME[SACCases.MADAM_BUTTERQWARK] in reported
            or completed.get(SACMissionLocations.MADAM_BUTTERQWARK_QWARKOGRAPHY_CH_3, False),
            GoalOptions.ALL_GADGETBOTS: all(self._case_done(case.name)
                                            for case in CASES_BY_OPERATIVE[SACOperatives.GADGETBOTS]),
            GoalOptions.RATCHET_PRISON_ESCAPE: all(name in self.ratchet_challenges.reported
                                                   for name in self.ratchet_challenges.prison_names),
            GoalOptions.THESE_ARE_THE_REAL_ADVENTURES_OF_CAPTAIN_QWARK: all(
                self._case_done(case.name) for case in CASES_BY_OPERATIVE[SACOperatives.QWARK]),
            GoalOptions.CHALICE_OF_POWER: self.keycards.chalice_collected,
            GoalOptions.ALIEN_CODES: self.alien_codes.all_found,
        }
        conditions[GoalOptions.ANY] = any(conditions.values())
        if self.pick_and_mix_goals is not None:
            reached = bool(self.pick_and_mix_goals) and all(conditions.get(goal, False)
                                                             for goal in self.pick_and_mix_goals)
        else:
            reached = conditions.get(self.goal, False)
        if reached and not self._goal_sent:
            self.on_goal()
            self._goal_sent = True

    def _handle_death(self, cause: str) -> None:
        if not self.death_link_enabled():
            return
        self._death_count += 1
        if self._death_count > self.death_amnesty():
            self._death_count = 0
            self.send_deathlink(cause)

    def receive_death(self) -> bool:
        """Kill the operative for a DeathLink; False to retry later."""
        # The level may have started unloading since the worker verified it.
        if not self.ready or not self._settled() or not self.player.kill():
            return False
        self.deaths.received()
        return True

    def activate_effect(self, name: str) -> bool:
        """False if it can't be applied yet, so it's retried later."""
        if not self.ready or not self._inventory_initialized:
            return False
        if name == SACTraps.AGENCY_DEBT:
            debt = self.traps.agency_debt()
            self.ring_link.record("traps", -debt)
            self._log(f"[SAC] Agency Debt Trap! The Agency took {debt:,} bolts.")
            return True
        if name == SACTraps.ONE_HP:
            if not self.player.lower_health(ONE_HP):
                return False
            self.traps.hold(name)
            self._log(f"[SAC] One HP Trap! You're stuck on 1 HP for {self.traps.seconds_left(name)} seconds.")
            return True
        if name == SACTraps.DAMAGE:
            percent = TRAPS_BY_NAME[SACTraps.DAMAGE].percent
            if not self.player.damage(percent):
                return False
            self._log(f"[SAC] Damage Trap! You lost {percent}% of your max health.")
            return True
        if name == SACFiller.NANOTECH_XP:
            return self._nanotech_xp()
        if name == SACFiller.WEAPON_XP:
            return self._weapon_xp()
        return self.traps.activate(name)

    def _nanotech_xp(self) -> bool:
        # Ratchet's cases give Ratchet the XP; every other case gives it to Clank.
        case = CASE_ID_TO_CASE.get(self.module)
        operative = SACOperatives.RATCHET if case and case.operative == SACOperatives.RATCHET else SACOperatives.CLANK
        try:
            gained = boost_nanotech(self.pine, self.layout.native, self.layout.progression.save_pointer_address,
                                    operative)
        except ValueError:
            return False  # still loading
        if gained:
            self._debug(f"[SAC] Nanotech XP: {operative} gained {gained:,} XP.")
        else:
            self._debug(f"[SAC] Nanotech XP: {operative}'s nanotech is already at its cap.")
        return True

    def _weapon_xp(self) -> bool:
        progression = self.progression
        gadgets = self.layout.hooks.gadget_base

        def can_gain(weapon):
            # Manual progressive weapons only keep XP below the received level.
            return not progression.enabled or (
                progression.manual and weapon.level < progression.levels.get(weapon.slot, 0) - 1)

        case = CASE_ID_TO_CASE.get(self.module)
        if case is not None and case.operative in _NO_DEATH_STATES:
            choices = [weapon for weapon in owned_weapons(self.pine, gadgets, self.entitlements())
                       if can_gain(weapon) and weapon.xp < weapon.xp_to_level - 1]
            if not choices:
                self._debug("[SAC] Weapon XP: none of your weapons can gain XP right now, so it had no effect.")
                return True
            weapon = random.choice(choices)
        else:
            player = self.player.current_player()
            if player is None:
                return False
            weapon = equipped_weapon(self.pine, gadgets, player)
            if weapon is None:
                self._debug("[SAC] Weapon XP: you aren't holding a weapon that levels up, so it had no effect.")
                return True
            if not can_gain(weapon):
                self._debug(f"[SAC] Weapon XP: {weapon.name} levels up from Progressive Weapons, so it had no effect.")
                return True
        gained = boost_weapon(self.pine, weapon)
        if gained:
            self._debug(f"[SAC] Weapon XP: {weapon.name} gained {gained:,} XP.")
        else:
            self._debug(f"[SAC] Weapon XP: {weapon.name} can't gain any more XP right now.")
        return True

    def bolt_balance(self) -> int | None:
        if not self.ready or not self._inventory_initialized:
            return None
        return self.pine.read_int32(BOLTS)

    def receive_ring_link(self, amount: int) -> bool:
        if not self.ready or not self._inventory_initialized:
            return False
        self.ring_link.receive(amount)
        return True

    def reset_traps(self) -> bool:
        return self.ready and self.traps.reset()

    def close(self) -> None:
        """Stop managing the game. The ISO's loader patch stays in place."""
        try:
            if self.ready:
                if self.traps.managed:
                    self.traps.restore()
                self.vendor_rewards.close()
        finally:
            self.runtime.close()
            self.ready = False
            self.main_menu.shown = False

    def __repr__(self) -> str:
        return f"Core(module={self.module}, ready={self.ready})"
