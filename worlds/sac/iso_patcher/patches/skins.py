"""Every skin shows up in the menu without the story flags, NG+, codes or Size Matters save some need.

The client writes the seed's skin choices to the config bytes; owning the skins is handled at runtime.
"""
import struct

from worlds.sac.constants import (
    ALL_SKINS_MASK,
    DEFAULT_RATCHET_SKIN,
    SKIN_CHARACTER_STRIDE,
    SKIN_OWNED_OFFSET,
    SKIN_SAVE_OFFSET,
    UNSUPPORTED_RATCHET_SKIN,
)
from worlds.sac.iso_patcher.layouts import Address, SkinsLayout
from worlds.sac.iso_patcher.toolchain import mips as m
from worlds.sac.iso_patcher.toolchain.asm import Patch, jump, packed
from worlds.sac.iso_patcher.toolchain.symbols import require

from .level_plan import LevelPlan
from .native_layouts import global_flags_pointer

RATCHET_ACTOR = b"KlunkRatchet/KlunkRatchet\0"
# One choice per player type: Ratchet, Clank, Qwark, then giant Qwark.
PLAYER_TYPES = 4


def build_skins(plan: LevelPlan) -> SkinsLayout:
    image, symbols, arena = plan.image, plan.symbols, plan.arena
    config = arena.allocate(bytes(4))
    flags_pointer = global_flags_pointer(image, symbols)
    selected = require(symbols, "SelectedSPHeroSkinID__F8PLR_TYPE")
    words = struct.unpack("<11I", image.read(selected, 44))
    pointer = m.signed_address(words[3], words[4])
    if (words[:3] != (0x0080302D, 0x24050034, 0x00C52818)
            or words[3] & 0xFFFF0000 != 0x3C040000
            or words[4] & 0xFFFF0000 != 0x8C830000
            or words[5:] != (0x3C020001, 0x34428000, 0x00651821, 0x00621821, 0x80621900, 0x14400018)
            or pointer != flags_pointer):
        raise RuntimeError("Native skin save layout changed")
    address = require(symbols, "IsSkinUnlocked__F12SPHeroSkinId")
    original = image.read(address, 16)
    if original != packed([0x27BDFFF0, 0x2483FFFE, 0xFFB00000, 0x2C620012]):
        raise RuntimeError("Native skin unlock predicate changed")
    # Menu slot 7 (Robo-Ratchet) has no model on the retail disc. It unlocks only
    # when the seed picks Robo-Ratchet, which uses the actor the patcher adds.
    load = require(symbols, "HEROSKIN_LoadSelectedSpecilaSkin__Fv")
    loader = struct.unpack("<11I", image.read(load + 0x0C, 44))
    if (loader[0] & 0xFFFF0000 != 0x3C020000
            or loader[2] != 0x24070034
            or loader[3] & 0xFFFF0000 != 0x8C430000
            or loader[4:] != (0x3C040001, 0x8CC50574, 0x34848000, 0x8CA20044, 0x00471018, 0x00621821, 0x00641821)
            or m.signed_address(loader[0], loader[3]) != pointer):
        raise RuntimeError("Native skin loader save layout changed")
    displaced = image.read(load + 0x38, 8)
    if displaced != packed([0x80631900, 0x10600003]):
        raise RuntimeError("Native skin loader changed")
    asm = m.Assembler(*m.li32(m.T0, pointer), m.lw(m.T0, 0, m.T0),
            *m.li32(m.T1, SKIN_SAVE_OFFSET), m.addu(m.T1, m.T0, m.T1),
            m.addiu(m.T3, m.ZERO, UNSUPPORTED_RATCHET_SKIN),
            *m.li32(m.T2, config), m.lbu(m.T2, 0, m.T2),
            m.beq(m.T2, m.T3, 5), m.NOP,
            m.lbu(m.T2, 0, m.T1),
            m.bne(m.T2, m.T3, 2), m.addiu(m.T2, m.ZERO, DEFAULT_RATCHET_SKIN),
            m.sb(m.T2, 0, m.T1),
            *m.li32(m.T1, SKIN_OWNED_OFFSET), m.addu(m.T1, m.T0, m.T1),
            m.lw(m.T2, 0, m.T1), *m.li32(m.T3, ALL_SKINS_MASK),
            # Owning every skin marks the save as set up. From then on the menu's
            # selection (including the default, 0) is kept across loads and restarts.
            m.and_(m.T2, m.T2, m.T3))
    asm.branch(m.beq(m.T2, m.T3, 0), "initialized")
    asm.emit(m.lw(m.T2, 0, m.T1), m.or_(m.T2, m.T2, m.T3), m.sw(m.T2, 0, m.T1),
             *m.li32(m.T1, SKIN_SAVE_OFFSET), m.addu(m.T0, m.T0, m.T1),
             *m.li32(m.T3, config))
    for player_type in range(PLAYER_TYPES):
        asm.emit(m.lbu(m.T1, player_type, m.T3), m.beq(m.T1, m.ZERO, 2), m.NOP,
                 m.sb(m.T1, player_type * SKIN_CHARACTER_STRIDE, m.T0))
    asm.label("initialized")
    asm.emit(0x80631900, m.beq(m.V1, m.ZERO, 3), m.NOP, jump(load + 0x40), m.NOP, jump(load + 0x4C), m.NOP)
    entry = arena.allocate(asm.code())
    unlock = arena.allocate(packed([
        m.xori(m.V0, m.A0, UNSUPPORTED_RATCHET_SKIN), m.sltu(m.V0, m.ZERO, m.V0),
        *m.li32(m.T0, config), m.lbu(m.T0, 0, m.T0),
        m.xori(m.T0, m.T0, UNSUPPORTED_RATCHET_SKIN), m.sltiu(m.T0, m.T0, 1),
        m.jr(m.RA), m.or_(m.V0, m.V0, m.T0)]))
    plan.patches.extend([Patch(address, original[:8], packed([jump(unlock), m.NOP])),
                         Patch(load + 0x38, displaced, packed([jump(entry), m.NOP]))])
    if plan.image.loaded.count(RATCHET_ACTOR) != 1:
        raise RuntimeError("Unexpected Ratchet actor path")
    actor = plan.image.base + plan.image.loaded.index(RATCHET_ACTOR)
    return SkinsLayout(config_address=Address(config), actor_path=Address(actor), pointer_address=Address(pointer))
