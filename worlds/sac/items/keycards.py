from BaseClasses import ItemClassification
from worlds.sac.constants import SACKeycards

from .model import SACItemData

KEYCARD_ITEMS: tuple[SACItemData, ...] = (
    SACItemData(
        name=SACKeycards.RED,
        index=137,
        classification=ItemClassification.progression,
    ),
    SACItemData(
        name=SACKeycards.BLUE,
        index=138,
        classification=ItemClassification.progression,
    ),
    SACItemData(
        name=SACKeycards.YELLOW,
        index=139,
        classification=ItemClassification.progression,
    ),
)
