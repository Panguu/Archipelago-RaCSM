from worlds.sac.constants import PROGRESSIVE_WRENCH, WEAPONS, SACFiller

from .case_files import CASE_FILE_ITEMS
from .challenge_mode import CHALLENGE_MODE_ITEMS
from .clank_weapons import CLANK_WEAPON_ITEMS, PROGRESSIVE_CLANK_WEAPON_ITEMS, PROTO_ITEMS
from .filler import FILLER_ITEMS, RATCHET_PACK_ITEMS
from .gadgets import CASE_GADGET_ITEMS, GADGET_ITEMS
from .keycards import KEYCARD_ITEMS
from .model import SACItemData
from .planets import PROGRESSIVE_PLANET_ITEMS
from .ratchet_weapons import PROGRESSIVE_RATCHET_WEAPON_ITEMS, RATCHET_WEAPON_ITEMS, TITAN_ITEMS
from .traps import TRAP_ITEMS
from .weapon_mods import WEAPON_MOD_ITEMS
from .wrench import PROGRESSIVE_WRENCH_ITEMS, WRENCH_ITEMS

__all__ = [
    "ALL_ITEMS",
    "CASE_FILE_ITEMS",
    "CASE_GADGET_ITEMS",
    "CHALLENGE_MODE_ITEMS",
    "CLANK_WEAPON_ITEMS",
    "EQUIPMENT_ITEMS",
    "FILLER_ITEMS",
    "FILLER_ITEM_NAME",
    "GADGET_ITEMS",
    "ITEMS",
    "ITEM_NAME_GROUPS",
    "ITEM_NAME_TO_ID",
    "KEYCARD_ITEMS",
    "PROGRESSIVE_CLANK_WEAPON_ITEMS",
    "PROGRESSIVE_PLANET_ITEMS",
    "PROGRESSIVE_RATCHET_WEAPON_ITEMS",
    "PROGRESSIVE_WRENCH_ITEMS",
    "PROTO_ITEMS",
    "RATCHET_PACK_ITEMS",
    "RATCHET_WEAPON_ITEMS",
    "TITAN_ITEMS",
    "TRAP_ITEMS",
    "WEAPON_MOD_ITEMS",
    "WRENCH_ITEMS",
    "SACItemData",
]

FILLER_ITEM_NAME = SACFiller.BOLTS

# Everything the game keeps in its weapon array: Ratchet's weapons, then Clank's gadgets and weapons.
EQUIPMENT_ITEMS: tuple[SACItemData, ...] = (*RATCHET_WEAPON_ITEMS, *GADGET_ITEMS, *CLANK_WEAPON_ITEMS)

ITEMS: tuple[SACItemData, ...] = (
    *EQUIPMENT_ITEMS,
    *CASE_GADGET_ITEMS,
    *CASE_FILE_ITEMS,
    *PROGRESSIVE_PLANET_ITEMS,
    *RATCHET_PACK_ITEMS,
    *TRAP_ITEMS,
    *FILLER_ITEMS,
    *PROGRESSIVE_WRENCH_ITEMS,
    *PROGRESSIVE_RATCHET_WEAPON_ITEMS,
    *PROGRESSIVE_CLANK_WEAPON_ITEMS,
    *TITAN_ITEMS,
    *PROTO_ITEMS,
    *WEAPON_MOD_ITEMS,
    *CHALLENGE_MODE_ITEMS,
    *KEYCARD_ITEMS,
    *WRENCH_ITEMS,
)

ALL_ITEMS: dict[str, SACItemData] = {item.name: item for item in ITEMS}
ITEM_NAME_TO_ID: dict[str, int] = {item.name: item.code for item in ITEMS}

# Hint groups, so "!hint Cufflink Bomb" finds whichever forms of it the seed uses.
# Named without "(Clank)"/"(Ratchet)" because a group can't share its name with an item.
ITEM_NAME_GROUPS: dict[str, set[str]] = {
    weapon.name.rsplit(" (", 1)[0]: {weapon.name, *forms}
    for weapon in WEAPONS
    if (forms := {form for form in (weapon.progressive, weapon.titan_item) if form in ALL_ITEMS})
}
ITEM_NAME_GROUPS["Wrench"] = {PROGRESSIVE_WRENCH, *(item.name for item in WRENCH_ITEMS)}
