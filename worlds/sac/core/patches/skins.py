from worlds.sac.constants import (
    DEFAULT_RATCHET_SKIN,
    QWARK_GIANT_SKINS,
    SKINS_BY_CHARACTER,
    UNSUPPORTED_RATCHET_SKIN,
)
from worlds.sac.constants.options import RatchetSkinOptions
from worlds.sac.iso_patcher.layouts import SkinsLayout


class Skins:
    """The seed's skin choices, written to the ISO's config bytes before the level loads.

    The ISO's loader routine applies them the first time a save's skins are set up;
    after that the player's menu choice is kept.
    """

    def __init__(self, pine):
        self.pine = pine
        self.selected: dict[str, int] = {}
        self.layout: SkinsLayout | None = None

    def configure(self, data):
        selected = {}
        for character, skins in SKINS_BY_CHARACTER.items():
            value = int(data.get(f"{character}_skins", 0))
            if character == "ratchet" and value == UNSUPPORTED_RATCHET_SKIN:
                value = DEFAULT_RATCHET_SKIN
            if value != 0 and value not in skins.values():
                raise ValueError(f"Invalid {character} skin: {value}")
            selected[character] = value
        # Robo-Ratchet loads through menu slot 7.
        if selected["ratchet"] == RatchetSkinOptions.ROBO_RATCHET:
            selected["ratchet"] = UNSUPPORTED_RATCHET_SKIN
        self.selected = selected

    def bind(self, layout: SkinsLayout | None) -> None:
        self.layout = layout

    def config_blocks(self):
        """Writes for the startup barrier, before the skin model loads."""
        if self.layout is None:
            return []
        choices = [self.selected.get(character, 0) for character in SKINS_BY_CHARACTER]
        choices.append(QWARK_GIANT_SKINS.get(self.selected.get("qwark", 0), 0))
        return [(self.layout.config_address, bytes(choices))]
