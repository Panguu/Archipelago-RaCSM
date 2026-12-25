from BaseClasses import ItemClassification
from worlds.sac.constants import SACCheats, SACFiller

from .model import SACItemData

FILLER_ITEMS: tuple[SACItemData, ...] = (
    SACItemData(
        name=SACFiller.BOLTS,
        index=86,
        classification=ItemClassification.filler,
    ),
    SACItemData(
        name=SACFiller.NANOTECH_XP,
        index=142,
        classification=ItemClassification.filler,
    ),
    SACItemData(
        name=SACFiller.WEAPON_XP,
        index=143,
        classification=ItemClassification.filler,
    ),
)

RATCHET_PACK_ITEMS: tuple[SACItemData, ...] = (
    SACItemData(
        name=SACCheats.RATCHET_PACK,
        index=81,
        classification=ItemClassification.useful,
    ),
)
