"""Execute the Inside Clank exit callbacks against bounded retail instruction fixtures."""

import unittest
from types import SimpleNamespace

from ..core.patches import asm as m, inside_clank_exit
from .test_native_patches import CPU, SKIN_EXIT_FIXTURES, Memory


def prepare(name="inside_clank"):
    p = Memory()
    f = SKIN_EXIT_FIXTURES[name]
    p.data = bytearray(0x2000000)
    for address, data in f["segments"]:
        p.write_bytes(address, bytes.fromhex(data))
    p.writes.clear()
    plan = inside_clank_exit.prepare(
        p, code_start=f["base"], code=p.read_bytes(f["base"], 0x240000), arena=f["arena"],
        gate=SimpleNamespace(pine=p, held_module=lambda: (9, f["base"])),
    )
    return p, f, plan


class InsideClankExitTests(unittest.TestCase):
    def test_retail_layout_installs_and_restores(self):
        p, _, plan = prepare()
        original = bytes(p.data)
        plan.install()
        plan._validate(True)
        plan.restore()
        self.assertEqual(p.data, original)

    def test_inside_clank_menu_exit_never_runs_completion_evaluator(self):
        p, _, plan = prepare()
        plan.install()
        p.write_int8(0x1F4C66A, 3)  # Quodrona owned
        p.write_int32(0x1F4B3D4, 0)  # Inside Clank unfinished
        before = p.read_bytes(0x1F4AB00, 0x2000)
        cpu = CPU(p)
        cpu.r[m.A0] = 2  # selected ship destination
        cpu.r[m.A1] = 1
        cpu.run(plan.entry, stop=plan.transition)
        self.assertEqual(cpu.r[m.A0], 2)
        self.assertEqual(cpu.r[m.A1], 1)
        self.assertEqual(p.read_int32(plan.flag), 1)
        cpu.run(plan.completion, stubs=(plan.evaluator,))
        self.assertEqual(cpu.r[m.V0], 0)
        self.assertFalse(cpu.calls)
        self.assertEqual(p.read_bytes(0x1F4AB00, 0x2000), before)
        plan._validate(True)

    def test_scripted_completion_still_uses_native_evaluator(self):
        p, _, plan = prepare()
        plan.install()
        cpu = CPU(p)
        cpu.r[m.V0] = 1
        cpu.r[m.A0] = 9
        cpu.run(plan.completion, stubs=(plan.evaluator,))
        self.assertEqual(cpu.calls, [plan.evaluator])
        self.assertEqual(cpu.r[m.V0], 1)
        self.assertEqual(cpu.r[m.A0], 9)

    def test_inside_clank_requires_held_correct_level(self):
        p, f, _ = prepare()
        with self.assertRaises(RuntimeError):
            inside_clank_exit.prepare(
                p,
                code_start=f["base"],
                code=b"",
                arena=f["arena"],
                gate=SimpleNamespace(pine=p, held_module=lambda: (1, f["base"])),
            )
