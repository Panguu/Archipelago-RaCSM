from importlib.resources import files

from worlds.sac.iso_patcher.toolchain import mips as m
from worlds.sac.iso_patcher.toolchain.asm import Patch, jump, packed, words
from worlds.sac.iso_patcher.toolchain.symbols import require

from .level_plan import LevelPlan


def build_vendor_icon(plan: LevelPlan) -> None:
    memory, symbols, arena = plan.image, plan.symbols, plan.arena
    lookup, invalidate, pause = require(symbols, "GetIconTextureID__14DrawObjManagerUi",
                                       "aglPs2VramInvalidate__Fv", "g_PauseModeData")
    original = memory.read(lookup, 24)
    native = words(original)
    if (native[0] & 0xFFFF0000 != 0x3C030000 or native[1] != 0x000420C0
            or native[2] & 0xFFFF0000 != 0x24630000
            or native[3:] != [0x00641821, 0x03E00008, 0x8C620004]):
        raise ValueError("Native icon lookup changed")
    invalidation = words(memory.read(invalidate, 12))
    if (invalidation[0] & 0xFFFF0000 != 0x3C020000 or invalidation[1] != m.jr(m.RA)
            or invalidation[2] & 0xFFFF0000 != 0xAC400000):
        raise ValueError("Native VRAM invalidation changed")
    cache = m.signed_address(invalidation[0], invalidation[2])
    root = files("worlds.sac").joinpath("icon")
    pixels = (
        root.joinpath("archipelago-icon.indices").read_bytes() + root.joinpath("archipelago-icon.clut").read_bytes()
    )
    if len(pixels) != 2048:
        raise ValueError("Unexpected AP icon asset size")
    source = arena.allocate(pixels)
    backup = arena.allocate(bytes(2048))
    state = arena.allocate(bytes(8))
    asm = m.Assembler()

    def copy_words(name):
        # t1 = source, t2 = destination; preserve state, desired mode and v0.
        asm.emit(m.addiu(m.T3, m.ZERO, 512))
        asm.label(name)
        asm.emit(
            m.lw(m.T5, 0, m.T1),
            m.sw(m.T5, 0, m.T2),
            m.addiu(m.T1, m.T1, 4),
            m.addiu(m.T2, m.T2, 4),
            m.addiu(m.T3, m.T3, -1),
        )
        asm.branch(m.bne(m.T3, m.ZERO, 0), name)

    asm.emit(m.addiu(m.T0, m.ZERO, 73))
    asm.branch(m.bne(m.A0, m.T0, 0), "vanilla")
    asm.emit(*native[:4], native[5])
    asm.branch(m.beq(m.V0, m.ZERO, 0), "return")
    asm.emit(
        *m.li32(m.T0, state),
        *m.li32(m.T1, pause + 12),
        m.lw(m.T1, 0, m.T1),
        m.xori(m.T2, m.T1, 8),
        m.sltiu(m.T2, m.T2, 1),
        m.xori(m.T4, m.T1, 16),
        m.sltiu(m.T4, m.T4, 1),
        m.or_(m.T4, m.T4, m.T2),
        m.lw(m.T1, 0, m.T0),
    )
    asm.branch(m.beq(m.V0, m.T1, 0), "known")
    asm.branch(m.beq(m.T4, m.ZERO, 0), "return")
    asm.emit(m.lw(m.T2, 0x34, m.V0), *m.li32(m.T3, 0x00200020))
    asm.branch(m.bne(m.T2, m.T3, 0), "return")
    asm.emit(m.lw(m.T1, 0x58, m.V0), m.lw(m.T2, 0x98, m.V0), m.addiu(m.T3, m.T1, 1024))
    asm.branch(m.bne(m.T2, m.T3, 0), "return")
    asm.emit(*m.li32(m.T3, 0x100000), m.sltu(m.T2, m.T1, m.T3))
    asm.branch(m.bne(m.T2, m.ZERO, 0), "return")
    asm.emit(*m.li32(m.T3, 0x1FFF801), m.sltu(m.T2, m.T1, m.T3))
    asm.branch(m.beq(m.T2, m.ZERO, 0), "return")
    asm.emit(*m.li32(m.T2, backup))
    copy_words("backup_loop")
    asm.emit(m.sw(m.V0, 0, m.T0), m.sw(m.ZERO, 4, m.T0))
    asm.label("known")
    asm.emit(m.lw(m.T1, 4, m.T0))
    asm.branch(m.beq(m.T1, m.T4, 0), "return")
    asm.emit(*m.li32(m.T1, backup))
    asm.branch(m.beq(m.T4, m.ZERO, 0), "copy")
    asm.emit(*m.li32(m.T1, source))
    asm.label("copy")
    asm.emit(m.lw(m.T2, 0x58, m.V0))
    copy_words("copy_loop")
    asm.emit(m.sw(m.T4, 4, m.T0), *m.li32(m.T0, cache), m.sw(m.ZERO, 0, m.T0))
    asm.label("return")
    asm.emit(m.jr(m.RA), m.NOP)
    asm.label("vanilla")
    asm.emit(*native[:2], jump(lookup + 8), m.NOP)
    entry = arena.allocate(asm.code())
    plan.patches.append(Patch(lookup, original[:8], packed([jump(entry), m.NOP])))
