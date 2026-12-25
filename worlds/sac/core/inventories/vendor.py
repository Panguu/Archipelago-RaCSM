import struct
from typing import NamedTuple

from worlds.sac.constants import PauseScreen, VendorRow, ee_pointer
from worlds.sac.iso_patcher.layouts import NativeLayout
from worlds.sac.pypine import Pine


class VendorItem(NamedTuple):
    index: int
    node_type: int
    icon: int
    weapon_id: int
    mod_id: int


class VendorState:
    """The open weapon vendor's rows. Purchases are reported by the ISO's vendor hook table."""

    _FIELDS = (VendorRow.ACTIVE, VendorRow.ICON, VendorRow.NODE_TYPE, VendorRow.WEAPON_ID, VendorRow.MOD_ID)

    def __init__(self, pine: Pine) -> None:
        self.pine = pine
        self.screen_address: int | None = None
        self.header_address: int | None = None

    def bind(self, native: NativeLayout | None, *, enabled: bool) -> None:
        """Unbound outside levels whose shop AP manages."""
        self.screen_address = native.pause_screen if native is not None else None
        self.header_address = native.vendor_header if native is not None and enabled else None

    @property
    def state(self) -> int:
        """The pause screen; 0 when unbound."""
        return 0 if self.screen_address is None else self.pine.read_int32(self.screen_address)

    @property
    def active(self) -> bool:
        return self.header_address is not None and self.state in PauseScreen.VENDORS

    def header(self) -> tuple[int, int, int] | None:
        """(row pointer, row count, selected row) of the open vendor, or None."""
        if not self.active:
            return None
        pointer, count, _columns, selected = struct.unpack("<4I", self.pine.read_bytes(self.header_address, 16))
        if count == 0:
            return pointer, count, selected
        if not (0 < count <= VendorRow.MAX_COUNT and selected < count
                and ee_pointer(pointer, count * VendorRow.STRIDE)):
            return None
        return pointer, count, selected

    def read_items(self) -> list[VendorItem]:
        """The populated rows while the vendor is open."""
        header = self.header()
        if header is None or not header[1]:
            return []
        pointer, count, _selected = header
        n = len(self._FIELDS)
        values = self.pine.batch_read_int32([pointer + i * VendorRow.STRIDE + field
                                             for i in range(count) for field in self._FIELDS])
        items: list[VendorItem] = []
        for i in range(count):
            active, icon, node_type, weapon_id, mod_id = values[i * n:(i + 1) * n]
            if not active:
                break
            items.append(VendorItem(i, node_type, icon, weapon_id, mod_id))
        return items
