import struct

from worlds.sac.constants import WRENCH
from worlds.sac.core.iso_helpers import gameplay_read
from worlds.sac.iso_patcher.layouts import WrenchLayout

WRENCH_MODS = tuple(power.name for power in WRENCH.powers)


class WrenchProgression:
    """Ratchet's wrench input runs the ISO's masked clones until AP sends the wrench."""

    def __init__(self, pine):
        self.pine = pine
        self.enabled = False
        self.has_wrench = False
        self.mods = frozenset()
        self.module: int | None = None
        self.layout: WrenchLayout | None = None

    @property
    def unlocked(self):
        return not self.enabled or self.has_wrench

    def receive(self, names):
        """Progressive copies unlock the wrench then each mod in order; the separate items unlock their own."""
        copies = list(names).count(WRENCH.progressive)
        self.has_wrench = copies > 0 or WRENCH.name in names
        self.mods = frozenset({*WRENCH_MODS[:max(0, copies - 1)], *(mod for mod in WRENCH_MODS if mod in names)})

    def entitlements(self):
        """Ownership by weapon slot, for the level's entitlement table."""
        return {power.slot: power.name in self.mods for power in WRENCH.powers} if self.enabled else {}

    def bind(self, module: int, layout: WrenchLayout | None) -> None:
        """Only Ratchet's levels have a layout."""
        self.module, self.layout = module, layout

    def config_blocks(self):
        """Writes for the startup barrier, before the level runs."""
        if self.layout is None:
            return []
        return [(self.layout.ownership_address, struct.pack("<I", int(self.unlocked)))]

    def _owns(self, power):
        # Power 0 is the plain wrench; 1-4 are the mods.
        return not self.enabled or power == 0 or (power <= len(WRENCH_MODS) and WRENCH_MODS[power - 1] in self.mods)

    def sync(self):
        if self.layout is None:
            return
        values = gameplay_read(self.pine, self.module,
                               [(4, self.layout.ownership_address), (4, self.layout.power_address)])
        if values is None:
            return
        ownership, power = values
        writes = []
        if ownership != int(self.unlocked):
            writes.append((self.layout.ownership_address, int(self.unlocked)))
        if not self._owns(power):
            writes.append((self.layout.power_address, 0))
        if writes:
            self.pine.batch_write_int32(writes)
