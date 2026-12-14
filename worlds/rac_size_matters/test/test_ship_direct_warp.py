import unittest

from ..core.patches import asm as m, ship_menu
from .test_native_patches import CPU, SHIP_FIXTURES, Memory

DEPART = 0xDF1F20
SHIP_DEPARTURE = 0xD57B20
WARP = 0xD49990
DESTINATION = 0xF3B9CC


class ShipDirectWarpTests(unittest.TestCase):
    def prepare(self, fixture):
        memory = Memory()
        memory.data[:] = bytes(len(memory.data))
        for address, data in SHIP_FIXTURES[fixture]["segments"]:
            memory.write_bytes(address, bytes.fromhex(data))
        return memory, ship_menu.prepare(memory, code_start=0xD00000, code=memory.read_bytes(0xD00000, 0x500000))

    def test_choosing_a_planet_warps_instead_of_returning_to_the_ship(self):
        memory, plan = self.prepare("kalidon")
        edit = next(edit for edit in plan.edits if edit.address == DEPART)
        memory.write_int32(DESTINATION, 7)
        baseline = bytes(memory.data)
        plan.install()
        cpu = CPU(memory)
        cpu.run(DEPART, stop=DEPART + 0x20, stubs={WARP: lambda c: None, SHIP_DEPARTURE: lambda c: None})
        self.assertEqual(cpu.calls, [WARP])
        self.assertEqual(cpu.r[m.A0], 7)
        self.assertEqual(cpu.r[m.A1], 1)
        plan.restore()
        self.assertEqual(bytes(memory.data), baseline)
        self.assertEqual(memory.read_bytes(DEPART, 4), edit.original)

    def test_unverified_layouts_keep_the_native_departure(self):
        _, plan = self.prepare("pokitaru")
        self.assertFalse(any(edit.address == DEPART for edit in plan.edits))
