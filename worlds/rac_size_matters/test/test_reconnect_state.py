import asyncio
import unittest
from types import SimpleNamespace
from unittest.mock import AsyncMock, Mock

from ..client.worker import GameWorker
from ..core.armour import ArmourInventory, ArmourPiece, ArmourSnapshot
from ..core.core import Core
from ..core.save_data import RAC5SaveData
from ..core.weapons import WeaponInventory
from ..pypine import Pine


def context():
    ctx = GameWorker.__new__(GameWorker)
    ctx.slot, ctx.team = 1, 0
    ctx.is_connected_to_game = True
    ctx._save_data_received = False
    ctx._items_received_ready = True
    ctx._weapon_state_restored = False
    ctx._local_weapon_state = {}
    ctx._pushed_weapon_state = {}
    ctx._last_weapon_state_push = 0.0
    ctx.stored_data = {ctx._save_data_key(): {"weapon_state": {"Lacerator": 2}}}
    weapons = Mock()
    weapons.level_snapshot.return_value = {}
    weapons.within_level_ceilings.side_effect = lambda levels: levels
    ctx._wiring = SimpleNamespace(
        planet=SimpleNamespace(is_ready=True, weapons_available=True, weapons=weapons),
        at_main_menu=False, vendor_active=False, native=SimpleNamespace(waiting=False))
    ctx.send_msgs = AsyncMock()
    return ctx


class ReconnectStateTests(unittest.TestCase):
    def test_disconnect_discards_dayni_bindings_but_keeps_ap_inventory(self):
        from ..core import address_maps

        pine = Mock()
        core = Core(pine)
        core.planet.set_planet(8)
        core.planet.is_ready = True
        core.planet.weapons.ap_weapons = {"Lacerator": True}
        core.planet.weapons.level_caps = {"Lacerator": 2}
        core.planet.weapons._prev_experience = {"Lacerator": 100}
        core.native.enabled = True
        core.native.checked = {"already checked"}
        core.native.close = Mock(side_effect=RuntimeError("Native code changed at 0xdcd7ac"))
        old_native = core.native
        core.select_game(address_maps.GAME_ID, reset_connection=True)
        old_native.close.assert_not_called()
        pine.assert_not_called()
        self.assertEqual(pine.mock_calls, [])
        self.assertIsNone(core.native.module)
        self.assertTrue(core.native.enabled)
        self.assertEqual(core.native.checked, {"already checked"})
        self.assertFalse(core.planet.is_ready)
        self.assertEqual(core.planet.weapons._weapon_addrs, {})
        self.assertEqual(core.planet.weapons._prev_experience, {})
        self.assertEqual(core.planet.weapons.ap_weapons, {"Lacerator": True})
        self.assertEqual(core.planet.weapons.level_caps, {"Lacerator": 2})

    def test_restore_waits_until_weapons_are_available_after_race(self):
        ctx = context()
        ctx._save_data_received = True
        ctx._wiring.planet.weapons_available = False
        ctx._try_restore_weapon_state(force=True)
        self.assertFalse(ctx._weapon_state_restored)
        ctx._wiring.planet.weapons.level_snapshot.assert_not_called()
        ctx._wiring.planet.weapons.restore_levels.assert_not_called()
        ctx._wiring.planet.weapons_available = True
        ctx._try_restore_weapon_state()
        ctx._wiring.planet.weapons.restore_levels.assert_called_once_with({"Lacerator": 2})

    def test_restore_waits_for_fresh_storage_reply(self):
        ctx = context()
        ctx._try_restore_weapon_state(force=True)
        self.assertFalse(ctx._weapon_state_restored)
        ctx._wiring.planet.weapons.restore_levels.assert_not_called()
        ctx._save_data_received = True
        ctx._try_restore_weapon_state()
        ctx._wiring.planet.weapons.restore_levels.assert_called_once_with({"Lacerator": 2})
        self.assertEqual(ctx._local_weapon_state, {"Lacerator": 2})

    def test_planet_restore_uses_newer_local_levels(self):
        ctx = context()
        ctx._save_data_received = True
        ctx._weapon_state_restored = True
        ctx._local_weapon_state = {"Lacerator": 3}
        ctx._try_restore_weapon_state(force=True)
        ctx._wiring.planet.weapons.restore_levels.assert_called_once_with({"Lacerator": 3})

    def test_invalid_saved_levels_are_dropped(self):
        data = RAC5SaveData.from_dict({"weapon_state": {
            "Lacerator": 3, "RYNO": 99, "unknown": 2, "Scorcher": "bad"}})
        self.assertEqual(data.to_dict()["weapon_state"], {"Lacerator": 3})

    def test_wipe_restore_leaves_experience_and_rebaselines_levels(self):
        wi = WeaponInventory.__new__(WeaponInventory)
        addr = SimpleNamespace(unlocked=True, level=3, experience=12345,
                               mod_slot_one=True, mod_slot_two=False, mod_slot_three=False)
        wi._weapon_addrs = {"Lacerator": addr}
        wi._gadget_addrs = {}
        snapshot = wi.level_snapshot()
        wi.wipe()
        wi.restore_levels(snapshot)
        self.assertEqual((addr.level, addr.experience), (3, 12345))
        self.assertEqual(wi._raw_level, snapshot)

    def test_planet_ap_grants_rebaseline_pickup_detection(self):
        core = Core.__new__(Core)
        wi = WeaponInventory.__new__(WeaponInventory)
        wi._weapon_addrs = {"Lacerator": SimpleNamespace(unlocked=False)}
        wi._gadget_addrs = {"Hypershot": SimpleNamespace(unlocked=False)}
        wi.weapons, wi.gadgets = {}, {}
        wi._raw_weapons, wi._raw_gadgets = {}, {}
        core.planet = SimpleNamespace(weapons=wi)
        core._ap_owned_weapons = {"Lacerator": True}
        core._ap_owned_gadgets = {"Hypershot": True}
        core.send_location = Mock()
        core._sync_weapon_gadget_ownership()
        self.assertTrue(wi._raw_weapons["Lacerator"])
        self.assertTrue(wi._raw_gadgets["Hypershot"])
        core.send_location.assert_not_called()

    def test_armour_detection_waits_for_ap_inventory(self):
        core = Core.__new__(Core)
        core._ap_inventory_ready = False
        core.armour = ArmourInventory(Mock())
        core.armour.read = Mock(return_value=ArmourSnapshot(wildfire=ArmourPiece.CHESTPLATE))
        core.send_location = Mock()
        core._report_new_armour_pickups()
        core.armour.read.assert_not_called()
        core.armour.set_ap_armour({"wildfire": int(ArmourPiece.CHESTPLATE)})
        core._ap_inventory_ready = True
        core._report_new_armour_pickups()
        core.send_location.assert_not_called()


