import unittest
from argparse import Namespace

from BaseClasses import MultiWorld
from Options import OptionError
from worlds.AutoWorld import AutoWorldRegister

GAME = "Secret Agent Clank"
OPERATIVES = {"Qwark": 1, "Gadgetbots": 1, "Ratchet": 1, "Special Missions": 1}


def early_world(**options):
    world_type = AutoWorldRegister.world_types[GAME]
    multiworld = MultiWorld(1)
    multiworld.game = {1: GAME}
    multiworld.player_name = {1: "Tester"}
    multiworld.set_seed(1)
    args = Namespace()
    for name, option in world_type.options_dataclass.type_hints.items():
        setattr(args, name, {1: option.from_any(options.get(name, option.default))})
    multiworld.set_options(args)
    return multiworld.worlds[1]


def no_goals():
    return dict.fromkeys(AutoWorldRegister.world_types[GAME].options_dataclass.type_hints[
        "pick_and_mix_goal"].valid_keys, 0)


class OptionEnforcementTests(unittest.TestCase):
    def test_pick_and_mix_skill_points_need_a_pick(self):
        names = AutoWorldRegister.world_types[GAME].options_dataclass.type_hints["pick_and_mix_skill_points"].valid_keys
        world = early_world(skill_points="pick_and_mix", pick_and_mix_skill_points=dict.fromkeys(names, 0))
        with self.assertRaisesRegex(OptionError, "no skill points are picked"):
            world.generate_early()

    def test_pick_and_mix_goal_needs_a_pick(self):
        world = early_world(goal="pick_and_mix", pick_and_mix_goal=no_goals())
        with self.assertRaisesRegex(OptionError, "no goals are picked"):
            world.generate_early()

    def test_goal_enables_its_operative(self):
        world = early_world(goal="qwark_opera", operatives={**OPERATIVES, "Qwark": 0})
        with self.assertLogs(level="WARNING") as logs:
            world.generate_early()
        self.assertIn("Qwark has been turned on", logs.output[0])
        self.assertEqual(world.options.operatives.value["Qwark"], 1)

    def test_pick_and_mix_goal_enables_its_operatives(self):
        world = early_world(goal="pick_and_mix", operatives={**OPERATIVES, "Ratchet": 0, "Gadgetbots": 0},
                            pick_and_mix_goal={**no_goals(), "ratchet_prison_escape": 1, "defeat_klunk": 1})
        with self.assertLogs(level="WARNING") as logs:
            world.generate_early()
        self.assertEqual(len(logs.output), 1)
        self.assertEqual(world.options.operatives.value["Ratchet"], 1)
        self.assertEqual(world.options.operatives.value["Gadgetbots"], 0)

    def test_pick_and_mix_skill_points_accept_in_game_names(self):
        names = AutoWorldRegister.world_types[GAME].options_dataclass.type_hints["pick_and_mix_skill_points"].valid_keys
        self.assertIn("Silent Night", names)
        world = early_world(skill_points="pick_and_mix",
                            pick_and_mix_skill_points={**dict.fromkeys(names, 0), "Silent Night": 1})
        world.generate_early()

    def test_pick_and_mix_skill_points_skip_disabled_operatives(self):
        world = early_world(skill_points="pick_and_mix", operatives={**OPERATIVES, "Ratchet": 0})
        world.generate_early()
        world.create_regions()
        self.assertTrue(world.selected_skill_points)
        self.assertFalse(any("(Ratchet)" in name for name in world.selected_skill_points))

    def test_chalice_turns_on_keycard_checks(self):
        world = early_world(goal="chalice_of_power")
        with self.assertLogs(level="WARNING"):
            world.generate_early()
        self.assertTrue(world.options.keycards_and_alien_codes)

    def test_keycard_hunt_leaves_keycard_checks_off(self):
        world = early_world(goal="chalice_of_power", keycard_hunt=True)
        world.generate_early()
        self.assertFalse(world.options.keycards_and_alien_codes)

    def test_valid_options_pass(self):
        world = early_world()
        world.generate_early()
        self.assertFalse(world.options.keycards_and_alien_codes)
