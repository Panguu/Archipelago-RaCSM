"""GLOBALVARS_AddExperience only adds to the saved XP, and the game works out nanotech from it.

GADGET_GetsXP is what levels a weapon up, so Weapon XP stops one point short of the next level.
"""
from dataclasses import dataclass

from worlds.sac.constants import (
    EQUIPMENT_BY_SLOT,
    NANOTECH_XP_PERCENT,
    WEAPON_XP_PERCENT,
    WEAPONS,
    Gadget,
    Player,
    WeaponSlot,
    ee_pointer,
)

from .nanotech import read_nanotech

_LEVELLED = frozenset(weapon.slot for weapon in WEAPONS if weapon.levelled)


def boost(xp_for_level: int, percent: int) -> int:
    return max(1, xp_for_level * percent // 100)


def boost_nanotech(pine, native, save_pointer, operative) -> int:
    """Returns the XP added: 0 at the level cap. Raises ValueError while a level is loading."""
    data = read_nanotech(pine, native, save_pointer, operative)
    if data["next_xp"] is None:
        return 0
    gained = boost(data["next_xp"] - data["level_xp"], NANOTECH_XP_PERCENT)
    pine.write_int32(data["xp_address"], data["saved_xp"] + gained)
    return gained


@dataclass(frozen=True)
class EquippedWeapon:
    slot: WeaponSlot
    name: str
    address: int  # GadgetData
    level: int  # 0-based
    xp: int
    xp_to_level: int  # 0 at max level


def equipped_weapon(pine, gadgets: int, player: int) -> EquippedWeapon | None:
    """None if `player` isn't holding a weapon that has levels.

    The ISO build checked WEAPON_GetCurrWeap(player) is GADGET_GetData(player->WEAPON).
    """
    gadget = pine.read_int32(player + Player.WEAPON)
    if gadget not in _LEVELLED:
        return None
    return _weapon(pine, gadgets, gadget)


def owned_weapons(pine, gadgets: int, owned: dict[WeaponSlot, bool]) -> list[EquippedWeapon]:
    """Every owned Ratchet and Clank weapon that levels up."""
    weapons = (_weapon(pine, gadgets, slot) for slot in sorted(_LEVELLED) if owned.get(slot))
    return [weapon for weapon in weapons if weapon is not None]


def _weapon(pine, gadgets: int, slot: int) -> EquippedWeapon | None:
    slot = WeaponSlot(slot)
    name = EQUIPMENT_BY_SLOT[slot].name
    address = gadgets + slot * Gadget.STRIDE
    level, xp = pine.batch_read_int32([address + Gadget.LEVEL, address + Gadget.XP])
    if level + 1 >= Gadget.LEVELS:
        return EquippedWeapon(slot, name, address, level, xp, 0)
    definition = pine.read_int32(address + Gadget.LEVEL_DEFINITIONS + level * 4)
    if not ee_pointer(definition, Gadget.DEFINITION_XP_TO_LEVEL + 4):
        return None  # a gadget or tool, not a levelled weapon
    return EquippedWeapon(slot, name, address, level, xp, pine.read_int32(definition + Gadget.DEFINITION_XP_TO_LEVEL))


def boost_weapon(pine, weapon: EquippedWeapon) -> int:
    """Returns the XP added."""
    if not weapon.xp_to_level:
        return 0
    xp = min(weapon.xp + boost(weapon.xp_to_level, WEAPON_XP_PERCENT), weapon.xp_to_level - 1)
    if xp <= weapon.xp:
        return 0
    pine.write_int32(weapon.address + Gadget.XP, xp)
    return xp - weapon.xp
