from BaseClasses import ItemClassification
from worlds.sac.constants import PROGRESSIVE_CHALLENGE_MODE

from .model import SACItemData

CHALLENGE_MODE_ITEMS: tuple[SACItemData, ...] = (
    SACItemData(
        name=PROGRESSIVE_CHALLENGE_MODE,
        index=136,
        classification=ItemClassification.progression,
    ),
)
