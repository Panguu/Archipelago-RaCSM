from dataclasses import dataclass, field

from worlds.sac.constants import Gadget
from worlds.sac.iso_patcher.toolchain import mips as m
from worlds.sac.iso_patcher.toolchain.asm import Patch, jump, packed
from worlds.sac.iso_patcher.toolchain.image import ModuleImage
from worlds.sac.iso_patcher.toolchain.module_arena import ModuleArena


@dataclass
class LevelPlan:
    """One level module being patched: what the builders read, and the edits and tables they add."""
    image: ModuleImage
    symbols: dict[str, int]
    module: int
    vendor: bool
    arena: ModuleArena
    patches: list[Patch] = field(default_factory=list)
    tables: dict[str, int] = field(default_factory=dict)
    locations: dict[str, dict[int, str]] = field(default_factory=dict)
    # Code only the vendor's offer builder calls; the AP catalog replaces those calls and reuses the space.
    catalog_only_ranges: list[tuple[int, int]] = field(default_factory=list)
    marker_address: int | None = None
    entitlement_table: int | None = None
    gadget_base: int | None = None
    omni_address: int | None = None

    def overlaps(self, address: int, size: int) -> bool:
        return any(address < patch.address + len(patch.replacement) and patch.address < address + size
                   for patch in self.patches)

    def capture(self, edits) -> list[Patch]:
        """Patches for (address, replacement) edits, with the original bytes from the module."""
        return [Patch(address, self.image.read(address, len(replacement)), replacement)
                for address, replacement in edits]


def _check_range(name, value, size, aligned=True):
    if type(value) is not int or not 0x100000 <= value <= 0x2000000 - size or (aligned and value % 4):
        raise ValueError(f"Invalid {name} address")


def flag_routine(*, table: int, fallback: int, record: bool) -> bytes:
    """A gadget getter (record=False) or setter (record=True) for slots below 40, backed by `table`.

    A table byte of 0 falls back to the native routine; otherwise the getter returns byte - 1 and the setter
    stores 2 (checked).
    """
    _check_range("table", table, Gadget.COUNT, aligned=False)
    _check_range("fallback", fallback, 4)
    asm = m.Assembler(m.sltiu(m.V0, m.A0, Gadget.COUNT))
    asm.branch(m.beq(m.V0, m.ZERO, 0), "native", delay=0)
    asm.emit(*m.li32(m.T0, table), m.addu(m.T0, m.T0, m.A0), m.lbu(m.V0, 0, m.T0))
    asm.branch(m.beq(m.V0, m.ZERO, 0), "native", delay=0)
    asm.emit(*([m.addiu(m.V0, m.ZERO, 2), m.sb(m.V0, 0, m.T0), m.jr(m.RA), 0] if record
               else [m.addiu(m.V0, m.V0, -1), m.jr(m.RA), 0]))
    asm.label("native")
    asm.emit(jump(fallback), 0)
    return asm.code()


def entitlement_routine(*, table: int, gadget_base: int, fallback: int) -> bytes:
    """Copy AP ownership from `table` into the gadget list, then continue into the game's object init."""
    _check_range("entitlement table", table, Gadget.COUNT + 1, aligned=False)
    _check_range("gadget list", gadget_base, Gadget.COUNT * Gadget.STRIDE)
    _check_range("object init", fallback, 4)
    owned = gadget_base + Gadget.OWNED
    return packed([
        *m.li32(m.T0, table),
        *m.li32(m.T1, owned),
        m.addiu(m.T2, m.T0, 0x28),
        m.lbu(m.T3, 0, m.T0),
        m.beq(m.T3, m.ZERO, 2), m.addiu(m.T3, m.T3, -1),  # unmanaged slots skip the store
        m.sw(m.T3, 0, m.T1),
        m.addiu(m.T0, m.T0, 1),
        m.bne(m.T0, m.T2, -6), m.addiu(m.T1, m.T1, Gadget.STRIDE),
        m.lbu(m.T3, 0, m.T0), m.addiu(m.T3, m.T3, 1), m.sb(m.T3, 0, m.T0),  # invocation counter
        jump(fallback), 0,
    ])
