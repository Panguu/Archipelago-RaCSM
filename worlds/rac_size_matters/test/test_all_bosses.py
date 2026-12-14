import unittest
from types import SimpleNamespace

from ..constants import Rac5CutsceneLocations as Cutscenes, Rac5Infobots, Rac5Locations
from ..core.location_checks import LocationChecks
from ..goals import OTHER_BOSSES, otto_lock_goals, selected_goals
from ..options import Goal
from .bases import RACSizeMatterTestBase

_OTTO = Cutscenes.QUODRONA_GOAL
_VICTORY = "All Bosses Completed"
_BASE = {"starting_weapons": 0, "starting_gadgets": 0}


def _names(test):
    return {location.name for location in test.multiworld.get_locations(test.player)}


class TestBossLockSelection(unittest.TestCase):
    def test_bosses_goal_locks_otto_behind_the_other_bosses(self):
        bosses = (Goal.option_defeat_all_bosses,)
        self.assertEqual(otto_lock_goals(bosses, True), bosses)
        self.assertEqual(otto_lock_goals(bosses, False), ())

    def test_pick_and_mix_bosses_alone_or_with_otto_locks(self):
        for picks in ({"Defeat All Bosses"}, {"Defeat All Bosses", "Defeat Otto"}):
            goals = selected_goals(Goal.option_pick_and_mix, picks)
            self.assertEqual(otto_lock_goals(goals, True), (Goal.option_defeat_all_bosses,), picks)
        goals = selected_goals(Goal.option_pick_and_mix, {"Defeat All Bosses", "Titanium Bolts"})
        self.assertEqual(
            otto_lock_goals(goals, True), (Goal.option_all_titanium_bolts, Goal.option_defeat_all_bosses)
        )


class TestDefeatAllBosses(RACSizeMatterTestBase):
    options = {"goal": "defeat_all_bosses", **_BASE}

    def test_victory_needs_every_boss_and_otto_stays_a_location(self):
        self.assertIn(_OTTO, _names(self))
        self.assertIn(_VICTORY, _names(self))
        self.collect_all_but(Rac5Infobots.DAYNI_MOON)
        # collect_all_but also collects the Victory event itself, so check its location instead.
        self.assertTrue(self.can_reach_location(_OTTO))
        self.assertFalse(self.can_reach_location(_VICTORY))
        self.collect_by_name(Rac5Infobots.DAYNI_MOON)
        self.assertTrue(self.can_reach_location(_VICTORY))


class TestLockOttoBehindBosses(RACSizeMatterTestBase):
    options = {"goal": "defeat_all_bosses", "lock_otto": True, **_BASE}

    def test_otto_waits_for_luna(self):
        self.assertTrue(self.world.options.lock_otto.value)
        self.collect_all_but(Rac5Infobots.DAYNI_MOON)
        self.assertFalse(self.can_reach_location(_OTTO))
        self.collect_by_name(Rac5Infobots.DAYNI_MOON)
        self.assertTrue(self.can_reach_location(_OTTO))


class TestPickAndMixBossesLock(RACSizeMatterTestBase):
    options = {"goal": "pick_and_mix", "pick_and_mix_goals": ["Defeat All Bosses"], "lock_otto": True, **_BASE}

    def test_lock_stays_on_and_otto_waits_for_luna(self):
        self.assertTrue(self.world.options.lock_otto.value)
        self.collect_all_but(Rac5Infobots.DAYNI_MOON)
        self.assertFalse(self.can_reach_location(_OTTO))


class TestClientBosses(unittest.TestCase):
    def core(self, checked=(), missions=(), lock_otto=False):
        return SimpleNamespace(
            _goal_reported=False,
            options=SimpleNamespace(goals=(Goal.option_defeat_all_bosses,), lock_otto=lock_otto),
            native=SimpleNamespace(checked=set(checked)),
            missions=SimpleNamespace(completed=set(missions)),
        )

    def test_status_needs_armour_drops_luna_and_otto(self):
        armour = (Rac5Locations.KALIDON_CHESTPLATE, Rac5Locations.CHALLAX_HELMET)
        luna = Cutscenes.DAYNI_MOON_LUNA
        status = LocationChecks(self.core(armour, (luna,))).goal_status()
        self.assertEqual(status, {Goal.option_defeat_all_bosses: False})
        status = LocationChecks(self.core(armour, (luna, _OTTO))).goal_status()
        self.assertEqual(status, {Goal.option_defeat_all_bosses: True})
        status = LocationChecks(self.core(armour[:1], (luna, _OTTO))).goal_status()
        self.assertEqual(status, {Goal.option_defeat_all_bosses: False})

    def test_lock_opens_once_the_other_bosses_fall(self):
        self.assertIsNone(LocationChecks(self.core()).otto_gate())
        self.assertFalse(LocationChecks(self.core(lock_otto=True)).otto_gate())
        self.assertTrue(LocationChecks(self.core(OTHER_BOSSES, lock_otto=True)).otto_gate())
