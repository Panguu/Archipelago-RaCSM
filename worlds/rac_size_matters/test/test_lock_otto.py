import unittest
from types import SimpleNamespace
from unittest.mock import Mock

from ..constants import Rac5CutsceneLocations as Cutscenes, Rac5Infobots
from ..core.location_checks import LocationChecks
from ..core.locations.titanium_bolt_locations import TITANIUM_BOLTS
from ..core.native_runtime import NativeRuntime
from ..goals import otto_lock_goals, selected_goals, validate_goals
from ..options import Goal
from .bases import RACSizeMatterTestBase

_OTTO = Cutscenes.QUODRONA_GOAL
_AFTER_EXIT = (Cutscenes.QUODRONA_CLONE, Cutscenes.QUODRONA_CHASE, Cutscenes.QUODRONA_MECHA)


def _names(test):
    return {location.name for location in test.multiworld.get_locations(test.player)}


class TestGoalSelection(unittest.TestCase):
    def test_lock_waits_on_every_other_pick_and_mix_goal(self):
        mixed = selected_goals(Goal.option_pick_and_mix, {"Defeat Otto", "Titanium Bolts", "Skill Points"})
        self.assertEqual(otto_lock_goals(mixed, True), (Goal.option_all_skill_points, Goal.option_all_titanium_bolts))
        self.assertEqual(otto_lock_goals(mixed, False), ())

    def test_lock_does_nothing_without_otto_and_another_goal(self):
        for goals in (
            selected_goals(Goal.option_pick_and_mix, {"Defeat Otto"}),
            selected_goals(Goal.option_pick_and_mix, {"Titanium Bolts"}),
            selected_goals(Goal.option_pick_and_mix, ()),
            selected_goals(Goal.option_defeat_otto, ()),
            selected_goals(Goal.option_all_titanium_bolts, ()),
        ):
            self.assertEqual(otto_lock_goals(goals, True), (), goals)


class TestLockOttoIgnoredWhenItCannotApply(RACSizeMatterTestBase):
    options = {"goal": "pick_and_mix", "pick_and_mix_goals": ["Defeat Otto"], "lock_otto": True,
               "all_cutscenes": True, "starting_weapons": 0, "starting_gadgets": 0}

    def test_otto_only_turns_lock_off(self):
        self.assertFalse(self.world.options.lock_otto.value)
        self.collect_all_but(Rac5Infobots.DAYNI_MOON)
        for name in (*_AFTER_EXIT, _OTTO):
            self.assertTrue(self.can_reach_location(name), name)


class TestLockOttoWithoutPickAndMix(RACSizeMatterTestBase):
    options = {"goal": "all_titanium_bolts", "lock_otto": True, "starting_weapons": 0, "starting_gadgets": 0}

    def test_lock_is_turned_off_and_the_dropdown_goal_is_kept(self):
        self.assertFalse(self.world.options.lock_otto.value)
        self.assertEqual(self.world.options.goal.value, Goal.option_all_titanium_bolts)
        self.assertIn("All Titanium Bolts Completed", _names(self))
        self.assertIn(_OTTO, _names(self))

    def test_warning_names_the_kept_goal(self):
        self.world.options.lock_otto.value = True
        with self.assertLogs(level="WARNING") as logs:
            validate_goals(self.world)
        self.assertIn("Goal All Titanium Bolts and Otto unlocked", logs.output[0])


class TestDefeatOttoIsNotGated(RACSizeMatterTestBase):
    options = {"all_cutscenes": True, "starting_weapons": 0, "starting_gadgets": 0}

    def test_the_story_does_not_wait_for_bolts(self):
        self.collect_all_but(Rac5Infobots.DAYNI_MOON)
        for name in _AFTER_EXIT:
            self.assertTrue(self.can_reach_location(name), name)


