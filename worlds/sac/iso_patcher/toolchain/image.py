import struct


class ModuleImage:
    """A module's bytes as relocated at `base`, read by game address."""

    def __init__(self, base: int, loaded: bytes):
        self.base, self.loaded = base, loaded

    def read(self, address: int, size: int) -> bytes:
        offset = address - self.base
        if size < 0 or offset < 0 or offset + size > len(self.loaded):
            raise ValueError(f"Read outside module: {address:#x}, size {size}")
        return self.loaded[offset:offset + size]

    def word(self, address: int) -> int:
        return struct.unpack("<I", self.read(address, 4))[0]
