"""Weapon levels, XP and bolt multipliers, and challenge mode, all set by the client at runtime:

- config words the bolt and XP gain routines multiply by;
- a per-weapon level cap the weapon XP routine checks before awarding XP;
- the challenge level challenge-only pickups check while the level loads.
"""
import struct

from worlds.sac.constants import Gadget, NativeFunctions, NativeGlobals
from worlds.sac.iso_patcher.layouts import Address, MissionFailureLayout, ProgressionLayout, StealthLayout
from worlds.sac.iso_patcher.toolchain.asm import Patch, jump, packed
from worlds.sac.iso_patcher.toolchain.mips import (
    A0,
    RA,
    T0,
    T1,
    T2,
    V0,
    V1,
    ZERO,
    addiu,
    addu,
    beq,
    hi,
    jr,
    lbu,
    li32,
    lo,
    lui,
    lw,
    signed_address,
    sltiu,
    sltu,
)
from worlds.sac.iso_patcher.toolchain.symbols import require

from .level_plan import LevelPlan
from .mission_failure import build_mission_failure
from .patch_helpers import resume
from .stealth import build_stealth
from .titan_vendor import build_titan_price

TREEHOUSE_MODULE = 31
# The challenge level a fresh ISO starts at, before the client writes the seed's.
INITIAL_CHALLENGE_LEVEL = 2
XP_ENTRY = (0x27BDFFB0, 0xFFB30028)


def manual_xp_guard(base, caps, tail, allocate):
    """Split in two so each half fits in a small free block."""
    # MOVZ picks between the game's XP code and returning straight away.
    # Either way the delay slot returns 0.
    continuation = allocate(packed([
        lui(T1, hi(base + Gadget.LEVEL)),
        addu(T0, T0, T1),
        lw(T1, lo(base + Gadget.LEVEL), T0),
        addiu(T1, T1, 1),
        sltu(T0, T1, T2),
        *li32(T1, tail),
        (RA << 21) | (T0 << 16) | (T1 << 11) | 0x0A,
        jr(T1),
        addu(V0, ZERO, ZERO),
    ]))
    return packed([
        sltiu(T0, A0, Gadget.COUNT),
        beq(T0, ZERO, 9),
        *li32(T0, caps),
        addu(T0, T0, A0),
        lbu(T2, 0, T0),
        addiu(T1, ZERO, Gadget.STRIDE),
        (A0 << 21) | (T1 << 16) | 0x19,  # multu a0,t1
        (T0 << 11) | 0x12,  # mflo t0
        jump(continuation),
        0,
        jr(RA),
        addu(V0, ZERO, ZERO),
    ])


def gain_wrapper(target, original, config):
    # Multiply a positive a0 by the word at `config`, then run the two
    # displaced instructions and carry on. v1 and HI/LO are free here.
    first, second = struct.unpack("<2I", original)
    return packed([
        0x18000005 | A0 << 21, 0,
        lui(V1, hi(config)), lw(V1, lo(config), V1),
        A0 << 21 | 3 << 16 | 0x18, A0 << 11 | 0x12,
        first, jump(target + 8), second,
    ])


def weapon_gain_wrapper(target, config):
    # s2 holds the award after level scaling and the per-hit cap, so the
    # bonus is applied after the cap. Then replay the bnez s5 and its slot.
    return packed([
        lui(V1, hi(config)), lw(V1, lo(config), V1),
        0x02430019, 0x00009012, 0x16A00003, 0x8E840064,
        jump(target + 0x10C), 0, jump(target + 0x11C), 0,
    ])


def _replay_xp(plan: LevelPlan) -> None:
    """Keep first-clear XP budgets on repeat challenges and enemy kills."""
    arena = plan.symbols.get("Arena_PreCalcXPForChallenge__FP4Moby")
    if arena is not None:
        code = plan.image.read(arena + 0x98, 24)
        words = struct.unpack("<6I", code)
        if (words[:3] != (0x3C013F80, 0x4481A000, 0x10400003) or words[3] & 0xFFFF0000 != 0x8E440000
                or words[4:] != (0x3C013E80, 0x4481A000)):
            raise RuntimeError("Arena repeat XP layout changed")
        # f20 is 1.0 for a first clear, 0.25 after a previous win.
        plan.patches.append(Patch(arena + 0xA8, code[16:20], packed([0x3C013F80])))
    moby = plan.symbols.get("MOBY_ComputeWeaponXP__FPC4MobyRC10DamageInfo")
    if moby is not None:
        code = plan.image.read(moby + 0x188, 32)
        if code != packed([0x14400005, 0, 0x3C013E80, 0x44810000, 0, 0x4600A502, 0x4600A024, 0x44080000]):
            raise RuntimeError("Enemy repeat XP layout changed")
        # Repeat kills normally give a quarter of the XP; make it the full amount.
        plan.patches.append(Patch(moby + 0x190, code[8:12], packed([0x3C013F80])))


