"""Single-weapon generation regressions, including deterministic option fuzzing."""
import random
import unittest

from Fill import distribute_items_restrictive
from test.general import gen_steps, setup_multiworld

from Options import OptionError
from worlds.AutoWorld import call_all

from ..data.weapons import WEAPON_DATA
from ..items import NG_PLUS_WEAPONS, PROGRESSIVE_WEAPON_NAME, WEAPON_ITEM_TABLE
from ..world import RACSizeMatterWorld

# Seeds whose options leave fewer locations than items; generation must refuse them.
TOO_FEW_LOCATIONS_SEEDS = frozenset({4016})
LONG_PROJECTILES = tuple(name for name, weapon in WEAPON_DATA.items() if weapon.is_long_projectile)


class TestWeaponGeneration(unittest.TestCase):
    def test_ryno_enables_ng_plus(self):
        mw = setup_multiworld(RACSizeMatterWorld, options={
            "single_weapon_mode": "ryno", "ng_plus_items": 0,
        })
        self.assertTrue(mw.worlds[1].options.ng_plus_items)

    def test_dropdown_choices_and_default(self):
        from ..options import SingleWeaponMode
        self.assertEqual(SingleWeaponMode.default, SingleWeaponMode.option_off)
        self.assertEqual(SingleWeaponMode(0).enabled_weapons, frozenset(WEAPON_DATA))
        self.assertEqual(set(SingleWeaponMode.name_lookup.values()),
                         {"off", *(name.lower().replace(" ", "_") for name in LONG_PROJECTILES)})

    def test_single_weapon_with_default_starting_count(self):
        for weapon in LONG_PROJECTILES:
            for progressive in range(3):
                with self.subTest(weapon=weapon, progressive=progressive):
                    mw = setup_multiworld(RACSizeMatterWorld, seed=42, options={
                        "single_weapon_mode": weapon.lower().replace(" ", "_"), "progressive_weapons": progressive,
                    })
                    expected = PROGRESSIVE_WEAPON_NAME[weapon] if progressive else weapon
                    weapons = [item.name for item in mw.precollected_items[1]
                               if item.name in WEAPON_ITEM_TABLE
                               or item.name in PROGRESSIVE_WEAPON_NAME.values()]
                    self.assertEqual(weapons, [expected])
                    distribute_items_restrictive(mw)
                    self.assertTrue(mw.can_beat_game())
                    self.assertTrue(mw.fulfills_accessibility())

    def test_single_weapon_option_fuzz(self):
        # Every long-range projectile, with and without precollection, across progressive modes,
        # planet starts, optional checks and Challenge Mode. Seeds reproduce failures.
        for index, weapon in enumerate(LONG_PROJECTILES):
            for case in range(30):
                seed = index * 1000 + case
                rng = random.Random(seed)
                options = {
                    "single_weapon_mode": weapon.lower().replace(" ", "_"),
                    "starting_weapons": case % 3,
                    "starting_gadgets": rng.randrange(9),
                    "progressive_weapons": (case // 3) % 3,
                    "progressive_mods": rng.randrange(2),
                    "progressive_armour": rng.randrange(3),
                    "random_starting_planet": rng.randrange(3),
                    "ng_plus_items": 1 if weapon in NG_PLUS_WEAPONS else rng.randrange(2),
                    "challenge_mode": rng.randrange(3),
                    "progressive_challenge_mode": rng.randrange(2),
                    "all_missions": rng.randrange(2),
                    "all_cutscenes": rng.randrange(2),
                    "armour_set_checks": rng.randrange(2),
                    "skill_points": rng.randrange(3),
                    "clank_challenges": rng.randrange(3),
                    "skyboard_challenges": rng.randrange(2),
                    "giant_clank": rng.randrange(2),
                    "enable_clank_challenge_skill_points": rng.randrange(2),
                    "enable_skyboard_challenge_skill_points": rng.randrange(2),
                    "shrink_ray_options": rng.randrange(3),
                    "weapon_level_checks": rng.randrange(5),
                    "nanotech_level_interval": rng.choice((0, 1, 5, 10, 25)),
                    "nanotech_level_max": rng.randrange(6, 76),
                }
                with self.subTest(weapon=weapon, seed=seed, options=options):
                    if seed in TOO_FEW_LOCATIONS_SEEDS:
                        with self.assertRaisesRegex(OptionError, "Not enough location options enabled"):
                            setup_multiworld(RACSizeMatterWorld, seed=seed, options=options)
                        continue
                    mw = setup_multiworld(RACSizeMatterWorld, seed=seed, options=options)
                    self.assertEqual(len(mw.itempool), len(mw.get_unfilled_locations()))
                    state = mw.get_all_state(False)
                    self.assertEqual([], [loc.name for loc in mw.get_locations() if not loc.can_reach(state)])
                    distribute_items_restrictive(mw)
                    self.assertTrue(mw.can_beat_game())
                    self.assertTrue(mw.fulfills_accessibility())


class TestTrackerPreplacedItems(unittest.TestCase):
    def test_tracker_regen_keeps_rolled_starting_items(self):
        options = {"starting_weapons": 3, "starting_gadgets": 3, "random_starting_planet": "weighted"}
        for seed in range(10):
            with self.subTest(seed=seed):
                mw = setup_multiworld(RACSizeMatterWorld, seed=seed, options=options)
                slot = mw.worlds[1].fill_slot_data()
                ut = setup_multiworld(RACSizeMatterWorld, steps=(), seed=seed + 1000)
                ut.re_gen_passthrough = {RACSizeMatterWorld.game: slot}
                for step in gen_steps:
                    call_all(ut, step)
                self.assertEqual(ut.worlds[1].preplaced_items, mw.worlds[1].preplaced_items)
                self.assertEqual(ut.worlds[1].starting_planet_id, mw.worlds[1].starting_planet_id)
                self.assertEqual(sorted(item.name for item in ut.itempool if item.advancement),
                                 sorted(item.name for item in mw.itempool if item.advancement))
