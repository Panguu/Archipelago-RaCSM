import json
import re
import unittest
from pathlib import Path

from ..constants import Rac5CutsceneLocations as Cutscenes, Rac5Planets
from ..core import planet_progress as progress
from ..core.patches import asm as m, ship_menu
from ..locations import ALL_LOCATIONS
from ..options import Goal
from .test_native_patches import CPU, SHIP_FIXTURES, Memory


def plain(text):
    return re.sub("\x90.", "", text, flags=re.S)


FIXTURES = json.loads((Path(__file__).parent / "fixtures/ship_progress_us.json").read_text())


class TestPlanetProgress(unittest.TestCase):
    def test_seed_filtered_counts_and_no_cutscene_double_count(self):
        names = {name for name, loc in ALL_LOCATIONS.items() if loc.planet == Rac5Planets.KALIDON}
        tracked = {"skill_point", "titanium_bolt", "cutscene", "story_mission"}
        allowed = {name for name in names if ALL_LOCATIONS[name].categories & tracked}
        # Exclude an otherwise valid location to simulate a seed option filter.
        excluded = next(name for name in allowed if "skill_point" in ALL_LOCATIONS[name].categories)
        allowed.remove(excluded)
        checked = {excluded, *sorted(allowed)[::2]}
        result = plain(progress.describe(3, allowed, checked))
        rows = dict(line.split(": ") for line in result.splitlines())
        for label, category in [("Skill points", "skill_point"), ("Titanium bolts", "titanium_bolt"),
                                ("Cutscenes", "cutscene"), ("Missions", "story_mission")]:
            group = {n for n in allowed if category in ALL_LOCATIONS[n].categories}
            if group:
                self.assertEqual(rows[label], f"{len(group & checked)}/{len(group)}")
        total = sum(int(value.split("/")[1]) for value in rows.values())
        self.assertEqual(total, len(allowed))

    def test_every_enabled_location_has_one_category_on_its_planet(self):
        allowed = set(ALL_LOCATIONS)
        for destination in progress.DESTINATIONS:
            with self.subTest(destination=destination):
                result = plain(progress.describe(destination, allowed, allowed))
                expected = sum(progress.on_destination(loc, destination) for loc in ALL_LOCATIONS.values())
                totals = [tuple(map(int, line.rsplit(": ", 1)[1].split("/"))) for line in result.splitlines()]
                self.assertTrue(all(done == total for done, total in totals))
                self.assertEqual(sum(total for _, total in totals), expected)
                self.assertLess(len(result.encode("ascii")), 1024)

    def test_omega_visits_separate_races_and_story_events(self):
        allowed = set(ALL_LOCATIONS)
        first = progress.describe(6, allowed, set())
        second = progress.describe(23, allowed, set())
        self.assertNotIn("Skyboard challenges:", first)
        self.assertIn("Skyboard challenges: 0/4", plain(second))
        self.assertTrue(progress.on_destination(ALL_LOCATIONS[Cutscenes.OUTPOST_OMEGA_ESCAPE], 6))
        self.assertFalse(progress.on_destination(ALL_LOCATIONS[Cutscenes.OUTPOST_OMEGA_ESCAPE], 23))
        self.assertFalse(progress.on_destination(ALL_LOCATIONS[Cutscenes.OUTPOST_OMEGA_REMATCH], 6))
        self.assertTrue(progress.on_destination(ALL_LOCATIONS[Cutscenes.OUTPOST_OMEGA_REMATCH], 23))

    def test_goal_event_without_item_location_and_partial_goal_progress(self):
        goal = Cutscenes.QUODRONA_GOAL
        self.assertEqual(progress.describe(10, set(), set(), (Goal.option_defeat_otto,)),
                         "\x90\x01Goal condition: \x90\x010/1\x90\x01")
        self.assertEqual(progress.describe(10, set(), set(), (Goal.option_defeat_otto,), {goal}),
                         "\x90\x01Goal condition: \x90\x0b1/1\x90\x01")
        # The Otto event is never in UT's location list, so it must not read as unavailable.
        self.assertEqual(progress.describe(10, set(), set(), (Goal.option_defeat_otto,), in_logic=set()),
                         "\x90\x01Goal condition: \x90\x010/1\x90\x01")
        allowed = set(ALL_LOCATIONS)
        requirements = {
            n for n, loc in ALL_LOCATIONS.items()
            if loc.planet == Rac5Planets.METALIS
            and (loc.categories & progress.TIERED_SKILL_POINT_CATEGORIES or loc.completed.source == "challenges")
        }
        result = progress.describe(4, allowed, set(), (Goal.option_all_skill_points, Goal.option_all_clank_challenges),
                                   set(sorted(requirements)[:2]))
        self.assertIn(f"Goal condition: 2/{len(requirements)}", plain(result))
        self.assertEqual(progress.describe(24, set(), set()), "No location checks on this planet.")
        self.assertIn("Waiting", progress.describe(1, None, set()))

    def make_plan(self, name):
        p = Memory()
        p.data[:] = bytes(len(p.data))
        key = "MOO2" if name == "outpost_omega_2" else name
        for address, data in SHIP_FIXTURES[key]["segments"] + FIXTURES[name]["segments"]:
            p.write_bytes(address, bytes.fromhex(data))
        plan = ship_menu.prepare(p, code_start=0xD00000, code=p.read_bytes(0xD00000, 0x500000), progress=True)
        self.assertEqual(plan.progress_header, FIXTURES[name]["header"])
        self.assertEqual(plan.progress_buffer, FIXTURES[name]["buffer"])
        return p, plan

    def test_native_description_uses_summary_and_special_planets_keep_details(self):
        for name in FIXTURES:
            with self.subTest(planet=name):
                p, plan = self.make_plan(name)
                baseline = bytes(p.data)
                plan.install()
                # Execute the replacement description path to the native
                # scrolling box; it must supply our buffer regardless of S2.
                edit = next(e for e in plan.edits if len(e.original) == 16)
                offset = int.from_bytes(edit.replacement[8:10], "little", signed=True)
                target = edit.address + 12 + offset * 4
                cpu = CPU(p)
                cpu.r[m.S2] = 0
                cpu.run(edit.address, stop=target)
                self.assertEqual(cpu.r[m.S1], plan.progress_buffer)
                # Special-destination guard skips native bolt statistics but
                # must land on the null-row check, not beyond the description.
                guard = next(e for e in plan.edits if len(e.original) == 40)
                stop = (p.read_int32(guard.address + 12) & 0x3FFFFFF) << 2
                self.assertEqual(p.read_int32(stop), 0x12600043)
                cpu.r[m.A0] = 24
                cpu.run(guard.address, stop=stop)
                plan.restore()
                self.assertEqual(bytes(p.data), baseline)

    def test_live_highlighting_completion_updates_and_storage_bounds(self):
        p, plan = self.make_plan("kalidon")
        plan.install()
        header, buffer = plan.progress_header, plan.progress_buffer
        table, row = 0x310000, 0x320000
        p.write_int32(header, table)
        p.write_int32(header + 4, 1)
        p.write_int32(header + 8, 0)
        p.write_int32(table, row)
        p.write_int32(row + 0xD0, 6)
        p.write_int32(row + 0xD4, 0)
        seen = []
        def summary(destination):
            seen.append(destination)
            return f"Skill points: {len(seen)}/2"
        before = p.read_bytes(buffer - 0xC00, 0xC00)
        progress.refresh(plan, summary)
        self.assertEqual(seen, [23])
        self.assertTrue(p.read_bytes(buffer, 32).startswith(b"Skill points: 1/2\0"))
        p.write_int32(row + 0xD4, 1)
        progress.refresh(plan, summary)
        self.assertEqual(seen, [23, 6])
        self.assertTrue(p.read_bytes(buffer, 32).startswith(b"Skill points: 2/2\0"))
        self.assertEqual(p.read_bytes(buffer - 0xC00, 0xC00), before)
        plan._validate(replacement=True)
        p.write_int32(header + 4, 13)
        with self.assertRaises(RuntimeError):
            progress.refresh(plan, summary)


