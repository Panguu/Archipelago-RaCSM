from worlds.sac.constants import SPECIAL_CHALLENGE_FLAGS

from .base import EventFlagInventory


class SpecialChallengeInventory(EventFlagInventory):
    flags = SPECIAL_CHALLENGE_FLAGS
    rearm = False
