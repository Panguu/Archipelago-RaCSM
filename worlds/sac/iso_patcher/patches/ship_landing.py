"""Let a ready level land without waiting for the end of the ship's flight path."""
from worlds.sac.iso_patcher.toolchain import mips as m
from worlds.sac.iso_patcher.toolchain.asm import jump, packed

RENDER = 0x104908  # Render__9ShipTransf
SITE = RENDER + 0x94
FLAGS = 0x20635C  # byte containing bits 32..39 of the MCP flags
LANDING = 0x74
COUNTDOWN = -0x1274
LANDING_FRAMES = 10  # the renderer acknowledges at 2, after decrementing


def landing_code() -> bytes:
    # main_GameStart sets bit 39 after successful level setup and waits for
    # Render to clear it. Start the native countdown once, even mid-flight.
    asm = m.Assembler(m.lui(m.T0, m.hi(FLAGS)), m.lbu(m.T1, m.lo(FLAGS), m.T0),
                      m.srl(m.T2, m.T1, 7))
    asm.branch(m.beq(m.T2, m.ZERO, 0), "resume", delay=m.lw(m.T3, LANDING, m.S2))
    asm.branch(m.bne(m.T3, m.ZERO, 0), "resume", delay=m.ori(m.T1, m.T1, 0x40))
    # Match the landing signal at Render+0x488. The original code stores
    # the decremented count and clears both the request and landing state.
    asm.emit(m.sb(m.T1, m.lo(FLAGS), m.T0), m.sw(m.T2, LANDING, m.S2),
             m.addiu(m.V0, m.ZERO, LANDING_FRAMES))
    asm.label("resume")
    asm.emit(jump(SITE + 8), m.NOP)
    return asm.code()


def install_ship_landing(result: bytearray, file_offset, routine: int, code: bytes) -> None:
    # s0 already holds 0x1b. Drop its redundant reload and keep the original
    # countdown load in the jump delay slot. The non-ship path skips this site.
    load = m.lw(m.V0, COUNTDOWN, m.V0)
    checks = (
        (0x28, [m.lui(m.S0, 0x1B)]),
        (0x8C, [m.lui(m.V0, 0x1B), m.dmove(m.T4, m.S0), m.dmove(m.S0, m.V0), load, 0x18400036]),
        (0x140, [m.lw(m.V1, COUNTDOWN, m.S0), m.addiu(m.V0, m.ZERO, 2), 0x146200DB,
                 m.lui(m.V0, 0x20), m.sw(m.ZERO, LANDING, m.S2)]),
    )
    for offset, instructions in checks:
        expected = packed(instructions)
        start = file_offset(RENDER + offset, len(expected))
        if result[start:start + len(expected)] != expected:
            raise ValueError(f"Unexpected ship renderer at {RENDER + offset:#x}")
    site = file_offset(SITE, 8)
    result[site:site + 8] = packed([jump(routine), load])
    start = file_offset(routine, len(code))
    result[start:start + len(code)] = code
