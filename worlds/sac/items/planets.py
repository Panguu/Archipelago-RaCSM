from BaseClasses import ItemClassification
from worlds.sac.constants import PROGRESSIVE_PLANET_ITEM_NAME, SACPlanets

from .model import SACItemData

PROGRESSIVE_PLANET_ITEMS: tuple[SACItemData, ...] = (
    SACItemData(
        name=PROGRESSIVE_PLANET_ITEM_NAME[SACPlanets.BOLTAIRE_MUSEUM],
        index=67,
        classification=ItemClassification.progression,
    ),
    SACItemData(
        name=PROGRESSIVE_PLANET_ITEM_NAME[SACPlanets.PRISON_PLANET],
        index=68,
        classification=ItemClassification.progression,
    ),
    SACItemData(
        name=PROGRESSIVE_PLANET_ITEM_NAME[SACPlanets.ASYANICA],
        index=69,
        classification=ItemClassification.progression,
    ),
    SACItemData(
        name=PROGRESSIVE_PLANET_ITEM_NAME[SACPlanets.GLACIARA],
        index=70,
        classification=ItemClassification.progression,
    ),
    SACItemData(
        name=PROGRESSIVE_PLANET_ITEM_NAME[SACPlanets.RIONOSIS],
        index=71,
        classification=ItemClassification.progression,
    ),
    SACItemData(
        name=PROGRESSIVE_PLANET_ITEM_NAME[SACPlanets.CASINO],
        index=72,
        classification=ItemClassification.progression,
    ),
    SACItemData(
        name=PROGRESSIVE_PLANET_ITEM_NAME[SACPlanets.VENANTONIO],
        index=73,
        classification=ItemClassification.progression,
    ),
    SACItemData(
        name=PROGRESSIVE_PLANET_ITEM_NAME[SACPlanets.FORT_SPROCKET],
        index=74,
        classification=ItemClassification.progression,
    ),
    SACItemData(
        name=PROGRESSIVE_PLANET_ITEM_NAME[SACPlanets.SPACESHIP_GRAVEYARD],
        index=75,
        classification=ItemClassification.progression,
    ),
    SACItemData(
        name=PROGRESSIVE_PLANET_ITEM_NAME[SACPlanets.HYDRANO],
        index=76,
        classification=ItemClassification.progression,
    ),
)
