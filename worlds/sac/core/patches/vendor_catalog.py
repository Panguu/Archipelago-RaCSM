from worlds.sac.iso_patcher.layouts import VendorCatalogLayout

HIDDEN = 255


class VendorCatalog:
    """Shows each of the ISO's vendor rows only while the seed allows it, through the row's comparison byte.

    Purchase flags are left alone, so showing a bought row again can't bring its check back.
    """

    def __init__(self, pine):
        self.pine = pine
        self.layout: VendorCatalogLayout | None = None

    def bind(self, layout: VendorCatalogLayout | None) -> None:
        self.layout = layout

    def desired(self, owned_cases, available, challenge_level: int) -> list[tuple[int, int]]:
        """Each row's comparison byte: by location when `available` is known, otherwise by owned case."""
        if available is not None:
            return [(row.address, row.unchecked if row.name in available else HIDDEN)
                    for row in self.layout.location_descriptors]
        return [(row.address, row.unchecked if row.name in owned_cases and (
                    challenge_level > 0 or row.address not in self.layout.challenge_descriptors) else HIDDEN)
                for row in self.layout.case_descriptors]

    def sync(self, owned_cases, available, challenge_level: int) -> None:
        """Safe while the startup barrier holds the level, as well as in gameplay."""
        if self.layout is None:
            return
        desired = self.desired(owned_cases, available, challenge_level)
        current = self.pine.batch_read([(1, address) for address, _ in desired])
        writes = [(address, value) for (address, value), found in zip(desired, current, strict=True) if found != value]
        if writes:
            self.pine.batch_write_int8(writes)
