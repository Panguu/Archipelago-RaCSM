import struct

from worlds.sac.constants import KEYCARD_ITEMS
from worlds.sac.core.iso_helpers import gameplay_read
from worlds.sac.iso_patcher.layouts import KeycardHuntLayout
from worlds.sac.iso_patcher.patches.keycard_hunt import TREEHOUSE_MODULE


class KeycardHunt:
    """The Treehouse door reads the keycards AP has sent from the ISO's table instead of the save flags."""

    def __init__(self, pine):
        self.pine = pine
        self.enabled = False
        self.mask = 0
        self.layout: KeycardHuntLayout | None = None

    def receive(self, names):
        self.mask = sum(1 << bit for name, bit in KEYCARD_ITEMS.items() if name in names)

    def bind(self, layout: KeycardHuntLayout | None) -> None:
        self.layout = layout

    def _config(self):
        return ((self.layout.table, self.mask), (self.layout.enable_address, int(self.enabled)))

    def config_blocks(self):
        """Writes for the startup barrier, before the level runs."""
        if self.layout is None:
            return []
        return [(address, struct.pack("<I", value)) for address, value in self._config()]

    def sync(self):
        if self.layout is None:
            return
        config = self._config()
        current = gameplay_read(self.pine, TREEHOUSE_MODULE, [(4, address) for address, _ in config])
        if current is None:
            return
        writes = [(address, value) for (address, value), found in zip(config, current, strict=True) if found != value]
        if writes:
            self.pine.batch_write_int32(writes)