class TestPlanetProgressColours(unittest.TestCase):
    def setUp(self):
        self.kalidon = {name for name, loc in ALL_LOCATIONS.items()
                        if loc.planet == Rac5Planets.KALIDON and "titanium_bolt" in loc.categories}

    def line(self, result, label):
        # 0x0A is also the blue colour index, so only split on newlines outside a 0x90 pair.
        return next(line for line in re.split("(?<!\x90)\n", result)
                    if plain(line).startswith(label + ":"))

    def count(self, result, label):
        return self.line(result, label).split(": ", 1)[1]

    def test_label_is_white_and_count_is_green_when_complete_otherwise_white(self):
        total = len(self.kalidon)
        result = progress.describe(3, self.kalidon, self.kalidon)
        self.assertEqual(self.line(result, "Titanium bolts"),
                         f"\x90\x01Titanium bolts: \x90\x0b{total}/{total}\x90\x01")
        self.assertEqual(self.line(progress.describe(3, self.kalidon, set()), "Titanium bolts"),
                         f"\x90\x01Titanium bolts: \x90\x010/{total}\x90\x01")

    def test_an_unchecked_hint_turns_the_count_blue_until_it_is_complete(self):
        hinted = sorted(self.kalidon)[0]
        result = progress.describe(3, self.kalidon, set(), hinted={hinted}, in_logic=set())
        self.assertTrue(self.count(result, "Titanium bolts").startswith("\x90\x0a0/"))
        checked_hint = progress.describe(3, self.kalidon, {hinted}, hinted={hinted})
        self.assertTrue(self.count(checked_hint, "Titanium bolts").startswith("\x90\x01"))
        done = progress.describe(3, self.kalidon, self.kalidon, hinted={hinted})
        self.assertTrue(self.count(done, "Titanium bolts").startswith("\x90\x0b"))

    def test_count_is_red_only_when_nothing_remaining_is_in_logic(self):
        first, *rest = sorted(self.kalidon)
        unavailable = progress.describe(3, self.kalidon, {first}, in_logic={first})
        self.assertTrue(self.count(unavailable, "Titanium bolts").startswith("\x90\x03"))
        reachable = progress.describe(3, self.kalidon, set(), in_logic={rest[0]})
        self.assertTrue(self.count(reachable, "Titanium bolts").startswith("\x90\x01"))
        no_tracker = progress.describe(3, self.kalidon, set())
        self.assertTrue(self.count(no_tracker, "Titanium bolts").startswith("\x90\x01"))

    def test_colour_escapes_reach_memory_as_single_bytes(self):
        from types import SimpleNamespace
        from unittest.mock import Mock

        memory = Memory()
        header, buffer, table, row = 0x300000, 0x300100, 0x310000, 0x320000
        for address, value in ((header, table), (header + 4, 1), (header + 8, 0), (table, row), (row + 0xD0, 3)):
            memory.write_int32(address, value)
        plan = SimpleNamespace(pine=memory, progress_header=header, progress_buffer=buffer, _validate=Mock())
        progress.refresh(plan, lambda _: "\x90\x0eSkill points: 1/1\x90\x01")
        self.assertTrue(memory.read_bytes(buffer, 24).startswith(b"\x90\x0eSkill points: 1/1\x90\x01\0"))


