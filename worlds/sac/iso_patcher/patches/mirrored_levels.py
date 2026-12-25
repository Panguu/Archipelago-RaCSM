"""Mirror the main PS2 camera when the retail Mirrored Levels cheat is active."""
from worlds.sac.constants import Cheats
from worlds.sac.iso_patcher.toolchain import mips as m
from worlds.sac.iso_patcher.toolchain.asm import jump, packed
from worlds.sac.iso_patcher.toolchain.symbols import require

from .level_plan import LevelPlan
from .native_layouts import cheat_root_pointer

# DISPLAY_SetupProjection reads the main render target from g_pMcpGlobals.
MAIN_TARGET = 0x1C094
PROJECTION = 0x1C0


def _mirror_x(globals_ptr: int, cheat_ptr: int, *, target_offset: int, matrix: int,
              resume: int, delay: int) -> bytes:
    # s1 points into the active render target. Only touch temporary matrices
    # so the cached camera and clip planes remain unchanged between frames.
    asm = m.Assembler(*m.li32(m.T0, globals_ptr), m.lw(m.T0, 0, m.T0))
    # lw sign-extends the low half of the target offset.
    asm.branch(m.beq(m.T0, m.ZERO, 0), "done", delay=m.lui(m.T1, m.hi(MAIN_TARGET)))
    asm.emit(m.addu(m.T0, m.T0, m.T1), m.lw(m.T0, m.lo(MAIN_TARGET), m.T0))
    asm.emit(m.addiu(m.T1, m.S1, -target_offset))
    asm.branch(m.bne(m.T0, m.T1, 0), "done")
    asm.emit(*m.li32(m.T0, cheat_ptr), m.lw(m.T0, 0, m.T0))
    asm.branch(m.beq(m.T0, m.ZERO, 0), "done")
    asm.emit(m.lw(m.T0, Cheats.BITS, m.T0), m.andi(m.T0, m.T0, Cheats.MIRRORED_LEVELS))
    asm.branch(m.beq(m.T0, m.ZERO, 0), "done")
    # Toggle the sign bit of the little-endian float at matrix[0][0].
    asm.emit(m.lbu(m.T0, 3, matrix), m.xori(m.T0, m.T0, 0x80), m.sb(m.T0, 3, matrix))
    asm.label("done")
    asm.emit(jump(resume), delay)
    return asm.code()


def build_mirrored_levels(plan: LevelPlan) -> None:
    globals_ptr = require(plan.symbols, "g_pMcpGlobals")
    root = cheat_root_pointer(plan.image, plan.symbols)
    _viewport(plan, globals_ptr, root)
    _primitives(plan, globals_ptr, root)


def _viewport(plan: LevelPlan, globals_ptr: int, root: int) -> None:
    """Mirror the viewport before AGL builds both PS2 world and camera transforms."""
    setup, calculate, multiply = require(
        plan.symbols, "SetViewport__16AglRenderSurfaceP7ApeRectT1",
        "CalcViewportMtx__16AglRenderSurfaceR6AMtx44PC7ApeRectff", "Mul__6AMtx44RC6AMtx44T1")
    # s0 is the stack-local viewport, s1 the current target. The two products
    # go to scratchpad 0x700000B0 and 0x70000130 for the PS2 mesh shaders.
    site = setup + 0x54
    output = m.dmove(m.A0, m.SP)
    viewport = m.dmove(m.A2, m.S0)
    if (plan.image.read(site - 8, 24) != packed([
            jump(calculate, True), m.dmove(m.A0, m.S0), output, viewport,
            jump(multiply, True), m.addiu(m.A1, m.S1, 0x180)])
            or plan.image.read(setup + 0x78, 12) != packed([
                viewport, jump(multiply, True), m.addiu(m.A1, m.S1, PROJECTION)])):
        raise RuntimeError("Unexpected PS2 viewport setup")
    hook = plan.arena.allocate(_mirror_x(globals_ptr, root, target_offset=0, matrix=m.S0,
                                         resume=site + 8, delay=output))
    plan.patches.extend(plan.capture([(site, packed([jump(hook), viewport]))]))


def _primitives(plan: LevelPlan, globals_ptr: int, root: int) -> None:
    """The primitive command buffer has its own projection copy."""
    begin, upload = require(
        plan.symbols, "BeginRenderTarget__14AglPrimCmndBuf",
        "AddProjMatrix__14AglPrimCmndBufRC6AMtx44")
    site = upload + 0x68
    cursor = m.lw(m.V1, 0x10, m.S0)
    if (plan.image.read(begin + 0x24, 8) != packed([jump(upload, True), m.addiu(m.A1, m.A1, PROJECTION)])
            or plan.image.word(upload + 0x18) != m.daddu(m.S1, m.A1, m.ZERO)
            or plan.image.read(site - 4, 16) != packed([
                m.addiu(m.A2, m.ZERO, 64), cursor, m.ld(m.S1, 8, m.SP), m.addiu(m.V1, m.V1, 64)])):
        raise RuntimeError("Unexpected PS2 projection upload layout")
    hook = plan.arena.allocate(_mirror_x(globals_ptr, root, target_offset=PROJECTION, matrix=m.V1,
                                         resume=site + 8, delay=m.ld(m.S1, 8, m.SP)))
    plan.patches.extend(plan.capture([(site, packed([jump(hook), cursor]))]))
