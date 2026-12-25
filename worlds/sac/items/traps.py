from BaseClasses import ItemClassification
from worlds.sac.constants import SACTraps

from .model import SACItemData

TRAP_ITEMS: tuple[SACItemData, ...] = (
    SACItemData(
        name=SACTraps.WEAPON_SWITCHING,
        index=82,
        classification=ItemClassification.trap,
    ),
    SACItemData(
        name=SACTraps.MIRRORED_LEVELS,
        index=83,
        classification=ItemClassification.trap,
    ),
    SACItemData(
        name=SACTraps.BOLT_CONFUSION,
        index=84,
        classification=ItemClassification.trap,
    ),
    SACItemData(
        name=SACTraps.BIG_HEADED,
        index=85,
        classification=ItemClassification.trap,
    ),
    SACItemData(
        name=SACTraps.AGENCY_DEBT,
        index=140,
        classification=ItemClassification.trap,
    ),
    SACItemData(
        name=SACTraps.ONE_HP,
        index=141,
        classification=ItemClassification.trap,
    ),
    SACItemData(
        name=SACTraps.DAMAGE,
        index=149,
        classification=ItemClassification.trap,
    ),
    SACItemData(
        name=SACTraps.OLD_TIMEY,
        index=150,
        classification=ItemClassification.trap,
    ),
    SACItemData(
        name=SACTraps.KAPOW,
        index=151,
        classification=ItemClassification.trap,
    ),
)
