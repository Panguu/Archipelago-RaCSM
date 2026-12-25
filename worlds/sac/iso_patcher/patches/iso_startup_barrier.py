"""The resident loader waits while the level's relocation status is -1. The ISO
sends that check through a routine in free executable space instead:

- not armed (at boot, or with no client): the original status check;
- armed: keep waiting until the client writes -1 to GameState.REQUESTED_MODULE.

Arming is a lease the loader counts down on each check and the client renews
every poll, so a crashed client only holds a load until the lease runs out.
"""
import struct

from worlds.sac.constants import GameState, ResidentLoader
from worlds.sac.iso_patcher.toolchain import mips as m
from worlds.sac.iso_patcher.toolchain.asm import jump, packed

from .ship_landing import install_ship_landing, landing_code

SITE_RETURN = ResidentLoader.SIGNATURE_START + 8  # the original "li a0, -1; beq v0, a0, wait"
ROUTINE_SIZE = 15 * 4  # 14 instructions, then the lease word


def site_code(routine: int) -> bytes:
    """The loader site: jump to the routine instead of calling the status getter."""
    return packed([jump(routine), m.NOP, *ResidentLoader.SIGNATURE[2:]])


def routine_code(routine: int) -> bytes:
    arm = routine + ROUTINE_SIZE - 4
    status = ResidentLoader.STATUS
    request = GameState.REQUESTED_MODULE
    # a0 is free: the original code sets it to -1 straight after the site.
    return packed([
        m.lui(m.V1, m.hi(arm)),
        m.lw(m.A0, m.lo(arm), m.V1),       # checks left on the lease
        m.beq(m.A0, m.ZERO, 9),            # not armed, or the lease ran out: go to the original check
        m.lui(m.V0, m.hi(status)),         # (delay slot)
        m.addiu(m.A0, m.A0, -1),
        m.sw(m.A0, m.lo(arm), m.V1),       # use up one check
        m.lui(m.V0, m.hi(request)),
        m.lw(m.V0, m.lo(request), m.V0),
        m.addiu(m.V0, m.V0, 1),            # 0 once the client has released (request == -1)
        m.sltu(m.V0, m.ZERO, m.V0),        # 1 while still held
        jump(SITE_RETURN),
        m.sub_(m.V0, m.ZERO, m.V0),        # -1 while held, so the original check keeps waiting
        jump(SITE_RETURN),                 # not armed: carry on with the original check...
        m.lw(m.V0, m.lo(status), m.V0),    # ...on v0 = relocation status, as the getter returns
        0,                                 # lease word: 0 at boot, renewed by the client
    ])


def find_routine_space(data: bytes, size_needed: int = ROUTINE_SIZE) -> int:
    """Address of linker padding in a loaded, executable part of the ELF for the routine.

    Uses the gaps between allocated sections: bytes the game loads but that no
    section, and so no code or data, occupies. They must be zero in the file.
    """
    shoff = struct.unpack_from("<I", data, 32)[0]
    shentsize, shnum = struct.unpack_from("<HH", data, 46)
    if not shoff or shentsize != 40 or not shnum or shoff + shentsize * shnum > len(data):
        raise ValueError("Executable has no section headers to find free space with")
    sections = []
    for index in range(shnum):
        _, kind, flags, address, _, size, *_ = struct.unpack_from("<10I", data, shoff + index * 40)
        if flags & 2 and kind != 8 and size:  # SHF_ALLOC, not SHT_NOBITS
            sections.append((address, address + size))
    sections.sort()

    phoff = struct.unpack_from("<I", data, 28)[0]
    phentsize, phnum = struct.unpack_from("<HH", data, 42)
    for index in range(phnum):
        kind, offset, start, _, filesz, _, flags, _ = struct.unpack_from("<8I", data, phoff + index * phentsize)
        if kind != 1 or not flags & 1:  # executable PT_LOAD segments only
            continue
        end = start + filesz
        inside = [(max(a, start), min(b, end)) for a, b in sections if a < end and b > start]
        # A gap runs from the end of one section to the next section (or the segment end).
        for (_, section_end), next_start in zip(inside, [*(a for a, _ in inside[1:]), end], strict=True):
            gap_start = (section_end + 7) & ~7
            if next_start - gap_start >= size_needed:
                file_start = offset + gap_start - start
                if not any(data[file_start:file_start + size_needed]):
                    return gap_start
    raise ValueError("No free space in the executable for the loader routine")


def patch_resident_loader(data: bytes) -> tuple[bytes, int]:
    """Install the barrier and ship landing hook. Returns the patched executable and the routine's address."""
    if len(data) < 52 or data[:7] != b"\x7fELF\x01\x01\x01":
        raise ValueError("Expected ELF32 little-endian executable")
    phoff = struct.unpack_from("<I", data, 28)[0]
    size, count = struct.unpack_from("<HH", data, 42)
    if size != 32 or not count or phoff + size * count > len(data):
        raise ValueError("Invalid ELF program headers")
    segments = []
    for index in range(count):
        kind, offset, virtual, _, filesz, memsz, flags, _ = struct.unpack_from("<8I", data, phoff + size * index)
        if kind != 1:
            continue
        if filesz > memsz or offset + filesz > len(data):
            raise ValueError("Invalid ELF load segment")
        segments.append((offset, virtual, filesz, flags))

    def file_offset(address: int, length: int) -> int:
        matches = [offset + address - virtual for offset, virtual, filesz, flags in segments
                   if virtual <= address and address + length <= virtual + filesz and flags & 1]
        if len(matches) != 1:
            raise ValueError(f"{address:#x} must map to exactly one executable ELF segment")
        return matches[0]

    site = file_offset(ResidentLoader.SIGNATURE_START, 44)
    original = struct.pack("<11I", *ResidentLoader.SIGNATURE)
    if data[site:site + len(original)] != original:
        raise ValueError("Resident loader signature differs from clean SCUS-97623")
    routine = find_routine_space(data)
    result = bytearray(data)
    result[site:site + len(original)] = site_code(routine)
    start = file_offset(routine, ROUTINE_SIZE)
    result[start:start + ROUTINE_SIZE] = routine_code(routine)
    code = landing_code()
    landing = find_routine_space(result, len(code))
    install_ship_landing(result, file_offset, landing, code)
    return bytes(result), routine
