"""The retail debug-print functions only save their arguments and return. Making them return at once
frees everything after the early return for new code.
"""
import itertools
from dataclasses import dataclass

from worlds.sac.constants import DebugDrawFunctions
from worlds.sac.iso_patcher.toolchain import mips as m
from worlds.sac.iso_patcher.toolchain.asm import Patch, packed
from worlds.sac.iso_patcher.toolchain.image import ModuleImage
from worlds.sac.iso_patcher.toolchain.symbols import require

TEXT_SIGNATURE = packed([
    m.addiu(m.SP, m.SP, -112), m.sd(m.A3, 72, m.SP), m.sd(m.T0, 80, m.SP), m.sd(m.T1, 88, m.SP),
    m.sd(m.T2, 96, m.SP), m.sd(m.T3, 104, m.SP), m.swc1(m.F12, 56, m.SP), m.swc1(m.F14, 60, m.SP),
    m.swc1(m.F16, 64, m.SP), m.swc1(m.F18, 68, m.SP), m.jr(m.RA), m.addiu(m.SP, m.SP, 112),
])
VECTOR_SIGNATURE = packed([
    m.addiu(m.SP, m.SP, -112), m.sd(m.A2, 64, m.SP), m.sd(m.A3, 72, m.SP), m.sd(m.T0, 80, m.SP),
    m.sd(m.T1, 88, m.SP), m.sd(m.T2, 96, m.SP), m.sd(m.T3, 104, m.SP), m.swc1(m.F12, 48, m.SP),
    m.swc1(m.F14, 52, m.SP), m.swc1(m.F16, 56, m.SP), m.swc1(m.F18, 60, m.SP), m.jr(m.RA),
    m.addiu(m.SP, m.SP, 112),
])
STYLED_SIGNATURE = packed([
    m.addiu(m.SP, m.SP, -96), m.sd(m.T0, 64, m.SP), m.sd(m.T1, 72, m.SP), m.sd(m.T2, 80, m.SP),
    m.sd(m.T3, 88, m.SP), m.swc1(m.F12, 48, m.SP), m.swc1(m.F14, 52, m.SP), m.swc1(m.F16, 56, m.SP),
    m.swc1(m.F18, 60, m.SP), m.jr(m.RA), m.addiu(m.SP, m.SP, 96),
])
RETURN_IMMEDIATELY = packed([m.jr(m.RA), m.NOP])


@dataclass(frozen=True)
class DebugStub:
    symbol: str
    signature: bytes


DEBUG_STUBS = (
    DebugStub(DebugDrawFunctions.PRINT_TEXT, TEXT_SIGNATURE),
    DebugStub(DebugDrawFunctions.PRINT_VECTOR_TEXT, VECTOR_SIGNATURE),
    DebugStub(DebugDrawFunctions.PRINT_DROP_TEXT, STYLED_SIGNATURE),
    DebugStub(DebugDrawFunctions.PRINT_OUTLINE_TEXT, STYLED_SIGNATURE),
)


def free_debug_stubs(image: ModuleImage, symbols) -> tuple[list[Patch], list[tuple[int, int]]]:
    """Return the early-return edits and the (start, end) space each one frees, in DEBUG_STUBS order."""
    edits, ranges = [], []
    for stub in DEBUG_STUBS:
        address = require(symbols, stub.symbol)
        if image.read(address, len(stub.signature)) != stub.signature:
            raise RuntimeError(f"Debug stub layout changed: {stub.symbol}")
        edits.append(Patch(address, stub.signature[:len(RETURN_IMMEDIATELY)], RETURN_IMMEDIATELY))
        ranges.append((address + len(RETURN_IMMEDIATELY), address + len(stub.signature)))
    extents = sorted((edit.address, end) for edit, (_, end) in zip(edits, ranges, strict=True))
    if any(end > next_start for (_, end), (next_start, _) in itertools.pairwise(extents)):
        raise RuntimeError("Debug stubs overlap")
    return edits, ranges
