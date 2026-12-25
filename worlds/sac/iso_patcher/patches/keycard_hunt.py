"""The Treehouse door checks AP keycards instead of the pickup save flags."""
from worlds.sac.iso_patcher.layouts import Address, Code, KeycardHuntLayout
from worlds.sac.iso_patcher.toolchain import mips as m
from worlds.sac.iso_patcher.toolchain.asm import Patch, jump, packed, words
from worlds.sac.iso_patcher.toolchain.symbols import require

from .level_plan import LevelPlan
from .native_layouts import global_flags_pointer

TREEHOUSE_MODULE = 31
DOOR_FLAG = 0xAA


def routine(table, getter, original):
    # Only the door's flag reads the keycard table. Every other flag runs
    # the original getter. Only uses registers the getter already clobbers.
    return packed([
        m.addiu(m.V0, m.ZERO, DOOR_FLAG), m.bne(m.A0, m.V0, 6),
        m.andi(m.A1, m.A1, 0xFF), *m.li32(m.V0, table),
        m.lbu(m.V0, 0, m.V0), m.jr(m.RA), m.and_(m.V0, m.V0, m.A1),
        words(original)[0], jump(getter + 8), words(original)[1],
    ])


def build_keycard_hunt(plan: LevelPlan) -> KeycardHuntLayout | None:
    if plan.module != TREEHOUSE_MODULE:
        return None
    pointer = global_flags_pointer(plan.image, plan.symbols)
    getter = require(plan.symbols, "GLOBAL_GetFlag__FUiUc")
    original = plan.image.read(getter, 8)
    table = plan.arena.allocate(bytes(8))
    enable = table + 4
    # With Keycard Hunt off, skip to the original getter at the end of the routine.
    code = packed([*m.li32(m.V0, enable), m.lw(m.V0, 0, m.V0), m.beq(m.V0, m.ZERO, 9), m.NOP,
                   *words(routine(table, getter, original))])
    entry = plan.arena.allocate(code)
    plan.patches.append(Patch(getter, original, packed([jump(entry), m.NOP])))
    return KeycardHuntLayout(table=Address(table), pointer_address=Address(pointer), enable_address=Address(enable),
                             code=Code.span(entry, len(code)))
