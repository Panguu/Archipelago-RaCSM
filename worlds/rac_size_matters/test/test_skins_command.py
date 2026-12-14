import random
import unittest
from unittest.mock import patch

from ..constants import Rac5Traps
from ..core import address_maps
from ..core.skins import MODEL_ID_SAVE_ADDRESS, MODEL_IDS, Skin, SkinInventory
from ..core.traps import activate_trap
from .test_native_patches import Memory


class SkinInventoryTests(unittest.TestCase):
    def setUp(self):
        self.memory = Memory()
        self.skin = SkinInventory(self.memory)

    def test_set_writes_menu_and_model_bytes(self):
        self.skin.set(Skin.TRASH_RATCHET)
        self.assertEqual(self.skin.unlocked, 0x7F)
        self.assertEqual(self.skin.equipped, Skin.TRASH_RATCHET.equip_id)
        self.assertEqual(self.memory.read_int8(MODEL_ID_SAVE_ADDRESS), 6)

    def test_choice_waits_for_the_game_then_survives_a_save_load(self):
        self.skin.choose_by_option(Skin.PIRATE_RATCHET.equip_id)
        self.assertFalse(self.memory.writes)
        self.skin.setup()
        self.skin.equipped = Skin.DEFAULT.equip_id  # A memory-card load replaces the byte.
        self.skin.planet_ready()
        self.assertEqual(self.skin.get(), Skin.PIRATE_RATCHET)

    def test_menu_choice_is_kept_after_the_first_planet_load(self):
        self.skin.set(Skin.PIRATE_RATCHET)
        self.skin.planet_ready()
        self.skin.equipped = Skin.HIRO_RATCHET.equip_id
        self.skin.planet_ready()
        self.assertEqual(self.skin.get(), Skin.HIRO_RATCHET)

    def test_patch_supplied_skin_ids_are_left_alone(self):
        self.skin.equipped = 15
        self.skin.planet_ready()
        self.assertEqual(self.skin.equipped, 15)
        self.assertEqual(self.skin.get(), Skin.DEFAULT)

    def install_pnach(self):
        buffer = 0x1104400
        self.memory.write_int32(address_maps.HERO_BUFFER_POINTER, buffer)
        self.memory.write_int32(address_maps.HERO_DESCRIPTORS_POINTER, buffer + 0x74800)

    def rolls(self, count=200):
        rng = random.Random(5)
        results = []
        for _ in range(count):
            before = self.skin.equipped
            choice = self.skin.randomize(rng)
            self.assertNotEqual(choice, before)
            self.assertEqual(self.skin.equipped, choice)
            self.assertEqual(self.memory.read_int8(MODEL_ID_SAVE_ADDRESS), MODEL_IDS[choice])
            results.append(choice)
        return set(results)

    def test_random_skin_without_pnach_uses_single_player_skins(self):
        self.assertFalse(self.skin.multiplayer_skins_installed())
        self.assertEqual(self.rolls(), set(range(len(Skin))))

    def test_random_skin_with_pnach_includes_multiplayer_skins(self):
        self.install_pnach()
        self.assertTrue(self.skin.multiplayer_skins_installed())
        self.assertEqual(self.rolls(), set(range(len(MODEL_IDS))))

    def test_random_skin_survives_the_next_planet_load(self):
        choice = self.skin.randomize(random.Random(1))
        self.skin.equipped = Skin.DEFAULT.equip_id  # A memory-card load replaces the byte.
        self.skin.planet_ready()
        self.assertEqual(self.skin.equipped, choice)

    def test_skin_change_trap_waits_for_gameplay(self):
        with patch("worlds.rac_size_matters.core.traps.traps_ready", return_value=False):
            activate_trap(self.memory, Rac5Traps.TRAP_SKIN_CHANGE, skins=self.skin)
        self.assertFalse(self.memory.writes)
        with patch("worlds.rac_size_matters.core.traps.traps_ready", return_value=True):
            activate_trap(self.memory, Rac5Traps.TRAP_SKIN_CHANGE, skins=self.skin)
        self.assertNotEqual(self.skin.equipped, Skin.DEFAULT.equip_id)
