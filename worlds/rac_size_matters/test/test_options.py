from ..constants.nanotech_levels import Rac5NanotechLevels
from ..items import (
    ALL_ITEMS,
    ARMOUR_ITEM_TABLE,
    ARMOUR_PROGRESSIVE_ITEM_TABLE,
    GADGET_ITEM_TABLE,
    PROGRESSIVE_WEAPON_NAME,
    WEAPON_ITEM_TABLE,
    WEAPON_PROGRESSIVE_ITEM_TABLE,
    WEAPON_PROGRESSIVE_STEPS,
)
from ..locations import (
    ALL_LOCATIONS,
    ARMOUR_PICKUP_LOCATIONS,
    ARMOUR_SET_CHECK_LOCATIONS,
    CHALLENGE_MODE_1_ARMOUR_LOCATIONS,
    CHALLENGE_MODE_2_ARMOUR_LOCATIONS,
    GIANT_CLANK_LOCATIONS,
)
from .bases import ALL_PLANETS, RACSizeMatterTestBase

_CHALLENGE_MODE_ARMOUR = CHALLENGE_MODE_1_ARMOUR_LOCATIONS | CHALLENGE_MODE_2_ARMOUR_LOCATIONS


class OptionsTestBase(RACSizeMatterTestBase):
    def location_names(self) -> set[str]:
        return {location.name for location in self.multiworld.get_locations(self.player)}

    def pool_names(self) -> list[str]:
        return [item.name for item in self.multiworld.itempool]

    def precollected(self, table) -> list[str]:
        return [item.name for item in self.multiworld.precollected_items[self.player] if item.name in table]


class TestDefaults(OptionsTestBase):
    def test_ids_are_unique(self) -> None:
        for table in (ALL_LOCATIONS, ALL_ITEMS):
            ids = [data.code for data in table.values()]
            self.assertEqual(len(ids), len(set(ids)))


class TestLinkOptions(OptionsTestBase):
    run_default_tests = False
    options = {"ring_link": "share_bolts", "trap_link": True, "trap_weight": {"Trap: No Clank": 0}}

    def test_link_options_reach_slot_data(self) -> None:
        data = self.world.fill_slot_data()
        self.assertTrue(data["ring_link"])
        self.assertTrue(data["trap_link"])
        self.assertEqual(data["trap_weight"]["Trap: No Clank"], 0)
        self.assertEqual(data["ring_link_base"], 1000)


class TestProgressiveItems(OptionsTestBase):
    options = {
        "progressive_weapons": 1,
        "progressive_armour": 1,
        "challenge_mode": 2,
        "starting_weapons": 0,
        "armour_set_checks": 1,
        "giant_clank": 1,
        "skill_points": 2,
        "all_cutscenes": 1,
        "clank_challenges": 2,
        "skyboard_challenges": 1,
        "enable_clank_challenge_skill_points": 1,
        "enable_skyboard_challenge_skill_points": 1,
    }

    def test_pool(self) -> None:
        pool = self.pool_names()
        for display, steps in WEAPON_PROGRESSIVE_STEPS.items():
            self.assertEqual(pool.count(PROGRESSIVE_WEAPON_NAME[display]), steps, display)
        for name in ARMOUR_PROGRESSIVE_ITEM_TABLE:
            self.assertIn(name, pool)
        for name in (*WEAPON_ITEM_TABLE, *ARMOUR_ITEM_TABLE):
            self.assertNotIn(name, pool)

    def test_optional_locations_present(self) -> None:
        names = self.location_names()
        self.assertLessEqual(set(ARMOUR_SET_CHECK_LOCATIONS), names)
        self.assertLessEqual(set(GIANT_CLANK_LOCATIONS), names)
        self.assertLessEqual(set(ARMOUR_PICKUP_LOCATIONS), names)


class TestIndividualItems(OptionsTestBase):
    options = {
        "progressive_weapons": 0,
        "progressive_armour": 0,
        "challenge_mode": 2,
        "starting_weapons": 0,
        "starting_gadgets": 0,
        "armour_set_checks": 0,
        "giant_clank": 0,
        "skill_points": 2,
    }

    def test_pool(self) -> None:
        pool = self.pool_names()
        for name in (*WEAPON_ITEM_TABLE, *ARMOUR_ITEM_TABLE, *GADGET_ITEM_TABLE):
            self.assertEqual(pool.count(name), 1, name)
        for name in (*WEAPON_PROGRESSIVE_ITEM_TABLE, *ARMOUR_PROGRESSIVE_ITEM_TABLE):
            self.assertNotIn(name, pool)

    def test_optional_locations_excluded(self) -> None:
        names = self.location_names()
        self.assertFalse(names & set(ARMOUR_SET_CHECK_LOCATIONS))
        self.assertFalse(names & set(GIANT_CLANK_LOCATIONS))
        self.assertLessEqual(set(ARMOUR_PICKUP_LOCATIONS) - set(GIANT_CLANK_LOCATIONS) - _CHALLENGE_MODE_ARMOUR, names)


class TestStartingItems(OptionsTestBase):
    run_default_tests = False
    options = {"progressive_weapons": 0, "starting_weapons": 3, "starting_gadgets": 2, "starting_bolts": 1000}

    def test_precollected_and_removed_from_pool(self) -> None:
        weapons = self.precollected(WEAPON_ITEM_TABLE)
        gadgets = self.precollected(GADGET_ITEM_TABLE)
        self.assertEqual((len(weapons), len(gadgets)), (3, 2))
        self.assertFalse(set(weapons + gadgets) & set(self.pool_names()))
        self.assertTrue(self.precollected({"Bolts"}))


class TestStartingEveryGadget(OptionsTestBase):
    options = {"starting_weapons": 0, "starting_gadgets": 8, "starting_bolts": 0}

    def test_precollected_and_removed_from_pool(self) -> None:
        self.assertEqual(set(self.precollected(GADGET_ITEM_TABLE)), set(GADGET_ITEM_TABLE))
        self.assertFalse(set(GADGET_ITEM_TABLE) & set(self.pool_names()))
        self.assertFalse(self.precollected({**WEAPON_ITEM_TABLE, **WEAPON_PROGRESSIVE_ITEM_TABLE}))
        self.assertFalse(self.precollected({"Bolts"}))


_NANOTECH = {"nanotech_level_interval": 5, "nanotech_level_max": 75}


class TestNanotechWithoutChallengeMode(OptionsTestBase):
    options = {**_NANOTECH, "challenge_mode": 0}

    def test_max_clamped_to_50(self) -> None:
        self.assertEqual(self.world.options.nanotech_level_max.value, 50)
        names = self.location_names()
        self.assertIn(Rac5NanotechLevels.LEVEL_50, names)
        self.assertNotIn(Rac5NanotechLevels.LEVEL_55, names)


class TestNanotechProgressiveChallengeMode(OptionsTestBase):
    options = {**_NANOTECH, "nanotech_experience_multiplier": 10, "challenge_mode": 1,
               "progressive_challenge_mode": 1}

    def test_levels_above_50_need_challenge_mode(self) -> None:
        self.assertIn(Rac5NanotechLevels.LEVEL_75, self.location_names())
        self.collect_by_name(ALL_PLANETS)
        self.assertTrue(self.can_reach_location(Rac5NanotechLevels.LEVEL_50))
        self.assertFalse(self.can_reach_location(Rac5NanotechLevels.LEVEL_55))
        self.collect_by_name("Progressive Challenge Mode")
        self.assertTrue(self.can_reach_location(Rac5NanotechLevels.LEVEL_55))
