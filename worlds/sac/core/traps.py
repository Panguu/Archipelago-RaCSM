import time

from worlds.sac.constants import BOLTS, DEFAULT_TRAP_DURATION, TRAPS_BY_NAME, Cheats, SACTraps, ee_pointer
from worlds.sac.iso_patcher.layouts import NativeLayout

TRAP_BITS = {
    SACTraps.BIG_HEADED: (1 << 1) | (1 << 2),
    SACTraps.MIRRORED_LEVELS: Cheats.MIRRORED_LEVELS,
    SACTraps.BOLT_CONFUSION: 1 << 5,
    SACTraps.WEAPON_SWITCHING: 1 << 6,
    SACTraps.OLD_TIMEY: Cheats.OLD_TIMEY,
    SACTraps.KAPOW: Cheats.KAPOW,
}
ALL_TRAP_BITS = 0
for _bits in TRAP_BITS.values():
    ALL_TRAP_BITS |= _bits
RATCHET_PACK_BIT = 1 << 10


class Traps:
    def __init__(self, pine, clock=time.monotonic):
        self.pine = pine
        self.clock = clock
        self.durations = {}
        self.remaining = {}
        self.held = {}
        self.original = 0
        self.managed = 0
        self.last_tick = None
        self.root_pointer = None
        self.switching_timer = None

    def bind(self, native: NativeLayout | None) -> None:
        self.root_pointer = None if native is None else native.cheat_root_pointer
        self.switching_timer = None if native is None else native.switching_timer
        self.last_tick = None

    def address(self):
        if self.root_pointer is None:
            return None
        root = self.pine.read_int32(self.root_pointer)
        return root + Cheats.BITS if ee_pointer(root, Cheats.BITS + 4) else None

    def activate(self, name):
        address = self.address()
        if address is None:
            return False
        bits = TRAP_BITS[name]
        timer = self.switching_timer if name == SACTraps.WEAPON_SWITCHING else None
        current = self.pine.read_int32(address)
        new_bits = bits & ~self.managed
        original = (self.original & ~new_bits) | (current & new_bits)
        writes = [(address, current | bits)]
        if timer is not None:
            writes.insert(0, (timer, 360))
        self.pine.batch_write_int32(writes)
        self.original = original
        self.managed |= bits
        self.remaining[name] = self.remaining.get(name, 0) + self.durations.get(name, DEFAULT_TRAP_DURATION)
        self.last_tick = self.clock()
        return True

    def hold(self, name):
        """Start or extend a trap that has no cheat bit; the caller applies it while holding() is True."""
        self.held[name] = self.held.get(name, 0) + self.durations.get(name, DEFAULT_TRAP_DURATION)
        self.last_tick = self.clock()

    def holding(self, name) -> bool:
        return name in self.held

    def seconds_left(self, name) -> int:
        return round(self.held.get(name, 0))

    def agency_debt(self):
        """Take the Agency Debt Trap's percent of the player's bolts, rounded down. Returns how many were taken."""
        bolts = self.pine.read_int32(BOLTS)
        debt = bolts * TRAPS_BY_NAME[SACTraps.AGENCY_DEBT].percent // 100
        self.pine.write_int32(BOLTS, bolts - debt)
        return debt

    def grant_ratchet_pack(self):
        """Switch the Ratchet Pack cheat on; the player can still toggle it off."""
        address = self.address()
        if address is None:
            return False
        self.pine.write_int32(address, self.pine.read_int32(address) | RATCHET_PACK_BIT)
        return True

    def restore(self):
        self.held.clear()
        if not self.managed:
            return
        address = self.address()
        if address is None:
            return
        current = self.pine.read_int32(address)
        self.pine.write_int32(address, (current & ~self.managed) | self.original)
        self.remaining.clear()
        self.managed = self.original = 0
        self.last_tick = None

    def reset(self):
        """Switch every trap cheat off and zero their timers, even ones a previous session left on."""
        address = self.address()
        if address is None:
            return False
        self.pine.write_int32(address, self.pine.read_int32(address) & ~ALL_TRAP_BITS)
        self.remaining.clear()
        self.held.clear()
        self.managed = self.original = 0
        self.last_tick = None
        return True

    def tick(self, playing):
        now = self.clock()
        elapsed = min(0.5, max(0, now - self.last_tick)) if self.last_tick is not None and playing else 0
        self.last_tick = now if playing else None
        self.held = {name: seconds - elapsed for name, seconds in self.held.items() if seconds - elapsed > 0}
        if not self.managed:
            return
        address = self.address()
        if address is None:
            return
        remaining = {name: seconds - elapsed for name, seconds in self.remaining.items()}
        active = 0
        for name, seconds in remaining.items():
            if seconds > 0:
                active |= TRAP_BITS[name]
        expired = self.managed & ~active
        current = self.pine.read_int32(address)
        switching = TRAP_BITS[SACTraps.WEAPON_SWITCHING]
        writes = [(address, (current & ~expired) | (self.original & expired) | active)]
        if active & switching and not current & switching:
            writes.insert(0, (self.switching_timer, 360))
        self.pine.batch_write_int32(writes)
        self.remaining = {name: seconds for name, seconds in remaining.items() if seconds > 0}
        self.managed = active
        self.original &= active
