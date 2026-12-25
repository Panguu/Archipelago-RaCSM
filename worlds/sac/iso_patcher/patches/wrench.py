"""Clone Ratchet's input handlers with the wrench button masks cleared, and pick the clone or the original from
one flag word the client sets.

Whole functions are cloned so masks in delay slots come along. Branches must stay inside the function; jumps
within it are moved to the clone.
"""

from worlds.sac.constants import NativeFunctions
from worlds.sac.iso_patcher.layouts import Address, WrenchLayout
from worlds.sac.iso_patcher.toolchain import mips as m
from worlds.sac.iso_patcher.toolchain.asm import Patch, jump, packed, words
from worlds.sac.iso_patcher.toolchain.symbols import require

from .level_plan import LevelPlan
from .patch_helpers import resume

RATCHET_MODULES = frozenset({3, 9, 14, 21, 25})
# Input handler, its size, its first instruction, the wrench button mask, and
# how many times that mask appears.
INPUT_HANDLERS = (
    (NativeFunctions.RATCHET_UPDATE_CONTROLS_NORMAL_ACTION_BUTTONS, 0x538, 0x27BDFFC0, 0x30A20020, 2),
    (NativeFunctions.RATCHET_UPDATE_CONTROLS_CROUCH_ACTION_BUTTONS, 0x228, 0x27BDFFE0, 0x30420020, 1),
    (NativeFunctions.RATCHET_CHECK_JUMP_ATTACK, 0x158, 0x27BDFFE0, 0x30420020, 1),
)


def build_wrench(plan: LevelPlan) -> WrenchLayout | None:
    if plan.module not in RATCHET_MODULES:
        return None
    arena = plan.arena
    power = require(plan.symbols, "g_wrench_wrenchPower")
    ownership = arena.allocate(bytes(4))
    for name, size, prologue, mask, expected in INPUT_HANDLERS:
        target = require(plan.symbols, name)
        original = plan.image.read(target, size)
        code = words(original)
        if code[0] != prologue:
            raise RuntimeError(f"Unrecognized Ratchet wrench gate: {name}")
        if code.count(mask) != expected:
            raise RuntimeError(f"Ratchet wrench input layout changed: {name}")
        clone = (arena.base + arena.cursor + 15) & ~15
        if any(word >> 26 == 0 and word & 63 == 8 and (word >> 21) & 31 != 31 for word in code):
            raise RuntimeError(f"Wrench clone contains an indirect jump: {name}")

        def locate(address, target=target, size=size, name=name, clone=clone):
            if not target <= address < target + size:
                raise RuntimeError(f"Wrench clone branch escapes {name}")
            return clone + address - target

        code = [word & 0xFFFF0000 if native == mask else word
                for word, native in zip(words(m.relocate(original, target, clone, locate)), code, strict=True)]
        if arena.allocate(packed(code)) != clone:
            raise RuntimeError("Wrench clone allocation changed")
        tail = arena.allocate(resume(original[:8], target))
        dispatcher = arena.allocate(packed([
            m.lui(m.V0, m.hi(ownership)), m.lw(m.V0, m.lo(ownership), m.V0),
            0x10400003, 0, jump(tail), 0, jump(clone), 0,
        ]))
        plan.patches.append(Patch(target, original[:8], packed([jump(dispatcher), 0])))
    return WrenchLayout(ownership_address=Address(ownership), power_address=Address(power))
