"""The vendor's title and description draw the client's text for an AP offer, published through a mailbox."""
import struct

from worlds.sac.iso_patcher.layouts import Address, PresentationLayout
from worlds.sac.iso_patcher.toolchain import mips as m
from worlds.sac.iso_patcher.toolchain.asm import Patch, jump, packed
from worlds.sac.iso_patcher.toolchain.symbols import require

from .level_plan import LevelPlan
from .native_layouts import TRIANGLE_SIZE, one_liner, triangle_storage

# Offsets into SCRNVENDOR_Render of the title draws and the description draw.
TITLE_CALLS = (0x3FC, 0x464, 0x4CC)
DESCRIPTION_CALL = 0x5FC


def routine(mailbox, encoded):
    # The two entry stubs set t3 to the original draw call and t4 to the
    # text offset, then share this routine.
    asm = m.Assembler(*m.li32(m.T0, mailbox))
    for i, native_offset in enumerate((None, 0x0C, 0x10, 0x14)):
        asm.emit(m.lw(m.T1, i * 4, m.T0))
        if native_offset is not None:
            asm.emit(m.lw(m.T2, native_offset, m.S5))
        asm.branch(m.bne(m.T1, m.S5 if i == 0 else m.T2, 0), "fallback")
    asm.emit(m.addu(m.T0, m.T0, m.T4), m.sw(m.T0, 0x14, m.A0),
             m.lui(m.T2, m.hi(encoded)), m.addiu(m.T1, m.ZERO, 1),
             m.sb(m.T1, m.lo(encoded), m.T2))
    asm.label("fallback")
    asm.emit(m.jr(m.T3), m.NOP)
    return asm.code()


def build_vendor_presentation(plan: LevelPlan) -> PresentationLayout:
    image = plan.image
    hud = one_liner(image, plan.symbols)
    render, title, description, encoded = require(
        plan.symbols, "SCRNVENDOR_Render__Fv", "HUD_FontPrintWindowAreaScaledXY__FP20tFontPrintWindowDataff",
        "HUD_FontPrintWindowArea__FP20tFontPrintWindowData", "HUD_SetUseEncodedTextColorTo__Fb")
    storage, storage_original = triangle_storage(image, plan.symbols)
    w = struct.unpack("<3I", image.read(encoded, 12))
    if w[0] & 0xFFFF0000 != 0x3C020000 or w[1] != 0x03E00008 or w[2] & 0xFFFF0000 != 0xA0440000:
        raise RuntimeError("Vendor encoded color switch changed")
    encoded = m.signed_address(w[0], w[2])
    if plan.overlaps(storage, TRIANGLE_SIZE):
        raise RuntimeError("Vendor debug storage is already occupied")
    body = bytearray(packed([m.jr(m.RA), m.NOP]))
    common = storage + len(body)
    body.extend(routine(hud.buffer, encoded))
    patches = []
    for sites, offset, target in ((TITLE_CALLS, 16, title), ((DESCRIPTION_CALL,), 104, description)):
        address = storage + len(body)
        body.extend(packed([*m.li32(m.T3, target), jump(common), m.addiu(m.T4, m.ZERO, offset)]))
        for site in sites:
            original = packed([jump(target, True)])
            if image.read(render + site, 4) != original:
                raise RuntimeError("Vendor text draw call changed")
            patches.append(Patch(render + site, original, packed([jump(address, True)])))
    if len(body) > TRIANGLE_SIZE:
        raise RuntimeError("Vendor text exceeds verified storage")
    plan.patches.extend([Patch(storage, storage_original[:len(body)], bytes(body)), *patches])
    return PresentationLayout(mailbox=Address(hud.buffer), timer=Address(hud.timer))