class TestPlanetProgressRuntime(unittest.TestCase):
    def test_a_bad_menu_read_disables_progress_without_blocking_checks(self):
        from types import SimpleNamespace
        from unittest.mock import Mock, patch

        from ..core.menu import MenuStateValue
        from ..core.native_runtime import NativeRuntime

        runtime = NativeRuntime.__new__(NativeRuntime)
        runtime.pine = Mock()
        runtime.ship_menu = SimpleNamespace(progress_header=0x1073280)
        runtime.planet_summary = Mock()
        runtime.reward_menus = runtime.treehouse_grindrail = runtime.balance_callback = None
        runtime.connection_warning = runtime.presentation = runtime.pickup = runtime.armour = runtime.toast = None
        runtime._presentation_pending = runtime._reward_menus_pending = None
        native_plan = Mock(tables={"titan": 0x300000}, locations={"titan": {}})
        menu = SimpleNamespace(get=lambda: MenuStateValue.PLANET_MENU)
        planet = SimpleNamespace(is_ready=True, planet_id=3, menu=menu)
        runtime.vendor = SimpleNamespace(planet=planet, native_plan=native_plan)
        runtime._eligible_titans = lambda: set()
        with patch("worlds.rac_size_matters.core.native_runtime.planet_progress.refresh",
                   side_effect=RuntimeError("Invalid ship progress selection")) as refresh, \
                self.assertLogs("CommonClient", "WARNING") as logs:
            runtime._poll()
            runtime._poll()
        refresh.assert_called_once()
        self.assertIsNone(runtime.ship_menu.progress_header)
        self.assertIn("Planet progress disabled", logs.output[0])
        self.assertEqual(native_plan._validate.call_count, 2)
