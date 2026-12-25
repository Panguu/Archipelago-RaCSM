"""Count the successful End(StealthTakeDown) path per case, not the transient enemy list."""
from worlds.sac.constants import CASE_MODULES, CASES_BY_OPERATIVE, STEALTH_CASES, STEALTH_MAX_PER_CASE, SACOperatives
from worlds.sac.iso_patcher.layouts import Address, Code, StealthLayout
from worlds.sac.iso_patcher.toolchain import mips as m
from worlds.sac.iso_patcher.toolchain.asm import Patch, jump, packed

from .level_plan import LevelPlan

END = "End__15StealthTakeDown"
KILL = "CLANKSTEALTH_GiveStealthKill__FP4Mobyf"
# Each Clank case has its own module, so the module tells us the case.
CLANK_CASES = {CASE_MODULES[case.name]: case.name for case in CASES_BY_OPERATIVE[SACOperatives.CLANK]}


def wrapper(counter, target):
    # At this call site all these registers are caller-saved; preserve
    # a0, f12 and ra for the original native call via a tail jump.
    return packed([m.lui(m.T0, m.hi(counter)), m.lw(m.T1, m.lo(counter), m.T0),
                   m.sltiu(m.T2, m.T1, STEALTH_MAX_PER_CASE), m.beq(m.T2, m.ZERO, 2),
                   m.addiu(m.T1, m.T1, 1), m.sw(m.T1, m.lo(counter), m.T0),
                   jump(target), 0])


def build_stealth(plan: LevelPlan) -> StealthLayout | None:
    case = CLANK_CASES.get(plan.module)
    if case not in STEALTH_CASES:
        return None
    end, kill = plan.symbols.get(END), plan.symbols.get(KILL)
    if end is None and kill is None:
        return None
    if end is None or kill is None:
        raise RuntimeError("Incomplete native stealth exports")
    # Both failure flags bypass the success-only call at End + 0xB0.
    expected = {0x3C: 0x92220015, 0x40: 0x54400005, 0x48: 0x9222002C, 0x4C: 0x10400014, 0x98: 0x10000012,
                0xA8: 0x3C013F80, 0xAC: 0x44816000, 0xB0: jump(kill, link=True), 0xB4: 0x8E040010}
    if any(plan.image.word(end + offset) != word for offset, word in expected.items()):
        raise RuntimeError("Native successful stealth takedown path changed")
    counter = plan.arena.allocate(packed([0]))
    code = wrapper(counter, kill)
    address = plan.arena.allocate(code)
    site = end + 0xB0
    plan.patches.append(Patch(site, packed([expected[0xB0]]), packed([jump(address, link=True)])))
    return StealthLayout(case=case, counter=Address(counter), site=Code.span(site, 4),
                         code=Code.span(address, len(code)))
