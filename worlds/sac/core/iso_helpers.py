"""RAM controls for a verified, rebased level. Create a fresh instance per load.

    iso = IsoHelpers(pine, module, layout)
    shown = iso.draw_multiline_textbox("Received gadget\\nfrom Niall", 240, borders=True)

The box fits the text up to the supplied bounds. Left and top overrides pin
those edges. Otherwise the box stays bottom-centred. Set animate=False to
skip the opening slide. Messages beyond the available lines end in "...".

Pass the worker's TickBatch as `pine`: writes go out with the tick's flush, and each
method reads the game state and what it needs in one request. Times are game frames.
Retry a False result later. The vendor and native one-liner share the text buffer,
so never publish while a menu is open.
"""
import struct
from dataclasses import replace

from worlds.sac.constants import (
    HEARTBEAT_FRAMES,
    MULTI_LINE,
    SINGLE_LINE,
    Gadget,
    GameState,
    SacBackgroundColours,
    SacColours,
)
from worlds.sac.constants.text_box import EFFECT_TAG, EFFECT_TAG_OFFSET, OPENING_OFFSETS, fit_text
from worlds.sac.constants.text_colours import COLOUR_ESCAPE
from worlds.sac.iso_patcher.layouts import LevelLayout

GAME_STATE = ((4, GameState.CURRENT_MODULE), (4, GameState.REQUESTED_MODULE), (4, GameState.STATE))

# Hook table values: the ISO hooks set COLLECTED once the game awards a location.
_UNCHECKED = 1
_COLLECTED = 2
_TITAN_UNCHECKED = 3
_OMNI_SOLVED = 1
# About two seconds of gameplay polls before the client applies an ownership table init never did.
UNINITIALISED_GRACE_POLLS = 20


def _ownership(entitlements: dict[int, bool]) -> bytes:
    """Ownership table bytes: 2 owned, 1 not owned, 0 for slots AP doesn't manage."""
    table = bytearray(Gadget.COUNT)
    for slot, owned in entitlements.items():
        table[slot] = 2 if owned else 1
    return bytes(table)


def gameplay_read(pine, module: int, reads=()) -> list[int] | None:
    """The (size, address) `reads` in one request, or None unless `module` is loaded and in gameplay."""
    current, pending, state, *values = pine.batch_read([*GAME_STATE, *reads])
    if (current, pending, state) != (module, GameState.NO_PENDING_LOAD, GameState.GAMEPLAY):
        return None
    return values


