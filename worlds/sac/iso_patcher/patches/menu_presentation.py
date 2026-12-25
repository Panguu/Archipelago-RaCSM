"""Lets the client replace the text in the Case Files and challenge detail panes, and makes every challenge row
selectable. The game's shared string table is never modified.
"""
from worlds.sac.iso_patcher.layouts import Address, MenusLayout
from worlds.sac.iso_patcher.toolchain import mips as m
from worlds.sac.iso_patcher.toolchain.asm import Patch, jump, packed
from worlds.sac.iso_patcher.toolchain.symbols import require

from .level_plan import LevelPlan

# Mailbox: selected text ID, original text pointer, published ID, then the text.
CAPACITY = 512
CHALLENGE_CALLS = (
    ("SCRNRATCHETARENA_Render__Fv", 0x3F0),
    ("SCRNGADGETBOTARENA_Render__Fv", 0x200),
    ("SCRNVEHICLECHALLENGES_Render__Fv", 0x1E0),
)


def build_menus(plan: LevelPlan) -> MenusLayout:
    symbols, arena = plan.symbols, plan.arena
    get_string, draw, case_render = require(
        symbols, "GetStr__Fi", "HUD_FontPrintWindow__FssssP20tFontPrintWindowData", "SCRNGALACTICMAP_Render__Fv")
    mailbox = arena.allocate(bytes(12 + CAPACITY))

    def redirect(site, target, entry):
        original = packed([jump(target, True)])
        if plan.image.read(site, 4) != original:
            raise RuntimeError(f"Menu call changed at {site:#x}")
        plan.patches.append(Patch(site, original, packed([jump(entry, True)])))

    # Only the menu checks change; win counts and level unlocks stay as they are.
    ratchet = require(symbols, "SCRNRATCHETARENA_Init__Fv")
    redirect(ratchet + 0x190, require(symbols, "Arena_GetChallengesUnlockedCount__FUi"),
             require(symbols, "Arena_GetTotalChallengeCount__Fi"))
    unlocked = arena.allocate(packed([m.jr(m.RA), m.addiu(m.V0, m.ZERO, 1)]))
    not_locked = arena.allocate(packed([m.jr(m.RA), m.move(m.V0, m.ZERO)]))
    for menu, predicate, offsets, result in (
        (ratchet, "Arena_IsChallengeUnlocked__FUiUi", (0x29C, 0x31C, 0x388, 0x4D0), unlocked),
        (require(symbols, "SCRNGADGETBOTARENA_Init__Fv"), "GadgetBotGlobal_IsSectionLocked__FUiUi",
         (0x304, 0x37C, 0x3E0, 0x498), not_locked),
        (require(symbols, "SCRNVEHICLECHALLENGES_Init__Fv"), "VehicleChallengeGlobal_IsSectionLocked__FUiUi",
         (0x314, 0x38C, 0x3F0, 0x4A8), not_locked),
    ):
        for offset in offsets:
            redirect(menu + offset, require(symbols, predicate), result)

    # Record the selected challenge and its original text. If the client has
    # published text for that same ID, show it; otherwise show the original.
    challenge = arena.allocate(packed([
        m.addiu(m.SP, m.SP, -16), m.sd(m.RA, 0, m.SP),
        jump(get_string, True), m.sw(m.A0, 8, m.SP),
        m.ld(m.RA, 0, m.SP), m.lw(m.T1, 8, m.SP), m.addiu(m.SP, m.SP, 16),
        *m.li32(m.T0, mailbox),
        m.sw(m.V0, 4, m.T0), m.sw(m.T1, 0, m.T0), m.lw(m.T2, 8, m.T0),
        m.bne(m.T1, m.T2, 2), m.NOP, m.addiu(m.V0, m.T0, 12),
        m.jr(m.RA), m.NOP,
    ]))
    for symbol, offset in CHALLENGE_CALLS:
        redirect(require(symbols, symbol) + offset, get_string, challenge)

    # Case Files pane: s4 is the selected mission and t0 its text window.
    # Swap in the client's text for one draw, then restore the pointer.
    case = arena.allocate(packed([
        *m.li32(m.T1, mailbox), m.lw(m.T2, 0x3C, m.S4),
        m.sw(m.T2, 0, m.T1), m.lw(m.T3, 8, m.T1),
        m.beq(m.T2, m.T3, 3), m.NOP, jump(draw), m.NOP,
        m.addiu(m.SP, m.SP, -16), m.sd(m.RA, 0, m.SP), m.sw(m.T0, 8, m.SP),
        m.lw(m.T2, 0x14, m.T0), m.sw(m.T2, 12, m.SP), m.addiu(m.T1, m.T1, 12),
        jump(draw, True), m.sw(m.T1, 0x14, m.T0),
        m.ld(m.RA, 0, m.SP), m.lw(m.T0, 8, m.SP), m.lw(m.T2, 12, m.SP),
        m.sw(m.T2, 0x14, m.T0), m.jr(m.RA), m.addiu(m.SP, m.SP, 16),
    ]))
    redirect(case_render + 0xDC8, draw, case)
    return MenusLayout(mailbox=Address(mailbox))
