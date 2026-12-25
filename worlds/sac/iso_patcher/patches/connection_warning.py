"""Shows a HUD warning whenever the client stops renewing its heartbeat."""
from worlds.sac.iso_patcher.layouts import Address, Code, ConnectionWarningLayout
from worlds.sac.iso_patcher.toolchain import mips as m
from worlds.sac.iso_patcher.toolchain.asm import Patch, jump, packed, words
from worlds.sac.iso_patcher.toolchain.symbols import require

from .level_plan import LevelPlan
from .native_layouts import one_liner, triangle_storage
from .patch_helpers import resume

MESSAGE = b"Disconnected from Archipelago\nReconnect the AP client\0"
# Vendor text uses the start of the debug triangle routine, so the warning goes at the end.
ENTRY_OFFSET = 152
HEARTBEAT_OFFSET = 252


def routine(heartbeat, message, show, render, original, cooldown):
    asm = m.Assembler(*m.li32(m.T0, heartbeat), m.lw(m.T1, 0, m.T0))
    asm.branch(m.beq(m.T1, m.ZERO, 0), "warn")
    asm.emit(m.addiu(m.T1, m.T1, -1), m.sw(m.T1, 0, m.T0))
    asm.branch(m.beq(m.ZERO, m.ZERO, 0), "resume")
    asm.label("warn")
    asm.emit(m.addiu(m.SP, m.SP, -16), m.sd(m.RA, 0, m.SP),
             *m.li32(m.T0, cooldown), m.sw(m.ZERO, 0, m.T0),
             *m.li32(m.A0, message), m.addiu(m.A1, m.ZERO, 0),
             jump(show, True), m.addiu(m.A2, m.ZERO, 60),
             m.ld(m.RA, 0, m.SP), m.addiu(m.SP, m.SP, 16))
    # Both paths run the two prologue instructions the hook replaced.
    asm.label("resume")
    return asm.code() + resume(original, render)


def build_connection_warning(plan: LevelPlan) -> ConnectionWarningLayout:
    image = plan.image
    cooldown = one_liner(image, plan.symbols).cooldown
    show, render = require(plan.symbols, "HUD_ShowOneLiner__FPCcbi", "HUD_RenderOneLiner__Fv")
    storage, native = triangle_storage(image, plan.symbols)
    original = image.read(render, 8)
    first, second = words(original)
    # The second instruction is either LUI v0 or a stack store. Both are
    # safe to run again from the hook.
    replayable = second & 0xFFFF0000 == 0x3C020000 or second & 0xFFE00000 == 0xFFA00000
    if first != m.addiu(m.SP, m.SP, -32) or not replayable:
        raise RuntimeError(f"Connection warning render prologue changed at {render:#x}: {first:08x} {second:08x}")
    entry = storage + ENTRY_OFFSET
    heartbeat, message = storage + HEARTBEAT_OFFSET, storage + HEARTBEAT_OFFSET + 4
    code = routine(heartbeat, message, show, render, original, cooldown)
    if len(code) > heartbeat - entry:
        raise RuntimeError("Connection warning exceeds verified storage")
    payload = code.ljust(heartbeat - entry, b"\0") + packed([0]) + MESSAGE
    if entry + len(payload) > storage + len(native):
        raise RuntimeError("Connection warning message exceeds verified storage")
    edits = [Patch(entry, native[entry - storage:entry - storage + len(payload)], payload),
             Patch(render, original, packed([jump(entry), m.NOP]))]
    if not any(patch.address == storage for patch in plan.patches):
        edits.insert(0, Patch(storage, native[:8], packed([m.jr(m.RA), m.NOP])))
    if any(plan.overlaps(edit.address, len(edit.replacement)) for edit in edits):
        raise RuntimeError("Connection warning storage is occupied")
    plan.patches.extend(edits)
    return ConnectionWarningLayout(heartbeat=Address(heartbeat), code=Code.span(entry, len(code)))
