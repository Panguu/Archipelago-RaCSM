"""Count the successful End(StealthTakeDown) path per case, not the transient enemy list."""
import struct

from worlds.sac.constants import STEALTH_MAX_PER_CASE, stealth_location_name
from worlds.sac.core.iso_helpers import gameplay_read
from worlds.sac.iso_patcher.layouts import StealthLayout


class StealthState:
    """The ISO counts takedowns in a word the level starts at 0; the server's checks hold the real count.

    Stealth checks are numbered 1 to n per case, so the count already reached is the run of checked ones.
    A lower counter (a reload or savestate) is raised back to it, and a higher one is new checks.
    """

    def __init__(self, pine):
        self.pine = pine
        self.cases: dict[str, int] = {}
        self.counts: dict[str, int] = {}
        self.module: int | None = None
        self.layout: StealthLayout | None = None

    def configure(self, cases):
        """`cases`: slot data's case -> number of stealth checks."""
        if not isinstance(cases, dict) or any(
                type(count) is not int or not 0 <= count <= STEALTH_MAX_PER_CASE for count in cases.values()):
            raise ValueError("Invalid stealth_cases slot data")
        self.cases = dict(cases)
        self.counts = {}

    def sync_from_ap(self, checked: set[str]) -> None:
        for case, total in self.cases.items():
            count = next((n - 1 for n in range(1, total + 1) if stealth_location_name(case, n) not in checked), total)
            self.counts[case] = max(self.counts.get(case, 0), count)

    def bind(self, module: int, layout: StealthLayout | None) -> None:
        self.module = module
        self.layout = layout if layout is not None and layout.case in self.cases else None

    def config_blocks(self):
        """Writes for the startup barrier, before the level runs."""
        if self.layout is None:
            return []
        return [(self.layout.counter, struct.pack("<I", self.counts.get(self.layout.case, 0)))]

    def poll(self):
        if self.layout is None:
            return
        values = gameplay_read(self.pine, self.module, [(4, self.layout.counter)])
        if values is None:
            return
        count, = values
        if not 0 <= count <= STEALTH_MAX_PER_CASE:
            raise RuntimeError("Invalid native stealth count")
        case = self.layout.case
        known = self.counts.get(case, 0)
        if count > known:
            self.counts[case] = count
        elif count < known:
            self.pine.batch_write_int32([(self.layout.counter, known)])

    def checks(self):
        return tuple(stealth_location_name(case, n) for case, total in self.cases.items()
                     for n in range(1, min(total, self.counts.get(case, 0)) + 1))