class TestAllTitaniumBolts(RACSizeMatterTestBase):
    options = {"goal": "all_titanium_bolts", "all_cutscenes": True, "starting_weapons": 0, "starting_gadgets": 0}

    def test_victory_needs_every_bolt_and_otto_stays_an_ungated_location(self):
        self.assertIn(_OTTO, _names(self))
        self.collect_all_but(Rac5Infobots.DAYNI_MOON)
        # collect_all_but also collects the Victory event itself, so check its location instead.
        self.assertFalse(self.can_reach_location("All Titanium Bolts Completed"))
        for name in (*_AFTER_EXIT, _OTTO):
            self.assertTrue(self.can_reach_location(name), name)
        self.collect_by_name(Rac5Infobots.DAYNI_MOON)
        self.assertTrue(self.can_reach_location("All Titanium Bolts Completed"))


class TestLockOttoBehindTitaniumBolts(RACSizeMatterTestBase):
    options = {"goal": "pick_and_mix", "pick_and_mix_goals": ["Defeat Otto", "Titanium Bolts"],
               "lock_otto": True, "all_cutscenes": True, "starting_weapons": 0, "starting_gadgets": 0}

    def test_otto_is_a_location_behind_every_bolt(self):
        self.assertIn(_OTTO, _names(self))
        self.collect_all_but(Rac5Infobots.DAYNI_MOON)
        for name in (*_AFTER_EXIT, _OTTO):
            self.assertFalse(self.can_reach_location(name), name)
        self.collect_by_name(Rac5Infobots.DAYNI_MOON)
        for name in (*_AFTER_EXIT, _OTTO):
            self.assertTrue(self.can_reach_location(name), name)


class TestPickAndMixWithoutLockIsNotGated(RACSizeMatterTestBase):
    options = {"goal": "pick_and_mix", "pick_and_mix_goals": ["Defeat Otto", "Titanium Bolts"],
               "all_cutscenes": True, "starting_weapons": 0, "starting_gadgets": 0}

    def test_otto_does_not_wait_for_bolts(self):
        self.collect_all_but(Rac5Infobots.DAYNI_MOON)
        for name in (*_AFTER_EXIT, _OTTO):
            self.assertTrue(self.can_reach_location(name), name)


class TestLockOttoBehindSkillPoints(RACSizeMatterTestBase):
    options = {"goal": "pick_and_mix", "pick_and_mix_goals": ["Defeat Otto", "Skill Points"],
               "lock_otto": True, "skill_points": "easy", "starting_weapons": 0, "starting_gadgets": 0}

    def test_lock_stays_on_and_the_seed_stays_beatable(self):
        self.assertTrue(self.world.options.lock_otto.value)
        self.assertFalse(self.can_reach_location(_OTTO))


class TestClientGate(unittest.TestCase):
    def core(self, goals, completed, lock_otto=True):
        return SimpleNamespace(
            options=SimpleNamespace(goals=goals, lock_otto=lock_otto),
            native=SimpleNamespace(allowed_locations=set(TITANIUM_BOLTS)),
            bolts=SimpleNamespace(completed=set(completed)),
        )

    def test_gate_follows_collected_bolts_only_when_locked(self):
        gated = selected_goals(Goal.option_pick_and_mix, {"Defeat Otto", "Titanium Bolts"})
        self.assertIsNone(LocationChecks(self.core((Goal.option_defeat_otto,), ())).otto_gate())
        self.assertIsNone(LocationChecks(self.core(gated, (), lock_otto=False)).otto_gate())
        self.assertFalse(LocationChecks(self.core(gated, list(TITANIUM_BOLTS)[1:])).otto_gate())
        self.assertTrue(LocationChecks(self.core(gated, TITANIUM_BOLTS)).otto_gate())

    def test_opening_the_gate_on_quodrona_reloads_it(self):
        runtime = NativeRuntime.__new__(NativeRuntime)
        runtime.pine = Mock()
        runtime._otto_gate = False
        runtime.quodrona_gate = SimpleNamespace(installed=True, gate_flag=0x1234)
        runtime.module = 10
        runtime.otto_gate = True
        runtime.pine.write_int32.assert_called_once_with(0x1234, 1)
        self.assertIsNone(runtime.module)

    def test_a_shut_gate_elsewhere_changes_nothing(self):
        runtime = NativeRuntime.__new__(NativeRuntime)
        runtime.pine = Mock()
        runtime._otto_gate = None
        runtime.quodrona_gate = None
        runtime.module = 3
        runtime.otto_gate = False
        runtime.pine.write_int32.assert_not_called()
        self.assertEqual(runtime.module, 3)
