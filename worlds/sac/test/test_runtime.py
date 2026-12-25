import unittest
from types import SimpleNamespace
from unittest.mock import Mock, call

from worlds.sac.client.worker.batch import TickBatch
from worlds.sac.constants import (
    CHALLENGE_BONUS_LOCATIONS,
    Gadget,
    GameState,
    ResidentLoader,
    SACRatchetChallengeLocations,
    SACTraps,
)
from worlds.sac.constants.deathlink import DEATH_MESSAGES, DeathCause
from worlds.sac.constants.text_box import MULTI_LINE, fit_text
from worlds.sac.core.deathlink import DeathTracker
from worlds.sac.core.iso_helpers import UNINITIALISED_GRACE_POLLS, IsoHelpers
from worlds.sac.core.patches.identity import WrongPatchedGame
from worlds.sac.core.patches.menu_rewards import CHALLENGES, challenge_text
from worlds.sac.core.patches.notifications import receipt_text
from worlds.sac.core.runtime import Runtime
from worlds.sac.core.traps import Traps
from worlds.sac.iso_patcher.layouts import Address, Code, MissionFailureLayout


class Memory:
    def __init__(self, size):
        self.data = bytearray(size)

    def read_int32(self, address):
        return int.from_bytes(self.data[address:address + 4], "little")

    def write_int32(self, address, value):
        self.data[address:address + 4] = value.to_bytes(4, "little")

    def read_bytes(self, address, size):
        return bytes(self.data[address:address + size])

    def batch_read_int32(self, addresses):
        return [self.read_int32(address) for address in addresses]

    def batch_read(self, reads):
        return [int.from_bytes(self.data[address:address + size], "little") for size, address in reads]

    def batch_write(self, writes):
        self.sent.append(list(writes))
        for size, address, data in writes:
            self.data[address:address + size] = data


class DeathLinkTests(unittest.TestCase):
    def setUp(self):
        self.pine = Mock()
        self.player = Mock(state_offset=None)
        self.player.death_state_sample.return_value = None
        self.tracker = DeathTracker(self.pine, self.player)
        self.tracker.on_death = Mock()
        self.tracker.on_respawn = Mock()
        self.tracker.bind(MissionFailureLayout(site=Code(Address(0x100), bytes(8)),
                                               code=Code(Address(0x200), bytes(4)), flag=Address(0x300)))
        self.pine.read_int32.return_value = 0

    def test_failure_wins_over_animation_and_restart(self):
        self.player.death_state_sample.return_value = (1, DeathCause.DROWNED)
        self.pine.read_int32.return_value = 0x108
        self.assertTrue(self.tracker.check_failure())
        self.assertFalse(self.tracker.poll())
        self.pine.read_int32.return_value = 0x104
        self.assertFalse(self.tracker.check_failure())
        self.tracker.on_death.assert_called_once_with(DeathCause.MISSION_FAILURE)

    def test_one_death_per_retry(self):
        for value in (0x108, 0x108, 0, 0x108):
            self.pine.read_int32.return_value = value
            self.tracker.poll()
        self.tracker.on_respawn.assert_called_once()
        self.assertEqual(self.tracker.on_death.call_args_list, [call(DeathCause.MISSION_FAILURE)] * 2)

    def test_clank_checkpoint_rearms_after_local_or_remote_death(self):
        self.player.state_offset = 4
        for remote in (False, True):
            with self.subTest(remote=remote):
                self.tracker.on_death.reset_mock()
                self.tracker.on_respawn.reset_mock()
                if remote:
                    self.tracker.received()
                for token, state in ((0x104, DeathCause.DIED), (0x104, None),
                                     (0, None), (0x104, DeathCause.DIED)):
                    self.pine.read_int32.return_value = token
                    self.player.death_state_sample.return_value = (1, state)
                    self.tracker.check_failure()
                    self.tracker.poll()
                self.tracker.on_respawn.assert_called_once()
                self.assertEqual(self.tracker.on_death.call_args_list, [call(DeathCause.DIED)] * (1 if remote else 2))

    def test_remote_death_never_echoes(self):
        self.tracker.received()
        self.tracker.poll()
        self.pine.read_int32.return_value = 0x108
        self.tracker.poll()
        self.tracker.on_death.assert_not_called()
        self.pine.read_int32.return_value = 0
        self.tracker.poll()
        self.tracker.on_respawn.assert_called_once()

    def test_every_message_formats(self):
        for cause in DeathCause:
            for template in DEATH_MESSAGES[cause]:
                with self.subTest(cause=cause, template=template):
                    template.format(player="Niall", planet="Boltaire", operative="Clank")
                    self.assertTrue(template.endswith((".", "?", "!")))


