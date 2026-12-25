from dataclasses import dataclass
from typing import NamedTuple


@dataclass(frozen=True)
class Case:
    name: str
    case_id: int
    planet: str
    operative: str


class EventFlag(NamedTuple):
    """A completion flag: set when the byte at `address` has any of `mask`'s bits."""
    address: int
    mask: int

    def is_set(self, value: int) -> bool:
        return bool(value & self.mask)


class GlobalFlag(NamedTuple):
    """A flag in the save's global flag array: set when the byte at `index` has any of `mask`'s bits."""
    index: int
    mask: int

    @classmethod
    def module_nibble(cls, base: int, module: int, bit: int) -> "GlobalFlag":
        """Bit `bit` of a one-based module's nibble in a packed per-module array starting at `base`."""
        return cls(base + (module - 1) // 2, 1 << (((module - 1) & 1) * 4 + bit))

    def is_set(self, value: int) -> bool:
        return bool(value & self.mask)