class IsoHelpers:
    def __init__(self, pine, module: int, layout: LevelLayout):
        self.pine = pine
        self.module = module
        self.layout = layout
        self._uninitialised_polls = 0

    def _read(self, reads=()):
        return gameplay_read(self.pine, self.module, reads)

    def renew_heartbeat(self, frames=HEARTBEAT_FRAMES) -> bool:
        """Hold off the ISO's disconnection warning for `frames`; 0 shows it on the next frame."""
        if self._read() is None:
            return False
        self.pine.write_int32(self.layout.connection_warning.heartbeat, frames)
        return True

    def prepare_level(self, entitlements: dict[int, bool], available: set[str] | None = None,
                      checked: set[str] = frozenset()) -> None:
        """Arm the hook tables while the startup barrier holds the level, before anything spawns.

        Every pickup starts unchecked; only the game itself marks one collected. Shop slots start
        collected when already bought, in any level, or outside `available`, as they aren't locations here.
        """
        hooks = self.layout.hooks
        writes = []
        for kind, slots in hooks.locations.items():
            for slot, name in slots.items():
                done = kind != "pickup" and (name in checked or (available is not None and name not in available))
                value = _COLLECTED if done else _TITAN_UNCHECKED if kind == "titan" else _UNCHECKED
                writes.append((1, hooks.tables[kind] + slot, bytes([value])))
        # The level's init routine applies this table, then sets the byte after it.
        table = _ownership(entitlements) + b"\0"
        writes.extend((1, hooks.entitlement_table + i, table[i:i + 1]) for i in range(len(table)))
        self.pine.batch_write(writes)

    def sync_purchases(self, checked: set[str]) -> None:
        """Mark shop slots collected once their location is checked, whichever level or player checked it."""
        hooks = self.layout.hooks
        slots = [hooks.tables[kind] + slot for kind, entries in hooks.locations.items() if kind != "pickup"
                 for slot, name in entries.items() if name in checked]
        values = self._read([(1, address) for address in slots]) if slots else None
        if values is None:
            return
        writes = [(1, address, bytes([_COLLECTED])) for address, value in zip(slots, values, strict=True)
                  if value != _COLLECTED]
        if writes:
            self.pine.batch_write(writes)

    def checked_locations(self, omni_locations: tuple[str, ...] = ()) -> set[str]:
        """Read pickup and shop flags plus one persistent byte per solved lock in this load."""
        hooks = self.layout.hooks
        entries = [(hooks.tables[kind] + slot, _COLLECTED, name) for kind, slots in hooks.locations.items()
                   for slot, name in slots.items()]
        if hooks.omni_address is not None:
            entries.extend((hooks.omni_address + slot, _OMNI_SOLVED, name)
                           for slot, name in enumerate(omni_locations, 1))
        flags = self._read([(1, address) for address, _, _ in entries]) if entries else None
        if flags is None:
            return set()
        return {name for (_, expected, name), flag in zip(entries, flags, strict=True) if flag == expected}

    def sync_items(self, entitlements: dict[int, bool]) -> bool:
        """Match the level's ownership table and live gadget list to what AP has given.

        Checks the live owned words too, as the game can reset them after the init routine ran.
        Returns False until the table is applied; if the init routine never applies it, this does.
        """
        hooks = self.layout.hooks
        desired = _ownership(entitlements)
        managed = [slot for slot in range(Gadget.COUNT) if desired[slot]]
        values = self._read([*((1, hooks.entitlement_table + i) for i in range(Gadget.COUNT + 1)),
                             *((4, self._owned_address(slot)) for slot in managed)])
        if values is None:
            return False
        table, applied, owned = values[:Gadget.COUNT], values[Gadget.COUNT], values[Gadget.COUNT + 1:]
        if not applied:
            self._uninitialised_polls += 1
            if self._uninitialised_polls < UNINITIALISED_GRACE_POLLS:
                return False
        writes = [(1, hooks.entitlement_table + slot, desired[slot:slot + 1])
                  for slot in range(Gadget.COUNT) if desired[slot] != table[slot]]
        if not applied:
            writes.append((1, hooks.entitlement_table + Gadget.COUNT, b"\1"))
        # The init routine's own write: owned = flag - 1, for managed slots only.
        writes += [(4, self._owned_address(slot), struct.pack("<I", desired[slot] - 1))
                   for slot, now in zip(managed, owned, strict=True) if now != desired[slot] - 1]
        if writes:
            self.pine.batch_write(writes)
        return True

    def _owned_address(self, slot: int) -> int:
        return self.layout.hooks.gadget_base + slot * Gadget.STRIDE + Gadget.OWNED

    def mission_completed(self) -> bool:
        """Whether a native-finish case set its completion latch, clearing it so it reports once."""
        travel = self.layout.mission_travel
        if travel is None:
            return False
        values = self._read([(4, travel.completion_mailbox)])
        if values is None or values[0] != 1:
            return False
        self.pine.write_int32(travel.completion_mailbox, 0)
        return True

    def draw_singleline_textbox(self, text, time=20, background=SacBackgroundColours.BLUE, padding=8,
                                *, borders=False, animate=True, replace_within=0, **bounds):
        return self._draw(SINGLE_LINE, text, time, background, padding, borders, animate, replace_within, bounds)

    def draw_multiline_textbox(self, text, time=20, background=SacBackgroundColours.PURPLE, padding=8,
                                *, borders=False, animate=True, replace_within=0, **bounds):
        return self._draw(MULTI_LINE, text, time, background, padding, borders, animate, replace_within, bounds)

    def _draw(self, style, text, time, background, padding, borders, animate, replace_within, bounds):
        """Bounds override left, top, right and bottom in 480 x 272 HUD coordinates.

        With `replace_within`, a box of ours with at most that many frames left has its text
        swapped in place, without the opening slide, so it stays open; otherwise the HUD must be free.
        """
        hud = self.layout.hud
        if hud is None:
            raise RuntimeError("Rebuild the ISO and runtime layout to export HUD addresses")
        if type(time) is not int or not 1 <= time <= 0x7FFFFFFF:
            raise ValueError("Expected a positive frame count")
        raw = text.encode("ascii") if isinstance(text, str) else bytes(text)
        raw = raw.removesuffix(b"\0")
        if not 1 <= len(raw) <= 255 or b"\0" in raw:
            raise ValueError("Expected 1 to 255 bytes of HUD text without embedded NULs")
        if isinstance(background, bytes):
            if len(background) != 2 or background[0] != COLOUR_ESCAPE:
                raise ValueError("Expected a SacColours escape code")
            background = SacColours(background[1])
        reads = [(4, hud.screen), (4, hud.timer), (4, hud.cooldown), (1, hud.window + EFFECT_TAG_OFFSET)]
        if isinstance(background, SacColours):
            # Text escape IDs are one-based. The palette contains packed RGBA words.
            reads.append((4, hud.palette + 4 * (int(background) - 1)))
        values = self._read(reads)
        if values is None:
            return False
        screen, remaining, cooldown, tag = values[:4]
        # The renderer holds cooldown while a prompt covers the AP window.
        replacing = 0 < remaining <= replace_within and hud.opening is not None and tag == EFFECT_TAG
        free = not remaining
        if screen or cooldown or not (free or replacing):
            return False
        if isinstance(background, SacColours):
            background = values[4]
        box, raw = fit_text(replace(style, background=background, padding=padding, **bounds), raw,
                            multiline=style is MULTI_LINE, anchor_left="left" in bounds, anchor_top="top" in bounds)
        window = bytearray(box.window())
        struct.pack_into("<I", window, 0x14, hud.buffer)
        if hud.opening is not None:
            window[EFFECT_TAG_OFFSET] = EFFECT_TAG
        # Publish the timer last so no draw sees a partially configured window.
        writes = []
        for address, data in ((hud.buffer, raw.ljust(256, b"\0")), (hud.window, window)):
            writes.extend((4, address + i, bytes(data[i:i + 4])) for i in range(0, len(data), 4))
        if hud.opening is not None:
            # At 68 HUD units the verified native cap scale is 0x3FE60000.
            scale = (box.bottom - box.top) * 1.796875 / 68 if borders else 0.0
            available = sum(box.bottom + offset <= 272 for offset in OPENING_OFFSETS)
            frames = min(time, available) if animate and not replacing else 0
            state = struct.pack("<IfII", frames, scale, box.top, box.bottom)
            writes.extend((4, hud.opening + i, state[i:i + 4]) for i in range(0, 16, 4))
        elif borders:
            raise RuntimeError("Rebuild the ISO and runtime layout for scaled borders")
        left, right = (0x37D, 0x37F) if borders else (0xFFFFFFFF, 0xFFFFFFFF)
        writes.extend([(4, hud.left, struct.pack("<I", left)), (4, hud.right, struct.pack("<I", right)),
                       (1, hud.blink, b"\0"), (4, hud.timer, struct.pack("<I", time))])
        self.pine.batch_write(writes)
        return True
