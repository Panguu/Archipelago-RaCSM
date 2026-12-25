from BaseClasses import ItemClassification
from worlds.sac.constants import SACClankGadgets

from .model import SACItemData

# Gadgets stored in the game's weapon array.
GADGET_ITEMS: tuple[SACItemData, ...] = (
    SACItemData(
        name=SACClankGadgets.CLANKPDA,
        index=11,
        classification=ItemClassification.progression,
    ),
    SACItemData(
        name=SACClankGadgets.JETBOOTS,
        index=12,
        classification=ItemClassification.progression,
    ),
    SACItemData(
        name=SACClankGadgets.OMNIKEY,
        index=13,
        classification=ItemClassification.progression,
    ),
    SACItemData(
        name=SACClankGadgets.HYPNOWATCH,
        index=14,
        classification=ItemClassification.progression,
    ),
    SACItemData(
        name=SACClankGadgets.HOLOMONOCLE,
        index=15,
        classification=ItemClassification.progression,
    ),
    SACItemData(
        name=SACClankGadgets.BOLTGRABBER,
        index=16,
        classification=ItemClassification.progression,
    ),
)

# Gadgets the game tracks per case instead.
CASE_GADGET_ITEMS: tuple[SACItemData, ...] = (
    SACItemData(
        name=SACClankGadgets.BLACK_OUT_PEN,
        index=26,
        classification=ItemClassification.progression,
    ),
    SACItemData(
        name=SACClankGadgets.THERM_OPTIC_SHADES,
        index=27,
        classification=ItemClassification.progression,
    ),
)
