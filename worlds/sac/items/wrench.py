from BaseClasses import ItemClassification
from worlds.sac.constants import PROGRESSIVE_WRENCH, SACRatchetWrenchWeapons

from .model import SACItemData

PROGRESSIVE_WRENCH_ITEMS: tuple[SACItemData, ...] = (
    SACItemData(
        name=PROGRESSIVE_WRENCH,
        index=87,
        classification=ItemClassification.progression,
    ),
)

WRENCH_ITEMS: tuple[SACItemData, ...] = (
    SACItemData(
        name=SACRatchetWrenchWeapons.WRENCH,
        index=144,
        classification=ItemClassification.progression,
    ),
    SACItemData(
        name=SACRatchetWrenchWeapons.FIREBOMBWRENCHMOD,
        index=145,
        classification=ItemClassification.useful,
    ),
    SACItemData(
        name=SACRatchetWrenchWeapons.TRIPLEWAVEWRENCHMOD,
        index=146,
        classification=ItemClassification.useful,
    ),
    SACItemData(
        name=SACRatchetWrenchWeapons.SHOCKCRYSTALWRENCHMOD,
        index=147,
        classification=ItemClassification.useful,
    ),
    SACItemData(
        name=SACRatchetWrenchWeapons.WILDBURSTWRENCHMOD,
        index=148,
        classification=ItemClassification.useful,
    ),
)
