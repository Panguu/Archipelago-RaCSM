from worlds.sac.constants import WEAPONS, Gadget
from worlds.sac.core.iso_helpers import gameplay_read

LEVELLED = tuple(weapon for weapon in WEAPONS if weapon.levelled)


class WeaponLevelInventory:
    """Weapon Level locations reached by each owned weapon's native level."""

    def __init__(self, pine):
        self.pine = pine
        self.module: int | None = None
        self.base: int | None = None

    def bind(self, module: int, base: int | None) -> None:
        """`base` is the level's rebased gadget list."""
        self.module, self.base = module, base

    def check(self, mode: int, ng_plus: int) -> tuple[str, ...]:
        if not mode or self.base is None:
            return ()
        reads = [(4, self.base + weapon.slot * Gadget.STRIDE + offset)
                 for weapon in LEVELLED for offset in (Gadget.OWNED, Gadget.LEVEL)]
        values = gameplay_read(self.pine, self.module, reads)
        if values is None:
            return ()
        return tuple(weapon.level_location(target)
                     for weapon, owned, level in zip(LEVELLED, values[::2], values[1::2], strict=True) if owned
                     for target in weapon.checked_levels(mode, ng_plus) if level + 1 >= target)
