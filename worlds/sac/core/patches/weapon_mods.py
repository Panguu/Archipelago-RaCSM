from worlds.sac.constants import (
    EE_END,
    EE_START,
    MOD_WEAPON,
    WEAPON_MODS,
    Gadget,
    GameState,
    enabled_challenge_mods,
    enabled_mods,
)
from worlds.sac.iso_patcher.layouts import WeaponModsLayout


class WeaponMods:
    """Keeps each weapon's installed mods to exactly the ones AP has sent, however the game installed them."""

    def __init__(self, pine):
        self.pine = pine
        self.active: frozenset[str] | None = None
        self.received: frozenset[str] = frozenset()
        self.module: int | None = None
        self.layout: WeaponModsLayout | None = None
        self.validated = False

    def configure(self, operatives, ng_plus: int, mod_ids) -> None:
        """Choose the seed's mods: vendor mods that are locations, and challenge rewards for active operatives."""
        mod_ids = frozenset(mod_ids)
        vendor = (mod for mod in enabled_mods(operatives, ng_plus) if mod.mod_id in mod_ids)
        self.active = frozenset(mod.name for mod in (*vendor, *enabled_challenge_mods(operatives)))

    def bind(self, module: int, layout: WeaponModsLayout) -> None:
        """Use a rebased layout for the level that just loaded."""
        self.module, self.layout, self.validated = module, layout, False

    def sync(self) -> None:
        if self.active is None or self.layout is None:
            return
        bases = [self.layout.base + MOD_WEAPON[mod.name].slot * Gadget.STRIDE for mod in WEAPON_MODS]
        definitions = [] if self.validated else [
            address for mod, base in zip(WEAPON_MODS, bases, strict=True)
            for address in (self.layout.mod_list + mod.mod_id * 4, base + Gadget.MOD_DEFINITIONS + mod.slot * 4)
        ]
        owned = [base + Gadget.MOD_OWNED + mod.slot for mod, base in zip(WEAPON_MODS, bases, strict=True)]
        values = self.pine.batch_read([
            *((4, address) for address in (GameState.CURRENT_MODULE, GameState.REQUESTED_MODULE, GameState.STATE)),
            *((4, address) for address in definitions),
            *((1, address) for address in owned),
        ])
        (module, requested, state), values = values[:3], values[3:]
        found, current = values[:len(definitions)], values[len(definitions):]
        if module != self.module or requested != GameState.NO_PENDING_LOAD or state != GameState.GAMEPLAY:
            return
        if not self.validated:
            for mod, definition, slot in zip(WEAPON_MODS, found[::2], found[1::2], strict=True):
                if not EE_START <= definition < EE_END or slot != definition:
                    raise RuntimeError(f"Native mod catalog changed: {mod.name}")
            self.validated = True
        writes = [(address, desired) for mod, address, value in zip(WEAPON_MODS, owned, current, strict=True)
                  if value != (desired := int(mod.name in self.active and mod.name in self.received))]
        if writes:
            self.pine.batch_write_int8(writes)
