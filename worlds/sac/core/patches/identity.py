"""PCSX2 reports the boot ELF's CRC (an XOR of its 32-bit words), not a checksum
of the ISO, so loaded code is checked as well to catch stale savestates.
"""
import dataclasses
import struct
from collections.abc import Iterator

from worlds.sac.constants import GAME_ID
from worlds.sac.iso_patcher.layouts import Code, LevelLayout


class WrongPatchedGame(RuntimeError):
    pass


def read_pcsx2_crc(pine) -> str:
    """Ask PCSX2 for the boot ELF's CRC over the existing PINE connection."""
    response = pine._send_request(struct.pack("<IB", 5, 0x0D))
    if (len(response) != 18 or struct.unpack_from("<I", response)[0] != len(response)
            or response[4] != 0 or struct.unpack_from("<I", response, 5)[0] != 9
            or response[-1] != 0):
        raise WrongPatchedGame("PCSX2 returned an invalid game CRC")
    try:
        crc = response[9:-1].decode("ascii").lower()
    except UnicodeDecodeError as exc:
        raise WrongPatchedGame("PCSX2 returned an invalid game CRC") from exc
    if any(c not in "0123456789abcdef" for c in crc):
        raise WrongPatchedGame("PCSX2 returned an invalid game CRC")
    return crc


def _differs(pine, code: tuple[Code, ...]) -> bool:
    found = pine.read_blocks([(block.address, len(block.data)) for block in code])
    return any(data != block.data for data, block in zip(found, code, strict=True))


@dataclasses.dataclass(frozen=True)
class PatchedGameGuard:
    build_id: str
    elf_crc: str
    resident: tuple[Code, ...]

    def verify(self, pine) -> None:
        """Check PCSX2 is running this patched build. Run before any write, and
        again after a reset or savestate load."""
        if pine.get_game_id() != GAME_ID:
            raise WrongPatchedGame("PCSX2 is not running Secret Agent Clank (USA)")
        if read_pcsx2_crc(pine) != self.elf_crc:
            raise WrongPatchedGame(f"Load the Archipelago ISO for build {self.build_id}; disc identity differs")
        if _differs(pine, self.resident):
            raise WrongPatchedGame("Loaded code differs from the patched ISO; cold boot the patched game")
        if pine.get_game_id() != GAME_ID or read_pcsx2_crc(pine) != self.elf_crc:
            raise WrongPatchedGame("PCSX2 changed games during patched-ISO validation")


def layout_code(value) -> Iterator[Code]:
    """Every Code record in a layout."""
    if isinstance(value, Code):
        yield value
    elif dataclasses.is_dataclass(value):
        for field in dataclasses.fields(value):
            yield from layout_code(getattr(value, field.name))
    elif isinstance(value, (tuple, list, frozenset)):
        for item in value:
            yield from layout_code(item)
    elif isinstance(value, dict):
        for item in value.values():
            yield from layout_code(item)


def verify_level(pine, layout: LevelLayout) -> None:
    """Check a rebased level is this build's, with every ISO patch routine intact. Run once per load."""
    identity = Code(layout.identity_address, layout.identity)
    if _differs(pine, (identity,)):
        raise WrongPatchedGame("Loaded level is not this patched build; incompatible ISO or savestate")
    if _differs(pine, tuple(layout_code(layout))):
        raise WrongPatchedGame("Loaded level code differs from the patched ISO; cold boot the patched game")
