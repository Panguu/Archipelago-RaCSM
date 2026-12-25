import struct
from collections import Counter

from worlds.sac.constants import PROGRESSIVE_CHALLENGE_MODE, WEAPONS_BY_PROGRESSIVE, Gadget, GameState, Save, ee_pointer
from worlds.sac.constants.options import (
    BoltMultiplierOptions,
    NanotechMultiplierOptions,
    ProgressiveWeaponsOptions,
    WeaponExpMultiplierOptions,
    WeaponLevelChecksOptions,
)
from worlds.sac.core.iso_helpers import GAME_STATE
from worlds.sac.iso_patcher.layouts import ProgressionLayout

UNCAPPED = 255
TITAN_LEVEL = 4
LEVELLED = tuple(WEAPONS_BY_PROGRESSIVE.values())
TITANS = tuple(weapon for weapon in LEVELLED if weapon.can_titan)


class Progression:
    """Weapon levels, challenge mode and the XP and bolt multipliers the ISO's routines read."""

    def __init__(self, pine):
        self.pine = pine
        self.enabled = False
        self.manual = False
        self.check_mode = WeaponLevelChecksOptions.OFF
        self.nanotech_checks_enabled = False
        self.ratchet_nanotech_checks_enabled = False
        self.ng_plus = 0
        self.max_challenge_mode = 0
        self.progressive_challenge_mode = False
        self.weapon_xp = self.health_xp = self.bolts = 1
        self.levels: dict[int, int] = {}
        self.module: int | None = None
        self.layout: ProgressionLayout | None = None

    def configure(self, data):
        mode = int(data.get("progressive_weapons", ProgressiveWeaponsOptions.OFF))
        if mode not in (ProgressiveWeaponsOptions.OFF, ProgressiveWeaponsOptions.MANUAL,
                        ProgressiveWeaponsOptions.AUTOMATIC):
            raise ValueError("progressive_weapons must be off, manual, or automatic")
        self.enabled = mode != ProgressiveWeaponsOptions.OFF
        self.manual = mode == ProgressiveWeaponsOptions.MANUAL
        self.check_mode = int(data.get("weapon_level_checks", WeaponLevelChecksOptions.OFF))
        if self.check_mode not in range(WeaponLevelChecksOptions.OFF, WeaponLevelChecksOptions.ALL + 1):
            raise ValueError("weapon_level_checks must be between 0 and 4")
        self.nanotech_checks_enabled = bool(data.get("clank_nanotech_checks", False))
        self.ratchet_nanotech_checks_enabled = bool(data.get("ratchet_nanotech_checks", False))
        self.max_challenge_mode = int(data.get("ng_plus", 0))
        if self.max_challenge_mode not in (0, 1, 2):
            raise ValueError("ng_plus must be between 0 and 2")
        self.progressive_challenge_mode = bool(data.get("progressive_challenge_mode", False))
        self.ng_plus = 0 if self.progressive_challenge_mode else self.max_challenge_mode
        for attr, key, bounds in (("weapon_xp", "weapon_exp_multiplier", WeaponExpMultiplierOptions),
                                  ("health_xp", "nanotech_multiplier", NanotechMultiplierOptions),
                                  ("bolts", "bolt_multiplier", BoltMultiplierOptions)):
            value = int(data.get(key, 1))
            if not bounds.RANGE_START <= value <= bounds.RANGE_END:
                raise ValueError(f"{key} must be between {bounds.RANGE_START} and {bounds.RANGE_END}")
            setattr(self, attr, value)

    def receive(self, names):
        counts = Counter(names)
        if self.progressive_challenge_mode:
            self.ng_plus = min(counts[PROGRESSIVE_CHALLENGE_MODE], self.max_challenge_mode)
        self.levels = {weapon.slot: weapon.level(counts[name], self.ng_plus)
                       for name, weapon in WEAPONS_BY_PROGRESSIVE.items()} if self.enabled else {}

    def ownership(self):
        """Ownership by weapon slot, for the level's entitlement table."""
        return {slot: level > 0 for slot, level in self.levels.items()}

    def bind(self, module: int, layout: ProgressionLayout | None) -> None:
        self.module, self.layout = module, layout

    def caps(self) -> bytes:
        """The highest native level each weapon's XP may reach: the AP level in manual mode, else none or all."""
        default = 0 if self.enabled else UNCAPPED
        return bytes(self.levels.get(slot, 0) if self.manual else default for slot in range(Gadget.COUNT))

    def config_blocks(self):
        """Writes for the startup barrier, before the level runs."""
        layout = self.layout
        if layout is None:
            return []
        blocks = [(layout.config_address, self._config())]
        if layout.cap_address is not None:
            blocks.append((layout.cap_address, self.caps()))
        if layout.pickup_challenge_address is not None:
            blocks.append((layout.pickup_challenge_address, struct.pack("<I", self.ng_plus)))
        return blocks

    def _bridged(self):
        # XP can't take a weapon past V4; normally the vendor sells V5. Vendor
        # purchases are checks here, so bump owned V4 titan weapons to V5.
        if not self.ng_plus or (self.enabled and not self.manual):
            return ()
        return tuple(weapon.slot for weapon in TITANS if not self.manual or self.levels.get(weapon.slot, 0) >= 5)

    def _level_writes(self, level, xp, target):
        """Hold a weapon at its AP level: a ceiling in manual mode, the exact level in automatic."""
        writes = []
        if self.manual:
            if level > target:
                writes.append((Gadget.LEVEL, target))
            if level >= target and xp:
                writes.append((Gadget.XP, 0))
        elif self.enabled or level < target:
            if level != target:
                writes.append((Gadget.LEVEL, target))
            if xp:
                writes.append((Gadget.XP, 0))
        return writes

    def _config(self):
        return struct.pack("<3I", self.weapon_xp, self.health_xp, self.bolts)

    def sync(self):
        """Match the save's challenge level, the weapon levels and the ISO's config to AP, in gameplay only."""
        layout = self.layout
        if layout is None:
            return
        bridged = self._bridged()

        def at(slot, offset):
            return layout.base + slot * Gadget.STRIDE + offset

        words = [layout.save_pointer_address]
        if layout.pickup_challenge_address is not None:
            words.append(layout.pickup_challenge_address)
        words += [at(slot, offset) for slot in bridged for offset in (Gadget.OWNED, Gadget.LEVEL)]
        words += [at(slot, offset) for slot in self.levels for offset in (Gadget.LEVEL, Gadget.XP)]
        blocks = {layout.config_address: self._config()}
        if layout.cap_address is not None:
            blocks[layout.cap_address] = self.caps()
        values = self.pine.read_blocks([*((address, 4) for _, address in GAME_STATE),
                                         *((address, 4) for address in words),
                                         *((address, len(data)) for address, data in blocks.items())])
        state, found, native = (values[:len(GAME_STATE)], values[len(GAME_STATE):len(GAME_STATE) + len(words)],
                                values[len(GAME_STATE) + len(words):])
        if tuple(int.from_bytes(data, "little") for data in state) != (
                self.module, GameState.NO_PENDING_LOAD, GameState.GAMEPLAY):
            return
        current = dict(zip(words, (int.from_bytes(data, "little") for data in found), strict=True))
        save = current[layout.save_pointer_address]
        if save == 0:
            return  # not initialised yet
        if not ee_pointer(save, Save.CHALLENGE_LEVEL + 4):
            raise RuntimeError(f"Invalid native save pointer at 0x{layout.save_pointer_address:08X}: 0x{save:08X}")
        current[save + Save.CHALLENGE_LEVEL] = self.pine.read_int32(save + Save.CHALLENGE_LEVEL)
        writes = [(address, self.ng_plus) for address in (save + Save.CHALLENGE_LEVEL, layout.pickup_challenge_address)
                  if address is not None and current[address] != self.ng_plus]
        for slot in bridged:
            if current[at(slot, Gadget.OWNED)] and current[at(slot, Gadget.LEVEL)] == TITAN_LEVEL - 1:
                writes.extend(((at(slot, Gadget.LEVEL), TITAN_LEVEL), (at(slot, Gadget.XP), 0)))
        for slot, level in self.levels.items():
            writes.extend((at(slot, offset), value) for offset, value in self._level_writes(
                current[at(slot, Gadget.LEVEL)], current[at(slot, Gadget.XP)], max(0, level - 1)))
        changed = [(address, data) for (address, data), now in zip(blocks.items(), native, strict=True) if now != data]
        writes = [*changed, *((address, value.to_bytes(4, "little")) for address, value in writes)]
        if writes:
            for address, data in writes:
                self.pine.write_bytes(address, data)
