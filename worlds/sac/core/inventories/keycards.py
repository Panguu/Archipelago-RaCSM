from worlds.sac.constants import KEYCARD_FLAGS
from worlds.sac.core.patches.keycard_hunt import KeycardHunt

from .base import GlobalFlagInventory

_CHALICE = 0xCB


class KeycardInventory(GlobalFlagInventory):
    flags = KEYCARD_FLAGS

    def __init__(self, pine):
        super().__init__(pine)
        self.hunt = KeycardHunt(pine)
        self.chalice_collected = False

    def check(self):
        newly = super().check()
        chalice = self.global_flags.read(_CHALICE) if self.valid else None
        self.chalice_collected = chalice is not None and chalice[0] != 0
        return newly
