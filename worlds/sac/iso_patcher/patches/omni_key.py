"""Omni-Key locks. Skip mode opens a lock on interaction when Clank owns the key.
Location mode records a check when a puzzle is solved. Both reuse the lock's own
success path, so doors open as normal.
"""
from worlds.sac.constants import WeaponSlot
from worlds.sac.constants.options import OmnikeyOptions
from worlds.sac.iso_patcher.toolchain import mips as m
from worlds.sac.iso_patcher.toolchain.asm import Patch, check, jump, packed
from worlds.sac.iso_patcher.toolchain.symbols import require
from worlds.sac.locations import OMNI_KEY_BY_MODULE

from .level_plan import LevelPlan

# SCUS-97623 gameplay BOGs, OmniKeyLock instances in object order. The
# signature at Moby + 0x5C is the identifier used by MOBY_FindMoby.
LOCK_SIGNATURES = {
    4: (0x56596C44, 0x1B91CD4F, 0x9D05BFE1),
    11: (0xD9356FC6,),
    13: (0xDB1A7056,),
    16: (0x5B3A2233, 0xDB1A7056),
    19: (0xD9356FC6, 0x6F22FFA9),
    22: (0xBD0E5A85, 0x3B9A282B, 0xF0C6FB8E, 0xEDC3CB36, 0x269F1893),
    29: (0xC5DF014F, 0x5CD650F5, 0x2BD16063, 0xC7D72C68),
}


def record_lock(mode, signatures, color):
    """Latch the matching lock only. Replaying a puzzle writes the same byte."""
    asm = m.Assembler(*m.li32(m.T0, mode), m.lbu(m.T1, 0, m.T0),
                      m.addiu(m.T2, m.ZERO, OmnikeyOptions.LOCATION))
    asm.branch(m.bne(m.T1, m.T2, 0), "resume")
    asm.emit(m.lw(m.T1, 0x5C, m.A0))
    for slot, signature in enumerate(signatures, 1):
        asm.emit(*m.li32(m.T3, signature))
        asm.branch(m.beq(m.T1, m.T3, 0), "solved", delay=m.addiu(m.T4, m.T0, slot))
    asm.branch(m.beq(m.ZERO, m.ZERO, 0), "resume")
    asm.label("solved")
    asm.emit(m.addiu(m.T2, m.ZERO, 1), m.sb(m.T2, 0, m.T4))
    asm.label("resume")
    asm.emit(jump(color), m.NOP)
    return asm.code()


def start_lock(mode, entitlement, start):
    # Skip mode: give the lock the win result (2) directly instead of starting
    # the minigame, which would pause the music and change the controls.
    return packed([
        *m.li32(m.T0, mode), m.lbu(m.T1, 0, m.T0),
        m.addiu(m.T2, m.ZERO, OmnikeyOptions.SKIP),
        m.bne(m.T1, m.T2, 8), 0,
        *m.li32(m.T0, entitlement), m.lbu(m.T1, WeaponSlot.OMNIKEY, m.T0),
        m.bne(m.T1, m.T2, 3), 0,
        m.jr(m.RA), m.sb(m.T2, 0x45, m.A0),
        jump(start), 0,
    ])


def build_omni_key(plan: LevelPlan) -> None:
    if plan.module not in OMNI_KEY_BY_MODULE:
        return
    memory, symbols, arena = plan.image, plan.symbols, plan.arena
    change, update, start, color, getter = require(
        symbols, "OmniKeyLock_ChangeState__FP4MobyUi", "OmniKeyLock_Update__FP4Mobyf",
        "OmniKeyController_StartMinigame__FP4Moby", "OmniKeyLock_UpdateLockColor__FP4Moby",
        "GADGET_PlayerHasGadget__FUi")
    check(memory.read(update + 0x5C, 8) == packed([
        jump(getter, True), m.addiu(m.A0, m.ZERO, WeaponSlot.OMNIKEY)
    ]), "Omni-Key ownership gate changed")
    signatures = LOCK_SIGNATURES[plan.module]
    check(len(signatures) == len(set(signatures)) == len(OMNI_KEY_BY_MODULE[plan.module]),
          "Omni-Key puzzle locations and lock signatures disagree")
    find = require(symbols, "MOBY_FindMoby__FUi")
    check(memory.word(find + 0x20) == m.lw(m.V0, 0x5C, m.V1)
          and memory.word(update + 0x28C) == m.dmove(m.A0, m.S1), "Omni-Key lock identity changed")
    mode = plan.omni_address = arena.allocate(bytes(1 + len(signatures)))
    entry = arena.allocate(start_lock(mode, plan.entitlement_table, start))
    # Hook only the success path, so cancelled or failed attempts never count.
    solved = arena.allocate(record_lock(mode, signatures, color))
    for site, target, delay, wrapper in (
        (change + 0x164, start, m.lw(m.A0, 0, m.A1), entry),
        (update + 0x290, color, m.sb(m.V0, 0xC, m.S2), solved),
    ):
        original = packed([jump(target, True), delay])
        check(memory.read(site, 8) == original, "Omni-Key interaction changed")
        plan.patches.append(Patch(site, original[:4], packed([jump(wrapper, True)])))
