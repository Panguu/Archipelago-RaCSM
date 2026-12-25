"""HUD text box styles: the native font window both the ISO's draw functions and the client fill in."""
import struct
from dataclasses import dataclass, replace

from .text_colours import COLOUR_ESCAPE, SacBackgroundColours


@dataclass(frozen=True)
class TextBox:
    """Bounds in the 480 x 272 HUD coordinate system and native packed colour."""
    top: int
    background: int
    left: int = 24
    right: int = 456
    bottom: int = 254
    padding: int = 8

    def validate(self) -> None:
        if not (0 <= self.left < self.right <= 480 and 0 <= self.top < self.bottom <= 272):
            raise ValueError("Invalid HUD text box bounds")
        if not 0 <= 2 * self.padding < min(self.right - self.left, self.bottom - self.top):
            raise ValueError("Invalid HUD text box padding")

    def window(self) -> bytes:
        self.validate()
        data = bytearray(0x54)
        struct.pack_into("<4i2h", data, 0, self.left, self.top, self.right, self.bottom, self.padding, self.padding)
        # Native font window: 0x80 selects the supplied fill, 0x40 would hide it.
        struct.pack_into("<I", data, 0x20, 0x87)
        struct.pack_into("<3I", data, 0x28, self.background, 0xFFC0C0C0, 1)
        data[0x39] = 1
        struct.pack_into("<3I", data, 0x3C, 60, 30, 4)
        data[0x48] = 1
        return bytes(data)


SINGLE_LINE = TextBox(top=218, background=SacBackgroundColours.BLUE)
MULTI_LINE = TextBox(top=186, background=SacBackgroundColours.PURPLE)


# Last padding byte of tFontPrintWindowData. Retail window initialisation
# clears all 0x54 bytes, including this tag, when it takes over the HUD.
EFFECT_TAG_OFFSET = 0x53
EFFECT_TAG = 0xA7

# Indexed by the remaining frame count after decrementing the opening trigger.
OPENING_OFFSETS = bytes([0, 1, 2, 3, 5, 7, 10, 14])

# Advances for printable ASCII in the retail HUD font. The renderer reads
# byte 2 of each four-byte glyph entry from g_pMcpGlobals->font (+0x1C8).
_ADVANCES = (
    5, 3, 6, 7, 9, 9, 6, 3, 4, 4, 6, 6, 3, 7, 5, 8,
    10, 4, 11, 11, 11, 11, 11, 11, 11, 11, 4, 4, 10, 7, 10, 11,
    12, 11, 11, 11, 11, 11, 11, 11, 11, 3, 11, 11, 11, 11, 11, 11,
    11, 11, 11, 11, 11, 11, 11, 11, 11, 11, 11, 4, 7, 4, 7, 9,
    4, 9, 9, 9, 9, 9, 9, 9, 9, 3, 5, 9, 3, 15, 9, 10,
    9, 9, 9, 10, 8, 9, 10, 15, 13, 9, 12, 5, 3, 5, 7,
)


def fit_text(style: TextBox, raw: bytes, *, multiline: bool, anchor_left=False, anchor_top=False):
    """Wrap to the supplied bounds, keeping colour escapes (including blue 90 0A) intact."""
    style.validate()
    pad = 2 * style.padding
    width = min(432, style.right - style.left) - pad
    height = min(68 if multiline else 36, style.bottom - style.top)
    limit = (height - pad) // 16 if multiline else 1
    if width < 15 or height - pad < 16:
        raise ValueError("Text box too small for a HUD character")
    lines = [[]]
    i = 0
    while i < len(raw):
        c = raw[i]
        if c == COLOUR_ESCAPE:
            if i + 1 == len(raw):
                raise ValueError("Incomplete HUD colour code")
            lines[-1].append((raw[i:i + 2], 0))
            i += 2
            continue
        i += 1
        if c == 10:
            lines.append([])
            continue
        advance = _ADVANCES[c - 32] if 32 <= c < 127 else 15
        line = lines[-1]
        if sum(w for _, w in line) + advance > width:
            if c == 32:
                lines.append([])
                continue
            split = next((j for j in reversed(range(len(line))) if line[j][0] == b" "), None)
            if split is None or not multiline:
                lines.append([])
            else:
                lines.append(line[split + 1:])
                del line[split:]
                if sum(w for _, w in lines[-1]) + advance > width:
                    lines.append([])
        lines[-1].append((bytes([c]), advance))

    def encode():
        return b"\n".join(b"".join(token for token, _ in line) for line in lines)

    if len(lines) > limit or len(encode()) > 255:
        del lines[limit:]
        while len(encode()) > 252 or sum(w for _, w in lines[-1]) + 15 > width:
            if lines[-1]:
                lines[-1].pop()
            else:
                lines.pop()
        lines[-1].append((b"...", 15))
    w = min(width, max(16, max(sum(n for _, n in line) for line in lines) + 2)) + pad
    h = min(height, 16 * len(lines) + pad + 4)
    left = style.left if anchor_left else (style.left + style.right - w) // 2
    top = style.top if anchor_top else style.bottom - h
    return replace(style, left=left, right=left + w, top=top, bottom=top + h), encode()
