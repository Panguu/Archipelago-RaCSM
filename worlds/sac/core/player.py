import math
import struct

from worlds.sac.constants import Player, ee_pointer
from worlds.sac.constants.deathlink import CLANK_DEATHS, DeathCause
from worlds.sac.iso_patcher.layouts import NativeLayout


class ActivePlayer:
    """The current operative, through the native player pointer the ISO build found for the level."""

    def __init__(self, pine):
        self.pine = pine
        self.pointer_address = None
        self.state_kind = None
        self.state_offset = None
        self.state_vtables = frozenset()
        self.death_vtables = {}

    def bind(self, native: NativeLayout | None, *, detect_deaths=True) -> None:
        self.pointer_address = None if native is None else native.player_pointer
        states = native.death_states if native is not None and detect_deaths else None
        if states is None:
            self.state_kind = self.state_offset = None
            self.state_vtables, self.death_vtables = frozenset(), {}
            return
        self.state_kind, self.state_offset, self.state_vtables = states.kind, states.offset, states.states
        self.death_vtables = {address: CLANK_DEATHS[name] for name, address in states.deaths.items()}

    def death_state_sample(self):
        """Return (player, death cause or None), without consulting health."""
        if self.pointer_address is None or self.state_offset is None:
            return None
        player = self.pine.read_int32(self.pointer_address)
        if not ee_pointer(player, self.state_offset + 4):
            return None
        if self.state_kind == "Ratchet":
            state = struct.unpack("<h", self.pine.read_bytes(player + self.state_offset, 2))[0]
            if not 0 <= state < 0x4D:
                return None
            # Ratchet's death states aren't mapped to individual causes yet.
            return player, DeathCause.DIED if 0x22 <= state <= 0x2C else None
        state = self.pine.read_int32(player + self.state_offset)
        if not ee_pointer(state, 12):
            return None
        vtable = self.pine.read_int32(state + 8)
        if vtable not in self.state_vtables:
            return None
        return player, self.death_vtables.get(vtable)

    def _health(self):
        if self.pointer_address is None:
            return None
        player = self.pine.read_int32(self.pointer_address)
        if not ee_pointer(player, Player.MAX_HEALTH + 4):
            return None
        health, maximum = struct.unpack("<2f", self.pine.read_bytes(player + Player.HEALTH, 8))
        if not math.isfinite(health) or not math.isfinite(maximum) or maximum <= 0:
            return None
        return player, health, maximum

    def health_sample(self):
        sample = self._health()
        return None if sample is None else sample[:2]

    def kill(self):
        sample = self.health_sample()
        if sample is None or sample[1] <= 0:
            return False
        self.pine.write_int32(sample[0] + Player.HEALTH, 0)
        return True

    def damage(self, percent):
        """Take `percent` of max health, never going below 1. False if there's no player yet."""
        sample = self._health()
        if sample is None:
            return False
        player, health, maximum = sample
        if health > 1:
            self.pine.write_float(player + Player.HEALTH, max(1.0, health - maximum * percent / 100))
        return True

    def lower_health(self, value):
        """False if there's no player yet."""
        sample = self.health_sample()
        if sample is None:
            return False
        if sample[1] > value:
            self.pine.write_float(sample[0] + Player.HEALTH, value)
        return True

    def current_player(self):
        if self.pointer_address is None:
            return None
        player = self.pine.read_int32(self.pointer_address)
        return player if ee_pointer(player, Player.WEAPON + 4) else None