def build_progression(plan: LevelPlan) -> tuple[ProgressionLayout, StealthLayout | None, MissionFailureLayout | None]:
    image, symbols, arena = plan.image, plan.symbols, plan.arena
    config = arena.allocate(packed([1, 1, 1]))
    base = require(symbols, NativeGlobals.GADGET_LIST)
    replay = require(symbols, NativeFunctions.GLOBALVARS_IS_IN_REPLAY_MODE)
    level_getter = require(symbols, NativeFunctions.GADGET_GET_CURRENT_POWER_LEVEL)
    a, b, c, d = struct.unpack("<4I", image.read(replay + 0x1C, 16))
    if a & 0xFFFF0000 != 0x3C020000 or b & 0xFFFF0000 != 0x8C440000 or c != 0x8C830ED4 or d != 0x0003182B:
        raise RuntimeError("Native NG+ getter changed")
    # The module hasn't initialised yet, so the client follows this pointer at runtime.
    save_pointer = signed_address(a, b)
    if save_pointer % 4 or not 0x100000 <= save_pointer <= 0x1FFFFFC:
        raise RuntimeError(f"Invalid native save pointer address: 0x{save_pointer:08X}")
    if image.read(level_getter + 0x20, 4) != packed([0x8C42005C]):
        raise RuntimeError("Weapon level getter layout changed")
    _replay_xp(plan)
    if plan.module == TREEHOUSE_MODULE:
        # The Treehouse has no combat, so weapon XP is switched off there.
        xp = require(symbols, NativeFunctions.GADGET_GETS_XP)
        original = image.read(xp, 8)
        if original != packed(XP_ENTRY):
            raise RuntimeError("Weapon XP entry changed")
        plan.patches.append(Patch(xp, original, packed([0x03E00008, 0x00001021])))

    # Challenge-only pickups are removed during object init, before the client
    # has set the save's challenge level, so that one check reads the AP level.
    pickup_challenge = None
    pickup_init = symbols.get("WeaponPickup_Init__FP4Moby")
    if pickup_init is not None:
        gate = image.read(pickup_init + 0x38, 24)
        if gate != packed([0x9042001C, 0x10400007, 0x8E510058, jump(replay, True), 0, 0x14400004]):
            raise RuntimeError("Challenge pickup initialization gate changed")
        pickup_challenge = arena.allocate(packed([INITIAL_CHALLENGE_LEVEL]))
        routine = arena.allocate(packed([lui(V0, hi(pickup_challenge)), lw(V0, lo(pickup_challenge), V0),
                                         jr(RA), 0]))
        plan.patches.append(Patch(pickup_init + 0x44, gate[12:16], packed([jump(routine, True)])))
    if plan.vendor:
        build_titan_price(plan)

    caps = None
    targets = [(NativeFunctions.PLAYER_GRANT_BOLTS, 0x27BDFFF0, 0xFFB00000)]
    if plan.module != TREEHOUSE_MODULE:
        xp = require(symbols, NativeFunctions.GADGET_GETS_XP)
        original = image.read(xp, 8)
        if original != packed(XP_ENTRY):
            raise RuntimeError("Weapon XP entry changed")
        caps = arena.allocate(bytes(Gadget.COUNT))
        tail = arena.allocate(resume(original, xp))
        guard = arena.allocate(manual_xp_guard(base, caps, tail, arena.allocate))
        plan.patches.append(Patch(xp, original, packed([jump(guard), 0])))
        targets.append((NativeFunctions.GLOBALVARS_ADD_EXPERIENCE, 0x27BDFFE0, None))
        # Clank's XP goes through its own function, not the player one above.
        if symbols.get(NativeFunctions.GLOBALVARS_ADD_CLANK_EXPERIENCE) is not None:
            targets.append((NativeFunctions.GLOBALVARS_ADD_CLANK_EXPERIENCE, 0x27BDFFF0, 0xFFB00000))
        award = image.read(xp + 0xFC, 16)
        if award != packed([0x0050182B, 0x0043900B, 0x16A00005, 0x8E840064]):
            raise RuntimeError("Weapon XP award layout changed")
        wrapper = arena.allocate(weapon_gain_wrapper(xp, config))
        plan.patches.append(Patch(xp + 0x104, award[8:], packed([jump(wrapper), 0])))
    for name, first, second in targets:
        target = require(symbols, name)
        original = image.read(target, 8)
        a, b = struct.unpack("<2I", original)
        if a != first or (b != second if second is not None else b & 0xFFFF0000 != 0x3C020000):
            raise RuntimeError(f"Gain routine changed: {name}")
        multiplier = config + (8 if name == NativeFunctions.PLAYER_GRANT_BOLTS else 4)
        wrapper = arena.allocate(gain_wrapper(target, original, multiplier))
        plan.patches.append(Patch(target, original, packed([jump(wrapper), 0])))
    stealth = build_stealth(plan)
    failure = build_mission_failure(plan)
    layout = ProgressionLayout(
        base=Address(base), save_pointer_address=Address(save_pointer),
        cap_address=None if caps is None else Address(caps),
        pickup_challenge_address=None if pickup_challenge is None else Address(pickup_challenge),
        config_address=Address(config))
    return layout, stealth, failure
