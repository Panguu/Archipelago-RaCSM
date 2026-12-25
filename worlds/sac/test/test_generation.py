import json
import unittest
from typing import ClassVar

from BaseClasses import CollectionState
from worlds.sac.constants import (
    PROGRESSIVE_WRENCH,
    SACCases,
    SACMissionLocations,
    SACRatchetChallengeLocations,
    SACRatchetWeapons,
)
from worlds.sac.locations import CASE_REGIONS, SACLocationType
from worlds.sac.locations.nanotech import RATCHET_NANOTECH_LOCATIONS
from worlds.sac.options import SLOT_DATA_OPTIONS, SecretAgentClankOptions
from worlds.sac.rules.rule_helpers import RATCHET_COMBAT_WEAPONS
from worlds.sac.world import SecretAgentClankWorld

from . import SACTestBase

# Changing one of these breaks seeds made with an earlier version, so only do it on purpose.
PINNED_ITEM_IDS = {
    "Shock Rocket (Ratchet)": 77800000,
    "Case File (Clank): Boltaire Museum": 77800037,
    "Red Keycard": 77800137,
    "Damage Trap": 77800149,
    "Old Timey Trap": 77800150,
    "Kapow Trap": 77800151,
}
PINNED_LOCATION_IDS = {
    "Boltaire (Clank) - Boltaire Museum: Dual Lacerators Pickup": 77800000,
    "High Impact Treehouse (Special Missions) - High Impact Treehouse: B - Mine?": 77800669,
}


class TestDefault(SACTestBase):
    def test_goal_needs_items(self):
        self.assertFalse(self.multiworld.can_beat_game(CollectionState(self.multiworld)))

    def test_starting_cases_reachable(self):
        for case in (self.world.starting_case, self.world.second_starting_case):
            with self.subTest(case=case):
                self.assertTrue(self.can_reach_region(case))

    def test_slot_data(self):
        slot_data = self.world.fill_slot_data()
        json.dumps(slot_data)
        self.assertIn("Clank", slot_data["operatives"])
        self.assertEqual(slot_data["starting_case"], self.world.starting_case)


class TestProgressive(SACTestBase):
    options: ClassVar[dict] = {
        "progressive_weapons": "automatic", "ng_plus": 2, "progressive_wrench": "start_with_wrench",
        "weapon_level_checks": "all", "clank_nanotech_checks": True, "ratchet_nanotech_checks": True,
    }


class TestEverythingOnChalice(SACTestBase):
    options: ClassVar[dict] = {
        "infobots": "progressive_planet", "missions": "all_missions", "all_cutscenes": True,
        "keycards_and_alien_codes": True, "treehouse_ratchet_challenges": True, "keycard_hunt": True,
        "goal": "chalice_of_power",
    }


class TestNoRatchet(SACTestBase):
    options: ClassVar[dict] = {
        "operatives": {"Qwark": 1, "Gadgetbots": 1, "Ratchet": 0, "Special Missions": 1},
        "skill_points": "hard", "random_skill_points": 5, "goal": "any",
    }

    def test_no_ratchet_locations(self):
        self.assertFalse([location.name for location in self.multiworld.get_locations(self.player)
                          if "(Ratchet)" in location.name])


class TestClankOnly(SACTestBase):
    options: ClassVar[dict] = {
        "operatives": {"Qwark": 0, "Gadgetbots": 0, "Ratchet": 0, "Special Missions": 0},
        "goal": "defeat_klunk", "stealth_takedown_checks": 2, "trap_chance": 50,
    }


class TestRatchetChallengesNeedAWeapon(SACTestBase):
    options: ClassVar[dict] = {"starting_weapons": 0, "treehouse_ratchet_challenges": True,
                               "ratchet_nanotech_checks": True}

    @property
    def case_complete(self):
        return next(location.name for location in CASE_REGIONS[SACCases.MAX_SECURITY_CELLS].locations
                    if location.type == SACLocationType.CASE_COMPLETE)

    def test_challenges_missions_and_nanotech_need_a_ratchet_weapon(self):
        state = CollectionState(self.multiworld)
        for item in self.multiworld.itempool:
            if item.player == self.player and item.name not in RATCHET_COMBAT_WEAPONS:
                state.collect(item, prevent_sweep=True)
        locations = [self.multiworld.get_location(name, self.player)
                     for name in (SACRatchetChallengeLocations.MAX_SECURITY_CELLS_KARMIC_BREAKDOWN,
                                  RATCHET_NANOTECH_LOCATIONS[0].name, self.case_complete)]
        for location in locations:
            self.assertFalse(location.can_reach(state), location.name)
        state.collect(self.world.create_item(SACRatchetWeapons.WALLOPER), prevent_sweep=True)
        for location in locations:
            self.assertTrue(location.can_reach(state), location.name)


class TestMessHallNeedsWrenchAndWeapon(SACTestBase):
    options: ClassVar[dict] = {"starting_weapons": 0, "progressive_wrench": "all_progressive",
                               "missions": "all_missions"}

    def test_missions_and_challenges_need_both(self):
        state = CollectionState(self.multiworld)
        for item in self.multiworld.itempool:
            if item.player == self.player and item.name not in {*RATCHET_COMBAT_WEAPONS, PROGRESSIVE_WRENCH}:
                state.collect(item, prevent_sweep=True)
        locations = [self.multiworld.get_location(name, self.player)
                     for name in (SACMissionLocations.THE_MESS_HALL_NO_TIME_FOR_SECONDS,
                                  SACMissionLocations.THE_MESS_HALL_THE_LUNCH_MENU_FOREVER,
                                  SACRatchetChallengeLocations.THE_MESS_HALL_NAILS_FOR_BREAKFAST)]
        for item in (SACRatchetWeapons.WALLOPER, PROGRESSIVE_WRENCH):
            for location in locations:
                self.assertFalse(location.can_reach(state), (item, location.name))
            state.collect(self.world.create_item(item), prevent_sweep=True)
        for location in locations:
            self.assertTrue(location.can_reach(state), location.name)


class IdTests(unittest.TestCase):
    def test_ids_unique_and_pinned(self):
        for table, pinned in ((SecretAgentClankWorld.item_name_to_id, PINNED_ITEM_IDS),
                              (SecretAgentClankWorld.location_name_to_id, PINNED_LOCATION_IDS)):
            self.assertEqual(len(set(table.values())), len(table))
            for name, code in pinned.items():
                self.assertEqual(table.get(name), code, name)

    def test_slot_data_options_exist(self):
        options = SecretAgentClankOptions.type_hints
        self.assertFalse([name for name in SLOT_DATA_OPTIONS if name not in options])
