"""Build a callable HUD draw function for a patch.

    draw = build_text_box(plan, MULTI_LINE, left=32, background=SacBackgroundColours.PURPLE)
    asm.emit(*m.li32(m.A0, text_address), jump(draw, True), m.NOP)

Pass a NUL-terminated game string in a0 (LF for line breaks). Call once per
visible frame from a HUD hook, saving ra as for any native call. The caller
owns the text and timing. Each function has its own writable window.
"""
from dataclasses import replace

from worlds.sac.constants import SINGLE_LINE, TextBox
from worlds.sac.constants.text_box import OPENING_OFFSETS
from worlds.sac.iso_patcher.layouts import HudLayout
from worlds.sac.iso_patcher.toolchain import mips as m
from worlds.sac.iso_patcher.toolchain.asm import jump, packed
from worlds.sac.iso_patcher.toolchain.symbols import require

from .level_plan import LevelPlan


def build_text_box(plan: LevelPlan, style: TextBox = SINGLE_LINE, **overrides) -> int:
    """Return a MIPS entry point taking the text pointer in a0."""
    draw = require(plan.symbols, "HUD_FontPrintWindowArea__FP20tFontPrintWindowData")
    window = plan.arena.allocate(replace(style, **overrides).window())
    # Tail-call the native renderer so it returns directly to our caller.
    return plan.arena.allocate(packed([
        *m.li32(m.T0, window), m.sw(m.A0, 0x14, m.T0),
        jump(draw), m.addu(m.A0, m.T0, m.ZERO),
    ]))


def _draw_cap(asm, center, widget, side, edge, inset):
    """Match HUD_RenderOneLiner's widget arguments with our own height and bounds."""
    asm.emit(jump(center, True), m.dmove(m.A0, m.S1),
             m.dmove(m.A3, m.V0), m.lw(m.A0, side, m.S0),
             m.addiu(m.A1, m.ZERO, 1), m.lw(m.A2, edge, m.S1), m.addiu(m.A2, m.A2, inset),
             m.lui(m.T0, 0x3F80), 0x44886000,  # mtc1 t0, f12 (width 1.0)
             m.lw(m.T0, SCALE, m.S0), 0x44886800,  # mtc1 t0, f13
             0x44807000, 0x44807800,  # mtc1 zero, f14/f15
             jump(widget, True), m.addiu(m.T0, m.ZERO, -1))


# Offsets from s0, the private AP window state. Keep the four opening words
# contiguous for IsoHelpers and the slide offsets immediately after them.
OPENING, SCALE, TOP, BOTTOM = 0, 4, 8, 12
TIMER, PAUSED, LEFT, RIGHT, BLINK = 24, 28, 32, 36, 40


def build_hud_effects(plan: LevelPlan, hud: HudLayout) -> HudLayout:
    """Draw after the retail one-liner, advancing only on visible gameplay frames."""
    main, render, draw, center, widget = require(
        plan.symbols, "HUD_RenderMainGameHud__Fv", "HUD_RenderOneLiner__Fv",
        "HUD_FontPrintWindowArea__FP20tFontPrintWindowData", "GetCenterY__17HUD_BoundingBox16",
        "HUD_DrawWidget3d__FUiUciifffUif")
    site = main + 0x30
    if plan.image.read(site, 8) != packed([jump(render, True), m.NOP]):
        raise RuntimeError("Unexpected main HUD one-liner call")
    prompts = require(plan.symbols, "HUD_PromptIsShowing__Fv", "HUDPROMQ_IsShowing__Fv",
                      "HUDHELP_IsHelpShowing__Fv", "HUDDIAG_IsShowing__Fv")
    state = plan.arena.allocate(bytes(16) + OPENING_OFFSETS + bytes(BLINK + 4 - 16 - len(OPENING_OFFSETS)))
    window = plan.arena.allocate(bytes(len(SINGLE_LINE.window())))
    buffer = plan.arena.allocate(bytes(256))

    # The original call also maintains the disconnection heartbeat. Let it
    # run first so the warning takes priority over an in-flight notification.
    asm = m.Assembler(m.addiu(m.SP, m.SP, -32), m.sd(m.RA, 16, m.SP),
                      m.sd(m.S0, 0, m.SP), m.sd(m.S1, 8, m.SP),
                      jump(render, True), m.NOP, *m.li32(m.S0, state))
    for address in (hud.timer, hud.screen):
        asm.emit(*m.li32(m.T0, address), m.lw(m.T0, 0, m.T0))
        asm.branch(m.bne(m.T0, m.ZERO, 0), "pause")
    for predicate in prompts:
        asm.emit(jump(predicate, True), m.NOP)
        asm.branch(m.bne(m.V0, m.ZERO, 0), "pause")
    asm.emit(m.sw(m.ZERO, PAUSED, m.S0), m.lw(m.T0, TIMER, m.S0))
    asm.branch(m.beq(m.T0, m.ZERO, 0), "done")
    asm.emit(*m.li32(m.S1, window), m.addiu(m.T0, m.T0, -1), m.sw(m.T0, TIMER, m.S0),
             m.lw(m.T2, OPENING, m.S0))
    asm.branch(m.beq(m.T2, m.ZERO, 0), "draw")
    asm.emit(m.addiu(m.T2, m.T2, -1), m.sw(m.T2, OPENING, m.S0),
             m.andi(m.T2, m.T2, 7), m.addu(m.T2, m.S0, m.T2),
             m.lbu(m.T3, 16, m.T2), m.lw(m.T4, TOP, m.S0), m.lw(m.T5, BOTTOM, m.S0),
             m.addu(m.T4, m.T4, m.T3), m.addu(m.T5, m.T5, m.T3),
             m.sw(m.T4, 4, m.S1), m.sw(m.T5, 12, m.S1))
    asm.label("draw")
    asm.emit(jump(draw, True), m.dmove(m.A0, m.S1), m.lw(m.T0, SCALE, m.S0))
    asm.branch(m.beq(m.T0, m.ZERO, 0), "done")
    _draw_cap(asm, center, widget, LEFT, 0, 1)
    _draw_cap(asm, center, widget, RIGHT, 8, -1)
    asm.branch(m.beq(m.ZERO, m.ZERO, 0), "done")
    asm.label("pause")
    asm.emit(m.addiu(m.T0, m.ZERO, 1), m.sw(m.T0, PAUSED, m.S0))
    asm.label("done")
    asm.emit(m.ld(m.RA, 16, m.SP), m.ld(m.S1, 8, m.SP), m.ld(m.S0, 0, m.SP),
             m.jr(m.RA), m.addiu(m.SP, m.SP, 32))
    hook = plan.arena.allocate(asm.code())
    plan.patches.extend(plan.capture([(site, packed([jump(hook, True)]))]))
    return replace(hud, buffer=buffer, window=window, opening=state, timer=state + TIMER,
                   cooldown=state + PAUSED, left=state + LEFT, right=state + RIGHT, blink=state + BLINK)
