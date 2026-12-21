"""Native 0x90 colour codes for every in-game text that names an AP item or player."""

from .display_text import TextColour

# NetworkItem.flags bits.
PROGRESSION_FLAG = 0b001
USEFUL_FLAG = 0b010
TRAP_FLAG = 0b100
FILLER_FLAG = 0b1000

def _clean(value, limit):
    value = "".join(c if 32 <= ord(c) < 127 else "?" for c in str(value))
    return value if len(value) <= limit else value[:limit - 3] + "..."


def item_colour(flags):
    """Colour for an item name by its classification flags."""
    if flags & TRAP_FLAG:
        return TextColour.RED
    if flags & PROGRESSION_FLAG:
        return TextColour.LIGHT_PURPLE
    if flags & USEFUL_FLAG:
        return TextColour.TEAL
    if flags & FILLER_FLAG:
        return TextColour.GREEN
    return TextColour.WHITE


def item_text(item, flags=0, limit=32):
    return item_colour(flags) + _clean(item, limit).encode("ascii") + TextColour.WHITE


def player_text(player, limit=30):
    return TextColour.ORANGE + _clean(player, limit).encode("ascii") + TextColour.WHITE


def receipt_text(item, sender, flags=0):
    return b"Received " + item_text(item, flags) + b" from " + player_text(sender) + b"\0"


def sent_text(item, receiver, flags=0):
    return b"Sent " + item_text(item, flags) + b" to " + player_text(receiver) + b"\0"
