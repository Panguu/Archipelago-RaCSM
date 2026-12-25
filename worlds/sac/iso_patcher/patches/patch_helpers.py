"""Checks against the retail code, trampolines and free-space handling shared by the patch builders."""
import hashlib

from worlds.sac.iso_patcher.toolchain import mips as m
from worlds.sac.iso_patcher.toolchain.asm import Patch, jump, packed, words
from worlds.sac.iso_patcher.toolchain.image import ModuleImage


def expect(image: ModuleImage, address: int, instructions, label: str) -> None:
    if image.read(address, len(instructions) * 4) != packed(instructions):
        raise RuntimeError(f"{label} layout changed at {address:#x}")


def masked_digest(code: bytes, low_halves=()) -> str:
    """SHA-256 of retail code with JAL targets, and the low halves at the given byte offsets, zeroed.

    Those are the parts relocation changes, so the digest is the same at any load address.
    """
    normalized = words(code)
    for index, word in enumerate(normalized):
        if word >> 26 == 3:
            normalized[index] = 0x0C000000
        elif index * 4 in low_halves:
            normalized[index] &= 0xFFFF0000
    return hashlib.sha256(packed(normalized)).hexdigest()


def resume(displaced: bytes, site: int) -> bytes:
    """Run the instructions a hook at `site` overwrote, then carry on after them."""
    return displaced + packed([jump(site + len(displaced)), m.NOP])


def free_blocks(ranges, patches):
    occupied = sorted((p.address, p.address + len(p.replacement)) for p in patches)
    blocks = []
    for start, end in ranges:
        cursor = (start + 3) & ~3
        for low, high in occupied:
            if high <= cursor or low >= end:
                continue
            if low > cursor:
                blocks.append((cursor, min(low, end)))
            cursor = max(cursor, (high + 3) & ~3)
            if cursor >= end:
                break
        if cursor < end:
            blocks.append((cursor, end))
    return blocks


class Storage:
    """Retail code that's been checked, and the parts of it free for new code."""

    def __init__(self):
        self.patches: list[Patch] = []
        self.free: list[tuple[int, int]] = []
        self.known: list[tuple[int, bytes]] = []

    def claim(self, address: int, original: bytes, free_from: int | None = None) -> None:
        """Record checked bytes at `address`. From `free_from` to their end they're free for new code."""
        self.known.append((address, original))
        if free_from is not None:
            self.free.append((free_from, address + len(original)))

    def reserve(self, address: int, code: bytes) -> int:
        """Overwrite checked bytes at `address` with `code`."""
        start, data = next(((start, data) for start, data in self.known
                            if start <= address and address + len(code) <= start + len(data)), (None, None))
        if start is None:
            raise RuntimeError(f"Storage at {address:#x} wasn't checked")
        self.patches.append(Patch(address, data[address - start:address - start + len(code)], code))
        return address

    def allocate(self, code: bytes) -> int:
        """Put `code` in the smallest free block that fits, keeping the big blocks free."""
        if not code:
            raise ValueError("Allocation must have a positive size")
        candidates = [(end - start, start) for start, end in free_blocks(self.free, self.patches)
                      if end - start >= len(code)]
        if not candidates:
            raise RuntimeError("Code exceeds the checked free storage")
        return self.reserve(min(candidates)[1], code)

    def replace(self, address: int, code: bytes) -> None:
        """Swap the code reserved at `address` for `code` of the same size."""
        index = next(i for i, patch in enumerate(self.patches) if patch.address == address)
        if len(code) != len(self.patches[index].replacement):
            raise ValueError("Replacement code must keep its size")
        self.patches[index] = Patch(address, self.patches[index].original, code)
