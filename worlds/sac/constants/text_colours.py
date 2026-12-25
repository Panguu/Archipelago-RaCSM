from enum import IntEnum

COLOUR_ESCAPE = 0x90

# NetworkItem.flags bits.
PROGRESSION_FLAG = 0b001
USEFUL_FLAG = 0b010
TRAP_FLAG = 0b100


class SacColours(IntEnum):
    """
    Known Colour IDs for the game text,
    corresponding to the fixed entries in the game's HUD_gFontColorEntry table.
    wrap function adds the colour escape codes around the text.
    """

    RED = 0x09
    BLUE = 0x0A
    GREEN = 0x0B
    ORANGE = 0x0C
    LIGHT_PURPLE = 0x05
    TEAL = 0x06
    PURPLE = 0x0D
    BROWN = 0x0E
    WHITE = 0x0F
    YELLOW = 0x10

    @property
    def code(self) -> bytes:
        return bytes((COLOUR_ESCAPE, self))

    def _check_ascii(self, text: str | bytes) -> bytes:
        return text.encode("ascii") if isinstance(text, str) else text

    def wrap(self, text: str | bytes, reset: bool = True) -> bytes:
        """`text` in this colour, then back to white if `reset` is True."""
        body = self._check_ascii(text)
        return self.code + body + (SacColours.WHITE.code if reset else b"")


class SacBackgroundColours(IntEnum):
    """Dark HUD fills in native 0xAABBGGRR format; the alpha byte sets how see-through the box is."""

    RED = 0x90101040
    BLUE = 0x90201810
    LIGHT_BLUE = 0x90583818
    GREEN = 0x90104010
    ORANGE = 0x90082850
    LIGHT_PURPLE = 0x90502848
    TEAL = 0x90383808
    PURPLE = 0x90401040
    BROWN = 0x900C2038
    WHITE = 0x90484848
    YELLOW = 0x90084048


def item_colour(flags: int) -> SacColours:
    """Colour for an item name by its classification flags."""
    if flags & TRAP_FLAG:
        return SacColours.RED
    if flags & PROGRESSION_FLAG:
        return SacColours.LIGHT_PURPLE
    if flags & USEFUL_FLAG:
        return SacColours.TEAL
    return SacColours.GREEN

