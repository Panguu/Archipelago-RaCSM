import json
import unittest
from pathlib import Path
from types import SimpleNamespace

from ..client.vendor_scouts import VendorReward, VendorScouts
from ..constants import Rac5ClankChallenges as C, Rac5SkyboardChallenges as S
from ..core import reward_menus as native
from ..core.menu import MenuStateValue as Menu
from ..core.display_text import TextColour
from ..core.native_runtime import NativeRuntime
from ..core.patches.asm import packed
from ..core.vendor_presentation import RENDER_SIGNATURE, VendorPresentation
from .test_native_patches import Memory

FIXTURES = json.loads((Path(__file__).parent / "fixtures/reward_menus_us.json").read_text())


class TestRewardMenus(unittest.TestCase):
    def make_menu(self, name):
        fixture = FIXTURES[name]
        p = Memory()
        for address, data in fixture["segments"]:
            p.write_bytes(address, bytes.fromhex(data))
        render = 0xD00000
        p.write_bytes(render, RENDER_SIGNATURE)
        text = VendorPresentation(p, render, 0, 0, 0, 0, 0)
        text.string_entries = {}
        menu = native.prepare(p, 0xD00000, p.read_bytes(0xD00000, 0x500000), text, 0x1800000, fixture["planet"])
        return p, text, menu

    def strings(self, p, text, ids):
        for i, id in enumerate(ids):
            entry = 0x300000 + i * 4
            text.string_entries[id] = entry
            p.write_int32(entry, 0x400000 + i * 256)
            p.write_bytes(0x400000 + i * 256, b"Native text\0")

    def value(self, p, text, id):
        pointer = p.read_int32(text.string_entries[id])
        return p.read_bytes(pointer, 256).split(b"\0")[0]

    def test_retail_resolution_and_unlocks_only_change_instructions(self):
        for name, fixture in FIXTURES.items():
            with self.subTest(planet=name):
                p, _text, menu = self.make_menu(name)
                for key, value in fixture["addresses"].items():
                    self.assertEqual(getattr(menu, key), value)
                if menu.unlock_plan:
                    baseline = bytes(p.data)
                    menu.unlock_plan.install()
                    self.assertEqual(p.read_bytes(0x1F4B400, 32), baseline[0x1F4B400:0x1F4B420])
                    for edit in menu.unlock_plan.edits:
                        self.assertEqual(p.read_int32(edit.address), 0x24020001)
                    menu.unlock_plan.restore()
                    self.assertEqual(bytes(p.data), baseline)

    def test_race_overlay_without_planet_menu_or_purchase_hooks(self):
        # Combine known retail excerpts to simulate a separate race module.
        p = Memory()
        presentation = json.loads((Path(__file__).parent / "fixtures/vendor_presentation_us.json").read_text())
        for fixture in (presentation["pokitaru"], FIXTURES["kalidon"]):
            for address, data in fixture["segments"]:
                p.write_bytes(address, bytes.fromhex(data))
        planet = SimpleNamespace(menu=SimpleNamespace(get=lambda: None))
        vendor = SimpleNamespace(planet=planet)
        runtime = NativeRuntime(p, vendor, None, None)
        rewards = {native.SKY_DESCRIPTIONS[i]: VendorReward(i, 2, 1, f"Item {i}", "Player 1", 1)
                   for i in range(0x298, 0x29C)}
        runtime.vendor_scouts = SimpleNamespace(for_location=rewards.get)
        runtime._prepare(0x16, 0xD00000)
        self.assertIsNone(vendor.native_plan)
        self.assertEqual(len(runtime.plans), 1)
        self.assertEqual(len(runtime.plans[0].edits), 3)
        for edit in runtime.plans[0].edits:
            self.assertEqual(p.read_int32(edit.address), 0x24020001)
        text = runtime._reward_menus_pending.text
        text.string_entries = {}
        self.strings(p, text, range(0x298, 0x29C))
        baseline = bytes(p.data)
        planet.is_ready = True
        runtime._poll()
        for i in range(0x298, 0x29C):
            self.assertEqual(self.value(p, text, i), rewards[native.SKY_DESCRIPTIONS[i]].challenge_description)
        runtime.reward_menus.close()
        self.assertEqual(bytes(p.data), baseline)

    def test_mod_title_recipient_and_selection_restore(self):
        p, text, menu = self.make_menu("kalidon")
        row, spec = 0x310000, 0x320000
        p.write_bytes(menu.mod_header, packed(row, 1, 0, 0, 0, 0))
        p.write_int32(row + 0x24, 2)
        p.write_int32(row + 0x28, 1)
        p.write_int32(menu.mod_specs + 4, spec)
        p.write_bytes(spec + 8, packed(100, 101))
        self.strings(p, text, (100, 101))
        name = native.MOD_LOCATIONS[2, "mod_slot_one"]
        reward = VendorReward(1, 2, 1, "Progressive Lacerator", "Player 1", 1)
        scouts = SimpleNamespace(for_location=lambda n: reward if n == name else None)
        baseline = bytes(p.data)
        menu.tick(Menu.MOD_VENDOR, scouts)
        self.assertEqual(self.value(p, text, 100), TextColour.PURPLE + b"Progressive Lacerator\x90\x01")
        self.assertEqual(self.value(p, text, 101), b"useful item for \x90\x0bPlayer 1\x90\x01")
        reward = VendorReward(1, 3, 2, "Bolts", "Player 2", 0)
        menu.tick(Menu.MOD_VENDOR, scouts)
        self.assertEqual(self.value(p, text, 100), b"\x90\x01Bolts\x90\x01")
        self.assertEqual(self.value(p, text, 101), b"item for \x90\x0bPlayer 2\x90\x01")
        menu.tick(Menu.CLOSED, scouts)
        self.assertEqual(bytes(p.data), baseline)
        # Unscouted columns leave the native title and description intact.
        p.write_int32(menu.mod_header + 0x14, 1)
        menu.tick(Menu.MOD_VENDOR, scouts)
        self.assertEqual(self.value(p, text, 100), b"Native text")

    def test_every_clank_and_skyboard_reward_description(self):
        for planet in ("metalis", "dayni", "kalidon", "omega"):
            p, text, menu = self.make_menu(planet)
            clank = planet in ("metalis", "dayni")
            mapping = native.CLANK_TITLES if clank else native.SKY_DESCRIPTIONS
            self.strings(p, text, [id + 5 if clank else id for id in mapping])
            header = menu.clank_state + 0x20 if clank else menu.sky_header
            p.write_bytes(header, packed(0x310000, 1, 0))
            row = 0x320000
            p.write_int32(0x310000, row)
            for id, name in mapping.items():
                with self.subTest(planet=planet, location=name):
                    desc = id + 5 if clank else id
                    p.write_int32(row, id)
                    p.write_int32(row + 0xD0, 0 if clank else id)
                    if clank:
                        p.write_int32(menu.clank_state + 4, desc)
                    reward = VendorReward(1, 2, 1, "Progressive Lacerator", "Player 1", 1)
                    scouts = SimpleNamespace(for_location=lambda n: reward if n == name else None)
                    baseline = bytes(p.data)
                    menu.tick(Menu.CLANK_CHALLENGES if clank else Menu.SKYBOARD_MENU, scouts)
                    self.assertEqual(self.value(p, text, desc),
                                     b"Beat to unlock " + TextColour.PURPLE + b"Progressive Lacerator\x90\x01"
                                     b" for \x90\x0bPlayer 1\x90\x01")
                    menu.close()
                    self.assertEqual(bytes(p.data), baseline)

    def test_scout_request_includes_both_challenge_types(self):
        ids = {C.METALIS_BUZZSAW: 1, C.DAYNI_MOON_WELCOME: 2,
               S.KALIDON_MASTER: 3, S.OUTPOST_OMEGA_VERTIGO: 4}
        scouts = VendorScouts(ids)
        self.assertEqual(scouts.request({1, 2, 3, 4, 99})["locations"], [1, 2, 3, 4])
        self.assertEqual(scouts.request({1, 4})["locations"], [1, 4])

    def test_changed_unlock_signature_refuses_installation(self):
        p, text, menu = self.make_menu("omega")
        address = menu.unlock_plan.edits[0].address
        p.write_int32(address + 8, 0)
        p.writes.clear()
        with self.assertRaises(RuntimeError):
            native.prepare(p, 0xD00000, p.read_bytes(0xD00000, 0x500000), text, 0x1800000, 23)
        self.assertFalse(p.writes)

    def test_long_names_fit_reserved_buffer(self):
        p, text, menu = self.make_menu("omega")
        self.strings(p, text, (0x29D,))
        p.write_bytes(menu.sky_header, packed(0x310000, 1, 0))
        p.write_int32(0x310000, 0x320000)
        p.write_int32(0x320000 + 0xD0, 0x29D)
        p.write_bytes(menu.buffer + 256, b"KEEP")
        reward = VendorReward(1, 2, 1, "X" * 400, "Y" * 400, 1)
        menu.tick(Menu.SKYBOARD_MENU, SimpleNamespace(for_location=lambda n: reward))
        self.assertEqual(p.read_bytes(menu.buffer + 256, 4), b"KEEP")
        self.assertEqual(p.read_bytes(menu.buffer + 255, 1), b"\0")


class TestRewardColours(unittest.TestCase):
    def test_items_traps_and_players_match_the_received_item_toast(self):
        from ..core.notifications import item_text, player_text, receipt_text, sent_text

        trap = VendorReward(1, 2, 1, "Mirror Trap", "Player 1", 4)
        self.assertEqual(trap.title, item_text("Mirror Trap", 4))
        self.assertTrue(trap.title.startswith(b"\x90\x03"))
        self.assertIn(player_text("Player 1"), trap.challenge_description)
        self.assertIn(item_text("Mirror Trap", 4), receipt_text("Mirror Trap", "Player 1", 4))
        self.assertIn(item_text("Mirror Trap", 4), sent_text("Mirror Trap", "Player 1", 4))
        self.assertTrue(player_text("Player 1").startswith(b"\x90\x0b"))

    def test_item_colour_by_classification(self):
        from ..core.notifications import item_text

        for flags, colour in ((0, TextColour.WHITE), (1, TextColour.PURPLE), (2, TextColour.TEAL),
                              (3, TextColour.PURPLE), (4, TextColour.RED), (5, TextColour.RED), (6, TextColour.RED)):
            with self.subTest(flags=flags):
                self.assertTrue(item_text("Item", flags).startswith(colour + b"Item"))