class FailurePatchTests(unittest.TestCase):
    def test_hooks_and_failure_prompt(self):
        from worlds.sac.iso_patcher.patches.level_plan import LevelPlan
        from worlds.sac.iso_patcher.patches.mission_failure import build_mission_failure
        from worlds.sac.iso_patcher.toolchain import mips as m
        from worlds.sac.iso_patcher.toolchain.asm import jump, packed, words
        from worlds.sac.iso_patcher.toolchain.image import ModuleImage
        from worlds.sac.iso_patcher.toolchain.module_arena import ModuleArena

        base = 0x328B00
        symbols = {
            "PLAYER_PlayerIsDeadRequestLevelRestart__FP6PLAYER": base + 0x100,
            "DamController_UpdateFailScene__FP4Moby": base + 0x140,
            "HighStakesGBController_Update__FP4Mobyf": base + 0x200,
            "CLANK_Reset__FP6PLAYER": base + 0x180,
            "GetStr__Fi": base + 0x800,
        }
        loaded = bytearray(4096)
        loaded[0x100:0x108] = loaded[0x140:0x148] = packed([0x27BDFFF0, 0xFFB00000])
        loaded[0x180:0x188] = packed([0x27BDFF30, 0x2403FFFE])
        loaded[0x788:0x790] = packed([jump(base + 0x800, True), m.addiu(m.A0, m.ZERO, 0x3F7)])
        arena = ModuleArena(base, loaded, 0x900)
        plan = LevelPlan(ModuleImage(base, loaded), symbols, 15, False, arena)
        layout = build_mission_failure(plan)
        flag, player, dam, reset, high_stakes = arena.patches
        reset_site = next(p for p in plan.patches if p.address == base + 0x180)
        self.assertEqual(reset_site.replacement, packed([jump(reset.address), m.NOP]))
        self.assertEqual(reset.replacement, packed([
            m.lui(m.V1, m.hi(layout.flag)), m.sw(m.ZERO, m.lo(layout.flag), m.V1),
            0x27BDFF30, 0x2403FFFE, jump(base + 0x188), m.NOP]))
        self.assertEqual(flag.address, layout.flag)
        self.assertEqual(words(player.replacement)[5:7], m.li32(m.T1, layout.site.address + 4))
        for hook in (dam, high_stakes):
            self.assertEqual(words(hook.replacement)[:2], m.li32(m.T1, layout.site.address + 8))
        self.assertEqual(plan.patches[-1].address, base + 0x788)
        self.assertEqual(len(plan.patches[-1].replacement), 4)


class RuntimeVerifyTests(unittest.TestCase):
    def setUp(self):
        self.memory = Memory(0x2000000)
        level = SimpleNamespace(size=0x1000, identity=b"SACISO1\0id", identity_address=Address(0x200))
        frontend = SimpleNamespace(size=0x1000, identity=b"front", identity_address=Address(0x200),
                                   config_address=Address(0x300))
        build = SimpleNamespace(build_id="test", elf_crc="0", loader_routine=0x100000,
                                frontend=frontend, levels={4: level})
        self.runtime = Runtime(self.memory, build)
        self.runtime.guard = Mock()

    def load(self, module, base, identity):
        for address, value in zip((ResidentLoader.STATE, ResidentLoader.STATUS, ResidentLoader.TARGET,
                                   ResidentLoader.HANDLE), (5, 1, module, base), strict=True):
            self.memory.write_int32(address, value)
        self.memory.data[base + 0x200:base + 0x200 + len(identity)] = identity

    def test_loaded_level(self):
        self.load(4, 0x800000, b"SACISO1\0id")
        self.assertEqual(self.runtime.verify(), (4, 0x800000))

    def test_other_build_refused(self):
        self.load(4, 0x800000, b"SACISO1\0xx")
        with self.assertRaises(WrongPatchedGame):
            self.runtime.verify()
        self.load(9, 0x800000, b"SACISO1\0id")
        with self.assertRaises(WrongPatchedGame):
            self.runtime.verify()


class TickBatchTests(unittest.TestCase):
    def setUp(self):
        self.pine = Memory(64)
        self.pine.sent = []
        self.batch = TickBatch(self.pine)

    def test_reads_see_queued_writes(self):
        self.pine.write_int32(8, 0x11223344)
        self.batch.write_int8(9, 0xAA)
        self.assertEqual(self.batch.batch_read_int32([8]), [0x1122AA44])
        self.assertEqual(self.batch.read_bytes(8, 4), bytes((0x44, 0xAA, 0x22, 0x11)))
        self.assertEqual(self.pine.sent, [])

    def test_later_write_wins_and_rewrite_moves_last(self):
        self.batch.write_int32(0, 1)
        self.batch.write_int32(4, 2)
        self.batch.write_int8(0, 7)
        self.batch.write_int32(0, 3)
        self.batch.flush()
        self.assertEqual([(size, address) for size, address, _ in self.pine.sent[0]], [(4, 4), (1, 0), (4, 0)])
        self.assertEqual(self.pine.read_int32(0), 3)


