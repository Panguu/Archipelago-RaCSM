"""Disable optional HelpDesk tips while preserving required prompts."""
from worlds.sac.iso_patcher.toolchain import mips as m
from worlds.sac.iso_patcher.toolchain.asm import Patch, packed
from worlds.sac.iso_patcher.toolchain.symbols import require


def helpdesk_default(symbols) -> Patch:
    init = require(symbols, "GLOBALVARS_Init__FP15tGLOBALVARS_ALLb")
    # HUDHELP_IsHelpOn reads the word at global settings + 0x10.
    return Patch(init + 0x178, packed([m.sw(m.A2, 0x10, m.V0)]), packed([m.sw(m.ZERO, 0x10, m.V0)]))


def lock_helpdesk(symbols) -> list[Patch]:
    """Ignore saved On values and keep the Audio/Visual toggle off."""
    enabled, update, render = require(symbols, "HUDHELP_IsHelpOn__Fv",
                                      "SCRNAUDIOVIS_Update__Fv", "SCRNAUDIOVIS_Render__Fv")
    read = packed([m.lw(m.V0, 0x10, m.V1)])
    off = packed([m.move(m.V0, m.ZERO)])
    return [
        helpdesk_default(symbols),
        Patch(enabled + 8, read, off),
        Patch(update + 0x258, packed([m.sw(m.V0, 0x10, m.A3)]), packed([m.sw(m.ZERO, 0x10, m.A3)])),
        Patch(render + 0x38C, read, off),
    ]