class PersistLevelTests(unittest.IsolatedAsyncioTestCase):
    async def test_level_up_sends_only_levels_immediately(self):
        ctx = context()
        ctx._save_data_received = ctx._weapon_state_restored = True
        ctx._last_weapon_state_push = float("inf")
        ctx._wiring.planet.weapons.level_snapshot.return_value = {"Lacerator": 3}
        ctx._on_weapon_level_up()
        await asyncio.sleep(0)
        packet = ctx.send_msgs.call_args.args[0][0]
        self.assertEqual(packet["operations"], [{"operation": "update", "value": {
            "weapon_state": {"Lacerator": 3}}}])
        self.assertEqual(ctx._local_weapon_state, {"Lacerator": 3})

    async def test_no_publish_before_restore_or_during_vendor(self):
        ctx = context()
        ctx._maybe_persist_weapon_state(force=True)
        ctx._save_data_received = ctx._weapon_state_restored = True
        ctx._wiring.vendor_active = True
        ctx._maybe_persist_weapon_state(force=True)
        await asyncio.sleep(0)
        ctx.send_msgs.assert_not_called()
        ctx._wiring.planet.weapons.level_snapshot.assert_not_called()

    async def test_force_sync_restores_even_if_already_restored(self):
        ctx = context()
        ctx._save_data_received = ctx._weapon_state_restored = True
        ctx._local_weapon_state = {"Lacerator": 3}
        ctx._pine_lock = asyncio.Lock()
        ctx._parse_inventory = Mock(return_value={})
        ctx._sync_vendor_rule_items = Mock()
        ctx._checked_location_names = Mock(return_value=set())
        ctx._wiring.apply_inventory = Mock()
        ctx._wiring.restore_world_states = Mock()
        ctx._wiring.restore_armour_from_locations = Mock()
        await ctx.force_sync()
        ctx._wiring.planet.weapons.wipe.assert_called_once()
        ctx._wiring.planet.weapons.restore_levels.assert_called_once_with({"Lacerator": 3})


class ConnectionLifecycleTests(unittest.TestCase):
    def worker(self, pine):
        ctx = GameWorker.__new__(GameWorker)
        ctx.pine = pine
        ctx._wiring = Mock()
        ctx._log = Mock()
        return ctx

    def test_no_emulator_leaves_client_disconnected(self):
        pine = Mock()
        pine.ConnectionError = Pine.ConnectionError
        pine.DuplicateConnectionError = Pine.DuplicateConnectionError
        pine.connect.side_effect = Pine.ConnectionError()
        ctx = self.worker(pine)
        ctx.connect_to_game()
        self.assertFalse(ctx.emulator_connected)
        self.assertFalse(ctx.is_connecting)
        self.assertEqual(ctx.current_game, "None")

    def test_disconnect_resets_game_state(self):
        pine = Mock()
        pine.is_connected.return_value = True
        pine.get_game_id.return_value = "SCUS-97615"
        ctx = self.worker(pine)
        ctx._wiring.select_game.return_value = False
        ctx.connect_to_game()
        self.assertTrue(ctx.emulator_connected)
        self.assertEqual(ctx.current_game, "SCUS-97615")
        ctx.is_connected_to_game = ctx.game_initialized = True
        ctx.disconnect_from_game()
        pine.disconnect.assert_called_once()
        ctx._wiring.native.close.assert_not_called()
        self.assertFalse(ctx.emulator_connected)
        self.assertFalse(ctx.is_connected_to_game)
        self.assertFalse(ctx.game_initialized)
        self.assertEqual(ctx.current_game, "None")

    def test_only_a_deliberate_disconnect_undoes_patches(self):
        ctx = self.worker(Mock())
        ctx.disconnect_from_game(cleanup=True)
        ctx._wiring.native.close.assert_called_once()

    def test_connect_time_options_wait_for_the_game(self):
        from ..core.challenge_mode import ChallengeModeState
        from ..core.skins import Skin, SkinInventory

        pine = Mock()
        challenge, skin = ChallengeModeState(pine), SkinInventory(pine)
        challenge.choose(2)
        skin.choose(Skin.PIRATE_RATCHET)
        self.assertEqual(pine.mock_calls, [])
        challenge.setup()
        skin.setup()
        self.assertIn(2, [call.args[1] for call in pine.write_int8.call_args_list])

