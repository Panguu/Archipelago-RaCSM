"""PCSX2 reports the boot ELF's CRC (an XOR of its 32-bit words), not a checksum
of the ISO, so the build stamps the executable to give it its own CRC.
"""
import hashlib
import struct

STAMP_MAGIC = b"SACAPISO"


def executable_crc(data: bytes) -> str:
    value = 0
    for (word,) in struct.iter_unpack("<I", data[:len(data) // 4 * 4]):
        value ^= word
    return f"{value:08x}"


def stamp_executable(data: bytes, *, build_id: str, abi: int) -> bytes:
    """Append the build ID after the ELF data, where the game never loads it."""
    if len(data) < 52 or data[:7] != b"\x7fELF\x01\x01\x01":
        raise ValueError("Expected ELF32 executable")
    if type(abi) is not int or not 0 < abi <= 65535 or not build_id:
        raise ValueError("Invalid SAC build identity")
    if STAMP_MAGIC in data[-64:]:
        raise ValueError("Executable already has an SAC build stamp")
    stamp = STAMP_MAGIC + struct.pack("<II", 1, abi) + hashlib.sha256(build_id.encode("utf-8")).digest()
    result = data + bytes((-len(data)) % 4) + stamp
    # Make sure the patched ELF can't have the same CRC as the clean one.
    if executable_crc(result) == executable_crc(data):
        result += struct.pack("<I", 1)
    return result
