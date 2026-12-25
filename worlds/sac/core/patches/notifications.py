from collections import deque

from worlds.sac.constants import SacBackgroundColours, SacColours, item_colour
from worlds.sac.constants.text_colours import TRAP_FLAG
from worlds.sac.core.iso_helpers import IsoHelpers

# Each message is up for MESSAGE_FRAMES; the next swaps in during the last HOLD_FRAMES,
# so the box stays open until the queue is empty and then closes on its own.
MESSAGE_FRAMES = 180
HOLD_FRAMES = 60

ITEM = SacBackgroundColours.LIGHT_BLUE
HINT = SacBackgroundColours.BLUE
# DeathLinks and traps, either way. They skip ahead of everything else queued.
URGENT = SacBackgroundColours.RED


# Only sanitised here: the text box fits and truncates the whole message to its bounds.
def _clean(value):
    return "".join(c if 32 <= ord(c) < 127 else "?" for c in str(value))


def receipt_text(item, sender, flags=0):
    return (b"Received " + item_colour(flags).wrap(_clean(item)) + b" from "
            + SacColours.ORANGE.wrap(_clean(sender), reset=False))


def sent_text(item, receiver, flags=0):
    return (b"Sent " + item_colour(flags).wrap(_clean(item)) + b" to "
            + SacColours.ORANGE.wrap(_clean(receiver), reset=False))


def death_text(source, cause):
    return (b"DeathLink from " + SacColours.ORANGE.wrap(_clean(source)) + b": "
            + SacColours.RED.wrap(_clean(cause), reset=False))


def death_sent_text(cause):
    return b"DeathLink sent: " + SacColours.RED.wrap(_clean(cause), reset=False)


def hint_text(item, receiver, location, flags=0):
    return (b"Hint: " + item_colour(flags).wrap(_clean(item)) + b" for "
            + SacColours.BLUE.wrap(_clean(receiver)) + b" at " + _clean(location).encode())


class ItemNotifications:
    """Shows queued AP messages one after another in a single text box.

    The background shows what each message is, and urgent ones go to the front of the queue.
    """

    def __init__(self):
        self.queue: deque[tuple[bytes, SacBackgroundColours]] = deque()
        self.iso: IsoHelpers | None = None

    def _add(self, text, background):
        if background is URGENT:
            self.queue.appendleft((text, background))
        else:
            self.queue.append((text, background))

    def enqueue(self, item, sender, flags=0):
        self._add(receipt_text(item, sender, flags), URGENT if flags & TRAP_FLAG else ITEM)

    def enqueue_sent(self, item, receiver, flags=0):
        self._add(sent_text(item, receiver, flags), URGENT if flags & TRAP_FLAG else ITEM)

    def enqueue_hint(self, item, receiver, location, flags=0):
        self._add(hint_text(item, receiver, location, flags), HINT)

    def enqueue_death(self, source, cause):
        self._add(death_text(source, cause), URGENT)

    def enqueue_death_sent(self, cause):
        self._add(death_sent_text(cause), URGENT)

    def bind(self, iso: IsoHelpers | None) -> None:
        """The helpers for the level that just loaded, or None while there isn't one."""
        self.iso = iso

    def tick(self):
        if not self.queue or self.iso is None:
            return
        text, background = self.queue[0]
        if self.iso.draw_multiline_textbox(text, MESSAGE_FRAMES + HOLD_FRAMES, background,
                                           replace_within=HOLD_FRAMES, borders=True):
            self.queue.popleft()
