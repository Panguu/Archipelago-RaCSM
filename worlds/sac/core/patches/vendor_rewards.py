import struct

from worlds.sac.constants import SacColours, VendorRow, item_colour
from worlds.sac.iso_patcher.layouts import PresentationLayout

from .mailbox import publish, unpublish

AP_ICON_ID = 73
TITLE_SIZE = 88
DESCRIPTION_SIZE = 152


def _text(value, capacity, colour=None):
    clean = "".join(c if 32 <= ord(c) < 127 or c == "\n" else "?" for c in value)
    prefix = colour.code if colour is not None else b""
    suffix = SacColours.WHITE.code if colour is not None else b""
    content = clean.encode("ascii")[:capacity - len(prefix) - len(suffix) - 1]
    return (prefix + content + suffix).ljust(capacity, b"\0")


def reward_text(row, reward) -> bytes:
    """The mailbox entry the ISO's vendor routine matches against the selected row and draws."""
    return (struct.pack("<3I", row.node_type, row.weapon_id, row.mod_id)
            + _text(reward.item_name, TITLE_SIZE, item_colour(reward.flags))
            + _text("For " + reward.recipient_name + "\nArchipelago reward", DESCRIPTION_SIZE))


def _identity(row):
    return row.node_type, row.weapon_id, row.mod_id


class VendorRewards:
    """Shows AP offers in the vendor: an AP icon on each scouted row, and the reward text for the selected one."""

    def __init__(self, pine, vendor, log):
        self.pine, self.vendor, self.log = pine, vendor, log
        self.layout: PresentationLayout | None = None
        self.scouts = None
        self.warned = False
        self.last_text = None
        self.icons: dict[tuple[int, int, int], int] = {}

    def bind(self, layout: PresentationLayout | None) -> None:
        """Use the rebased vendor text mailbox of the level that just loaded."""
        self.layout = layout
        self.invalidate()

    def invalidate(self):
        self.last_text = None
        self.icons.clear()
        self.warned = False

    def _idle(self):
        return self.layout is not None and not self.pine.read_int32(self.layout.timer)

    def _icon_writes(self, pointer, rewards):
        """Swap in the AP icon on scouted rows and put back the original once a row has no reward.

        Originals are kept by row identity, so they survive the menu rebuilding its rows in another order.
        """
        writes = []
        for row, reward in rewards:
            address = pointer + row.index * VendorRow.STRIDE + VendorRow.ICON
            identity = _identity(row)
            if reward is not None and row.icon != AP_ICON_ID:
                self.icons[identity] = row.icon
                writes.append((address, AP_ICON_ID))
            elif reward is None and row.icon == AP_ICON_ID and identity in self.icons:
                writes.append((address, self.icons.pop(identity)))
        return writes

    def close(self):
        header = self.vendor.header()
        if header is not None:
            pointer, _, _ = header
            self.pine.batch_write_int32(self._icon_writes(pointer, [(row, None) for row in self.vendor.read_items()]))
        if self.last_text is not None and self._idle():
            unpublish(self.pine, self.layout.mailbox)
        self.last_text = None
        self.icons.clear()

    def tick(self):
        if self.scouts is None:
            return
        try:
            if not self.vendor.active:
                self.close()
                return
            header = self.vendor.header()
            if header is None:
                return
            pointer, _count, selected = header
            rewards = [(row, self.scouts.for_row(row)) for row in self.vendor.read_items()]
            if self.vendor.header() != header:
                return
            self.pine.batch_write_int32(self._icon_writes(pointer, rewards))
            entry = next(((row, reward) for row, reward in rewards if row.index == selected), None)
            if entry is None or not self._idle():
                return
            row, reward = entry
            address = pointer + row.index * VendorRow.STRIDE
            key = (pointer, row.index, *_identity(row), reward)
            if key == self.last_text and self.pine.read_int32(self.layout.mailbox) == (address if reward else 0):
                return
            if reward is None:
                unpublish(self.pine, self.layout.mailbox)
            else:
                publish(self.pine, self.layout.mailbox, address, [(self.layout.mailbox + 4, reward_text(row, reward))])
            self.last_text = key
        except (RuntimeError, ValueError) as exc:
            if not self.warned:
                self.log(f"[SAC] Vendor reward display unavailable: {exc}")
                self.warned = True
