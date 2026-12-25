from worlds.sac.constants import CUTSCENE_FLAGS

from .base import EventFlagInventory


class CutsceneInventory(EventFlagInventory):
    flags = CUTSCENE_FLAGS
