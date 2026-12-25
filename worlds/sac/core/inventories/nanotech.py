from worlds.sac.constants import (
    SACOperatives,
    nanotech_levels,
    nanotech_location_name,
    ratchet_nanotech_levels,
    ratchet_nanotech_location_name,
)
from worlds.sac.core.nanotech import read_nanotech
from worlds.sac.iso_patcher.layouts import NativeLayout

_LEVELS = {
    SACOperatives.CLANK: (nanotech_levels, nanotech_location_name),
    SACOperatives.RATCHET: (ratchet_nanotech_levels, ratchet_nanotech_location_name),
}


class NanotechInventory:
    """Nanotech Level locations reached by each enabled operative's saved XP."""

    def __init__(self, pine):
        self.pine = pine
        self.operatives: frozenset[str] = frozenset()
        self.native = None
        self.save_pointer = None

    def configure(self, clank: bool, ratchet: bool) -> None:
        self.operatives = frozenset(operative for operative, enabled in (
            (SACOperatives.CLANK, clank), (SACOperatives.RATCHET, ratchet)) if enabled)

    def bind(self, native: NativeLayout | None, save_pointer: int | None) -> None:
        self.native, self.save_pointer = native, save_pointer

    def check(self, ng_plus: int) -> tuple[str, ...]:
        if self.native is None:
            return ()
        result = []
        for operative in self.operatives:
            try:
                data = read_nanotech(self.pine, self.native, self.save_pointer, operative)
            except ValueError:
                continue  # still loading
            levels, name = _LEVELS[operative]
            result.extend(name(level) for level in levels(ng_plus) if level <= data["xp_nanotech"])
        return tuple(result)