class InventorySyncTests(unittest.TestCase):
    TABLE, GADGETS, PICKUPS, VENDOR, SLOT = 0x1000, 0x2000, 0x4000, 0x4100, 3

    def setUp(self):
        self.memory = Memory(0x210000)
        self.memory.sent = []
        for address, value in ((GameState.CURRENT_MODULE, 7), (GameState.REQUESTED_MODULE, GameState.NO_PENDING_LOAD),
                               (GameState.STATE, GameState.GAMEPLAY)):
            self.memory.write_int32(address, value)
        hooks = SimpleNamespace(entitlement_table=self.TABLE, gadget_base=self.GADGETS,
                                tables={"pickup": self.PICKUPS, "vendor": self.VENDOR},
                                locations={"pickup": {0: "Pickup"}, "vendor": {0: "Bought", 1: "For sale"}})
        self.iso = IsoHelpers(self.memory, 7, SimpleNamespace(hooks=hooks))
        self.owned = self.GADGETS + self.SLOT * Gadget.STRIDE + Gadget.OWNED

    def test_restores_owned_gadget_the_game_reset(self):
        self.memory.data[self.TABLE + self.SLOT] = 2
        self.memory.data[self.TABLE + Gadget.COUNT] = 1
        self.assertTrue(self.iso.sync_items({self.SLOT: True}))
        self.assertEqual(self.memory.read_int32(self.owned), 1)

    def test_applies_the_table_when_init_never_did(self):
        for _ in range(UNINITIALISED_GRACE_POLLS - 1):
            self.assertFalse(self.iso.sync_items({self.SLOT: True}))
        self.assertEqual(self.memory.read_int32(self.owned), 0)
        self.assertTrue(self.iso.sync_items({self.SLOT: True}))
        self.assertEqual((self.memory.data[self.TABLE + self.SLOT], self.memory.data[self.TABLE + Gadget.COUNT],
                          self.memory.read_int32(self.owned)), (2, 1, 1))

    def test_bought_offers_stay_bought_in_every_level(self):
        self.iso.prepare_level({}, None, {"Bought", "Pickup"})
        self.assertEqual((self.memory.data[self.PICKUPS], *self.memory.data[self.VENDOR:self.VENDOR + 2]), (1, 2, 1))
        self.iso.sync_purchases({"Bought", "For sale"})
        self.assertEqual(self.memory.data[self.VENDOR + 1], 2)


class OneHpTrapTests(unittest.TestCase):
    def setUp(self):
        self.now = 0.0
        self.traps = Traps(Mock(), clock=lambda: self.now)

    def test_lasts_its_duration_while_playing(self):
        self.traps.durations[SACTraps.ONE_HP] = 10
        self.traps.hold(SACTraps.ONE_HP)
        for playing, seconds, held in ((False, 20, True), (True, 9.5, True), (True, 1, False)):
            for _ in range(int(seconds / 0.25)):
                self.now += 0.25
                self.traps.tick(playing=playing)
            self.assertEqual(self.traps.holding(SACTraps.ONE_HP), held)

    def test_reset_clears_it(self):
        self.traps.root_pointer = 0x100
        self.traps.pine.read_int32.return_value = 0x101000
        self.traps.hold(SACTraps.ONE_HP)
        self.assertTrue(self.traps.reset())
        self.assertFalse(self.traps.holding(SACTraps.ONE_HP))


class NotificationTests(unittest.TestCase):
    def test_long_text_is_truncated_as_a_whole(self):
        text = receipt_text("Gadget " * 20, "Someone " * 10, 0)
        _, shown = fit_text(MULTI_LINE, text, multiline=True)
        self.assertTrue(shown.endswith(b"..."))
        self.assertEqual(shown.count(b"..."), 1)


class MenuRewardTests(unittest.TestCase):
    def test_mega_challenges_show_their_t_bolt(self):
        reward = SimpleNamespace(flags=0, item_name="Walloper", recipient_name="Player")
        self.assertLessEqual(set(CHALLENGE_BONUS_LOCATIONS), set(CHALLENGES.values()))
        challenge = SACRatchetChallengeLocations.THE_MESS_HALL_MEGA_CHALLENGE_CAFETERIA
        bolt = CHALLENGE_BONUS_LOCATIONS[challenge]
        self.assertIn(b"T-Bolt: ", challenge_text(challenge, reward, set(), bolt, reward))
        text = challenge_text(challenge, None, {bolt}, bolt, reward)
        self.assertIn(b"T-Bolt Collected!", text)
        self.assertNotIn(b"Reward: ", text)
