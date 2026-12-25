from BaseClasses import Region
from worlds.sac.constants import (
    EQUIPMENT_BY_NAME,
    WEAPONS,
    SACClankWeapons,
    SACRatchetWeapons,
    Source,
)
from worlds.sac.constants.options import WeaponLevelChecksOptions
from worlds.sac.entities import SACLocation as Location
from worlds.sac.rules import VENDOR_ONLY_ITEM_NAMES, WeaponLevelRule, enabled_operatives

from .model import SACLocation, SACLocationType

WEAPON_LEVEL = SACLocationType.WEAPON_LEVEL

_BLASTER = EQUIPMENT_BY_NAME[SACRatchetWeapons.BLASTER]
_SHARDGUN = EQUIPMENT_BY_NAME[SACRatchetWeapons.SHARDGUN]
_BEEMINEGLOVE = EQUIPMENT_BY_NAME[SACRatchetWeapons.BEEMINEGLOVE]
_SHOCKROCKET = EQUIPMENT_BY_NAME[SACRatchetWeapons.SHOCKROCKET]
_WALLOPER = EQUIPMENT_BY_NAME[SACRatchetWeapons.WALLOPER]
_PLASMAWHIP = EQUIPMENT_BY_NAME[SACRatchetWeapons.PLASMAWHIP]
_PORKBOMB = EQUIPMENT_BY_NAME[SACRatchetWeapons.PORKBOMB]
_MINELAUNCHER = EQUIPMENT_BY_NAME[SACRatchetWeapons.MINELAUNCHER]
_RYNO = EQUIPMENT_BY_NAME[SACRatchetWeapons.RYNO]
_THROWTIE = EQUIPMENT_BY_NAME[SACClankWeapons.THROWTIE]
_CUFFLINK = EQUIPMENT_BY_NAME[SACClankWeapons.CUFFLINK]
_TANGLEVINE = EQUIPMENT_BY_NAME[SACClankWeapons.TANGLEVINE]
_HOLOKNUCKLES = EQUIPMENT_BY_NAME[SACClankWeapons.HOLOKNUCKLES]
_FLAMETHROWERPEN = EQUIPMENT_BY_NAME[SACClankWeapons.FLAMETHROWERPEN]
_LIGHTNINGUMBRELLA = EQUIPMENT_BY_NAME[SACClankWeapons.LIGHTNINGUMBRELLA]

WEAPON_LEVEL_LOCATIONS: tuple[SACLocation, ...] = (
    SACLocation(
        name=_BLASTER.level_location(2),
        index=337,
        type=WEAPON_LEVEL,
        rule=WeaponLevelRule(_BLASTER.name, 2),
    ),
    SACLocation(
        name=_BLASTER.level_location(3),
        index=338,
        type=WEAPON_LEVEL,
        rule=WeaponLevelRule(_BLASTER.name, 3),
    ),
    SACLocation(
        name=_BLASTER.level_location(4),
        index=339,
        type=WEAPON_LEVEL,
        rule=WeaponLevelRule(_BLASTER.name, 4),
    ),
    SACLocation(
        name=_BLASTER.level_location(5),
        index=340,
        type=WEAPON_LEVEL,
        rule=WeaponLevelRule(_BLASTER.name, 5),
    ),
    SACLocation(
        name=_BLASTER.level_location(6),
        index=341,
        type=WEAPON_LEVEL,
        rule=WeaponLevelRule(_BLASTER.name, 6),
    ),
    SACLocation(
        name=_BLASTER.level_location(7),
        index=342,
        type=WEAPON_LEVEL,
        rule=WeaponLevelRule(_BLASTER.name, 7),
    ),
    SACLocation(
        name=_BLASTER.level_location(8),
        index=343,
        type=WEAPON_LEVEL,
        rule=WeaponLevelRule(_BLASTER.name, 8),
    ),
    SACLocation(
        name=_SHARDGUN.level_location(2),
        index=344,
        type=WEAPON_LEVEL,
        rule=WeaponLevelRule(_SHARDGUN.name, 2),
    ),
    SACLocation(
        name=_SHARDGUN.level_location(3),
        index=345,
        type=WEAPON_LEVEL,
        rule=WeaponLevelRule(_SHARDGUN.name, 3),
    ),
    SACLocation(
        name=_SHARDGUN.level_location(4),
        index=346,
        type=WEAPON_LEVEL,
        rule=WeaponLevelRule(_SHARDGUN.name, 4),
    ),
    SACLocation(
        name=_SHARDGUN.level_location(5),
        index=347,
        type=WEAPON_LEVEL,
        rule=WeaponLevelRule(_SHARDGUN.name, 5),
    ),
    SACLocation(
        name=_SHARDGUN.level_location(6),
        index=348,
        type=WEAPON_LEVEL,
        rule=WeaponLevelRule(_SHARDGUN.name, 6),
    ),
    SACLocation(
        name=_SHARDGUN.level_location(7),
        index=349,
        type=WEAPON_LEVEL,
        rule=WeaponLevelRule(_SHARDGUN.name, 7),
    ),
    SACLocation(
        name=_SHARDGUN.level_location(8),
        index=350,
        type=WEAPON_LEVEL,
        rule=WeaponLevelRule(_SHARDGUN.name, 8),
    ),
    SACLocation(
        name=_BEEMINEGLOVE.level_location(2),
        index=351,
        type=WEAPON_LEVEL,
        rule=WeaponLevelRule(_BEEMINEGLOVE.name, 2),
    ),
    SACLocation(
        name=_BEEMINEGLOVE.level_location(3),
        index=352,
        type=WEAPON_LEVEL,
        rule=WeaponLevelRule(_BEEMINEGLOVE.name, 3),
    ),
    SACLocation(
        name=_BEEMINEGLOVE.level_location(4),
        index=353,
        type=WEAPON_LEVEL,
        rule=WeaponLevelRule(_BEEMINEGLOVE.name, 4),
    ),
    SACLocation(
        name=_BEEMINEGLOVE.level_location(5),
        index=354,
        type=WEAPON_LEVEL,
        rule=WeaponLevelRule(_BEEMINEGLOVE.name, 5),
    ),
    SACLocation(
        name=_BEEMINEGLOVE.level_location(6),
        index=355,
        type=WEAPON_LEVEL,
        rule=WeaponLevelRule(_BEEMINEGLOVE.name, 6),
    ),
    SACLocation(
        name=_BEEMINEGLOVE.level_location(7),
        index=356,
        type=WEAPON_LEVEL,
        rule=WeaponLevelRule(_BEEMINEGLOVE.name, 7),
    ),
    SACLocation(
        name=_BEEMINEGLOVE.level_location(8),
        index=357,
        type=WEAPON_LEVEL,
        rule=WeaponLevelRule(_BEEMINEGLOVE.name, 8),
    ),
    SACLocation(
        name=_SHOCKROCKET.level_location(2),
        index=358,
        type=WEAPON_LEVEL,
        rule=WeaponLevelRule(_SHOCKROCKET.name, 2),
    ),
    SACLocation(
        name=_SHOCKROCKET.level_location(3),
        index=359,
        type=WEAPON_LEVEL,
        rule=WeaponLevelRule(_SHOCKROCKET.name, 3),
    ),
    SACLocation(
        name=_SHOCKROCKET.level_location(4),
        index=360,
        type=WEAPON_LEVEL,
        rule=WeaponLevelRule(_SHOCKROCKET.name, 4),
    ),
    SACLocation(
        name=_SHOCKROCKET.level_location(5),
        index=361,
        type=WEAPON_LEVEL,
        rule=WeaponLevelRule(_SHOCKROCKET.name, 5),
    ),
    SACLocation(
        name=_SHOCKROCKET.level_location(6),
        index=362,
        type=WEAPON_LEVEL,
        rule=WeaponLevelRule(_SHOCKROCKET.name, 6),
    ),
    SACLocation(
        name=_SHOCKROCKET.level_location(7),
        index=363,
        type=WEAPON_LEVEL,
        rule=WeaponLevelRule(_SHOCKROCKET.name, 7),
    ),
    SACLocation(
        name=_SHOCKROCKET.level_location(8),
        index=364,
        type=WEAPON_LEVEL,
        rule=WeaponLevelRule(_SHOCKROCKET.name, 8),
    ),
    SACLocation(
        name=_WALLOPER.level_location(2),
        index=365,
        type=WEAPON_LEVEL,
        rule=WeaponLevelRule(_WALLOPER.name, 2),
    ),
    SACLocation(
        name=_WALLOPER.level_location(3),
        index=366,
        type=WEAPON_LEVEL,
        rule=WeaponLevelRule(_WALLOPER.name, 3),
    ),
    SACLocation(
        name=_WALLOPER.level_location(4),
        index=367,
        type=WEAPON_LEVEL,
        rule=WeaponLevelRule(_WALLOPER.name, 4),
    ),
    SACLocation(
        name=_WALLOPER.level_location(5),
        index=368,
        type=WEAPON_LEVEL,
        rule=WeaponLevelRule(_WALLOPER.name, 5),
    ),
    SACLocation(
        name=_WALLOPER.level_location(6),
        index=369,
        type=WEAPON_LEVEL,
        rule=WeaponLevelRule(_WALLOPER.name, 6),
    ),
    SACLocation(
        name=_WALLOPER.level_location(7),
        index=370,
        type=WEAPON_LEVEL,
        rule=WeaponLevelRule(_WALLOPER.name, 7),
    ),
    SACLocation(
        name=_WALLOPER.level_location(8),
        index=371,
        type=WEAPON_LEVEL,
        rule=WeaponLevelRule(_WALLOPER.name, 8),
    ),
    SACLocation(
        name=_PLASMAWHIP.level_location(2),
        index=372,
        type=WEAPON_LEVEL,
        rule=WeaponLevelRule(_PLASMAWHIP.name, 2),
    ),
    SACLocation(
        name=_PLASMAWHIP.level_location(3),
        index=373,
        type=WEAPON_LEVEL,
        rule=WeaponLevelRule(_PLASMAWHIP.name, 3),
    ),
    SACLocation(
        name=_PLASMAWHIP.level_location(4),
        index=374,
        type=WEAPON_LEVEL,
        rule=WeaponLevelRule(_PLASMAWHIP.name, 4),
    ),
    SACLocation(
        name=_PLASMAWHIP.level_location(5),
        index=375,
        type=WEAPON_LEVEL,
        rule=WeaponLevelRule(_PLASMAWHIP.name, 5),
    ),
    SACLocation(
        name=_PLASMAWHIP.level_location(6),
        index=376,
        type=WEAPON_LEVEL,
        rule=WeaponLevelRule(_PLASMAWHIP.name, 6),
    ),
    SACLocation(
        name=_PLASMAWHIP.level_location(7),
        index=377,
        type=WEAPON_LEVEL,
        rule=WeaponLevelRule(_PLASMAWHIP.name, 7),
    ),
    SACLocation(
        name=_PLASMAWHIP.level_location(8),
        index=378,
        type=WEAPON_LEVEL,
        rule=WeaponLevelRule(_PLASMAWHIP.name, 8),
    ),
    SACLocation(
        name=_PORKBOMB.level_location(2),
        index=379,
        type=WEAPON_LEVEL,
        rule=WeaponLevelRule(_PORKBOMB.name, 2),
    ),
    SACLocation(
        name=_PORKBOMB.level_location(3),
        index=380,
        type=WEAPON_LEVEL,
        rule=WeaponLevelRule(_PORKBOMB.name, 3),
    ),
    SACLocation(
        name=_PORKBOMB.level_location(4),
        index=381,
        type=WEAPON_LEVEL,
        rule=WeaponLevelRule(_PORKBOMB.name, 4),
    ),
    SACLocation(
        name=_PORKBOMB.level_location(5),
        index=382,
        type=WEAPON_LEVEL,
        rule=WeaponLevelRule(_PORKBOMB.name, 5),
    ),
    SACLocation(
        name=_PORKBOMB.level_location(6),
        index=383,
        type=WEAPON_LEVEL,
        rule=WeaponLevelRule(_PORKBOMB.name, 6),
    ),
    SACLocation(
        name=_PORKBOMB.level_location(7),
        index=384,
        type=WEAPON_LEVEL,
        rule=WeaponLevelRule(_PORKBOMB.name, 7),
    ),
    SACLocation(
        name=_PORKBOMB.level_location(8),
        index=385,
        type=WEAPON_LEVEL,
        rule=WeaponLevelRule(_PORKBOMB.name, 8),
    ),
    SACLocation(
        name=_MINELAUNCHER.level_location(2),
        index=386,
        type=WEAPON_LEVEL,
        rule=WeaponLevelRule(_MINELAUNCHER.name, 2),
    ),
    SACLocation(
        name=_MINELAUNCHER.level_location(3),
        index=387,
        type=WEAPON_LEVEL,
        rule=WeaponLevelRule(_MINELAUNCHER.name, 3),
    ),
    SACLocation(
        name=_MINELAUNCHER.level_location(4),
        index=388,
        type=WEAPON_LEVEL,
        rule=WeaponLevelRule(_MINELAUNCHER.name, 4),
    ),
    SACLocation(
        name=_MINELAUNCHER.level_location(5),
        index=389,
        type=WEAPON_LEVEL,
        rule=WeaponLevelRule(_MINELAUNCHER.name, 5),
    ),
    SACLocation(
        name=_MINELAUNCHER.level_location(6),
        index=390,
        type=WEAPON_LEVEL,
        rule=WeaponLevelRule(_MINELAUNCHER.name, 6),
    ),
    SACLocation(
        name=_MINELAUNCHER.level_location(7),
        index=391,
        type=WEAPON_LEVEL,
        rule=WeaponLevelRule(_MINELAUNCHER.name, 7),
    ),
    SACLocation(
        name=_MINELAUNCHER.level_location(8),
        index=392,
        type=WEAPON_LEVEL,
        rule=WeaponLevelRule(_MINELAUNCHER.name, 8),
    ),
    SACLocation(
        name=_RYNO.level_location(2),
        index=393,
        type=WEAPON_LEVEL,
        rule=WeaponLevelRule(_RYNO.name, 2),
    ),
    SACLocation(
        name=_RYNO.level_location(3),
        index=394,
        type=WEAPON_LEVEL,
        rule=WeaponLevelRule(_RYNO.name, 3),
    ),
    SACLocation(
        name=_RYNO.level_location(4),
        index=395,
        type=WEAPON_LEVEL,
        rule=WeaponLevelRule(_RYNO.name, 4),
    ),
    SACLocation(
        name=_THROWTIE.level_location(2),
        index=396,
        type=WEAPON_LEVEL,
        rule=WeaponLevelRule(_THROWTIE.name, 2),
    ),
    SACLocation(
        name=_THROWTIE.level_location(3),
        index=397,
        type=WEAPON_LEVEL,
        rule=WeaponLevelRule(_THROWTIE.name, 3),
    ),
    SACLocation(
        name=_THROWTIE.level_location(4),
        index=398,
        type=WEAPON_LEVEL,
        rule=WeaponLevelRule(_THROWTIE.name, 4),
    ),
    SACLocation(
        name=_THROWTIE.level_location(5),
        index=399,
        type=WEAPON_LEVEL,
        rule=WeaponLevelRule(_THROWTIE.name, 5),
    ),
    SACLocation(
        name=_THROWTIE.level_location(6),
        index=400,
        type=WEAPON_LEVEL,
        rule=WeaponLevelRule(_THROWTIE.name, 6),
    ),
    SACLocation(
        name=_THROWTIE.level_location(7),
        index=401,
        type=WEAPON_LEVEL,
        rule=WeaponLevelRule(_THROWTIE.name, 7),
    ),
    SACLocation(
        name=_THROWTIE.level_location(8),
        index=402,
        type=WEAPON_LEVEL,
        rule=WeaponLevelRule(_THROWTIE.name, 8),
    ),
    SACLocation(
        name=_CUFFLINK.level_location(2),
        index=403,
        type=WEAPON_LEVEL,
        rule=WeaponLevelRule(_CUFFLINK.name, 2),
    ),
    SACLocation(
        name=_CUFFLINK.level_location(3),
        index=404,
        type=WEAPON_LEVEL,
        rule=WeaponLevelRule(_CUFFLINK.name, 3),
    ),
    SACLocation(
        name=_CUFFLINK.level_location(4),
        index=405,
        type=WEAPON_LEVEL,
        rule=WeaponLevelRule(_CUFFLINK.name, 4),
    ),
    SACLocation(
        name=_CUFFLINK.level_location(5),
        index=406,
        type=WEAPON_LEVEL,
        rule=WeaponLevelRule(_CUFFLINK.name, 5),
    ),
    SACLocation(
        name=_CUFFLINK.level_location(6),
        index=407,
        type=WEAPON_LEVEL,
        rule=WeaponLevelRule(_CUFFLINK.name, 6),
    ),
    SACLocation(
        name=_CUFFLINK.level_location(7),
        index=408,
        type=WEAPON_LEVEL,
        rule=WeaponLevelRule(_CUFFLINK.name, 7),
    ),
    SACLocation(
        name=_CUFFLINK.level_location(8),
        index=409,
        type=WEAPON_LEVEL,
        rule=WeaponLevelRule(_CUFFLINK.name, 8),
    ),
    SACLocation(
        name=_TANGLEVINE.level_location(2),
        index=410,
        type=WEAPON_LEVEL,
        rule=WeaponLevelRule(_TANGLEVINE.name, 2),
    ),
    SACLocation(
        name=_TANGLEVINE.level_location(3),
        index=411,
        type=WEAPON_LEVEL,
        rule=WeaponLevelRule(_TANGLEVINE.name, 3),
    ),
    SACLocation(
        name=_TANGLEVINE.level_location(4),
        index=412,
        type=WEAPON_LEVEL,
        rule=WeaponLevelRule(_TANGLEVINE.name, 4),
    ),
    SACLocation(
        name=_TANGLEVINE.level_location(5),
        index=413,
        type=WEAPON_LEVEL,
        rule=WeaponLevelRule(_TANGLEVINE.name, 5),
    ),
    SACLocation(
        name=_TANGLEVINE.level_location(6),
        index=414,
        type=WEAPON_LEVEL,
        rule=WeaponLevelRule(_TANGLEVINE.name, 6),
    ),
    SACLocation(
        name=_TANGLEVINE.level_location(7),
        index=415,
        type=WEAPON_LEVEL,
        rule=WeaponLevelRule(_TANGLEVINE.name, 7),
    ),
    SACLocation(
        name=_TANGLEVINE.level_location(8),
        index=416,
        type=WEAPON_LEVEL,
        rule=WeaponLevelRule(_TANGLEVINE.name, 8),
    ),
    SACLocation(
        name=_HOLOKNUCKLES.level_location(2),
        index=417,
        type=WEAPON_LEVEL,
        rule=WeaponLevelRule(_HOLOKNUCKLES.name, 2),
    ),
    SACLocation(
        name=_HOLOKNUCKLES.level_location(3),
        index=418,
        type=WEAPON_LEVEL,
        rule=WeaponLevelRule(_HOLOKNUCKLES.name, 3),
    ),
    SACLocation(
        name=_HOLOKNUCKLES.level_location(4),
        index=419,
        type=WEAPON_LEVEL,
        rule=WeaponLevelRule(_HOLOKNUCKLES.name, 4),
    ),
    SACLocation(
        name=_HOLOKNUCKLES.level_location(5),
        index=420,
        type=WEAPON_LEVEL,
        rule=WeaponLevelRule(_HOLOKNUCKLES.name, 5),
    ),
    SACLocation(
        name=_HOLOKNUCKLES.level_location(6),
        index=421,
        type=WEAPON_LEVEL,
        rule=WeaponLevelRule(_HOLOKNUCKLES.name, 6),
    ),
    SACLocation(
        name=_HOLOKNUCKLES.level_location(7),
        index=422,
        type=WEAPON_LEVEL,
        rule=WeaponLevelRule(_HOLOKNUCKLES.name, 7),
    ),
    SACLocation(
        name=_HOLOKNUCKLES.level_location(8),
        index=423,
        type=WEAPON_LEVEL,
        rule=WeaponLevelRule(_HOLOKNUCKLES.name, 8),
    ),
    SACLocation(
        name=_FLAMETHROWERPEN.level_location(2),
        index=424,
        type=WEAPON_LEVEL,
        rule=WeaponLevelRule(_FLAMETHROWERPEN.name, 2),
    ),
    SACLocation(
        name=_FLAMETHROWERPEN.level_location(3),
        index=425,
        type=WEAPON_LEVEL,
        rule=WeaponLevelRule(_FLAMETHROWERPEN.name, 3),
    ),
    SACLocation(
        name=_FLAMETHROWERPEN.level_location(4),
        index=426,
        type=WEAPON_LEVEL,
        rule=WeaponLevelRule(_FLAMETHROWERPEN.name, 4),
    ),
    SACLocation(
        name=_FLAMETHROWERPEN.level_location(5),
        index=427,
        type=WEAPON_LEVEL,
        rule=WeaponLevelRule(_FLAMETHROWERPEN.name, 5),
    ),
    SACLocation(
        name=_FLAMETHROWERPEN.level_location(6),
        index=428,
        type=WEAPON_LEVEL,
        rule=WeaponLevelRule(_FLAMETHROWERPEN.name, 6),
    ),
    SACLocation(
        name=_FLAMETHROWERPEN.level_location(7),
        index=429,
        type=WEAPON_LEVEL,
        rule=WeaponLevelRule(_FLAMETHROWERPEN.name, 7),
    ),
    SACLocation(
        name=_FLAMETHROWERPEN.level_location(8),
        index=430,
        type=WEAPON_LEVEL,
        rule=WeaponLevelRule(_FLAMETHROWERPEN.name, 8),
    ),
    SACLocation(
        name=_LIGHTNINGUMBRELLA.level_location(2),
        index=431,
        type=WEAPON_LEVEL,
        rule=WeaponLevelRule(_LIGHTNINGUMBRELLA.name, 2),
    ),
    SACLocation(
        name=_LIGHTNINGUMBRELLA.level_location(3),
        index=432,
        type=WEAPON_LEVEL,
        rule=WeaponLevelRule(_LIGHTNINGUMBRELLA.name, 3),
    ),
    SACLocation(
        name=_LIGHTNINGUMBRELLA.level_location(4),
        index=433,
        type=WEAPON_LEVEL,
        rule=WeaponLevelRule(_LIGHTNINGUMBRELLA.name, 4),
    ),
    SACLocation(
        name=_LIGHTNINGUMBRELLA.level_location(5),
        index=434,
        type=WEAPON_LEVEL,
        rule=WeaponLevelRule(_LIGHTNINGUMBRELLA.name, 5),
    ),
    SACLocation(
        name=_LIGHTNINGUMBRELLA.level_location(6),
        index=435,
        type=WEAPON_LEVEL,
        rule=WeaponLevelRule(_LIGHTNINGUMBRELLA.name, 6),
    ),
    SACLocation(
        name=_LIGHTNINGUMBRELLA.level_location(7),
        index=436,
        type=WEAPON_LEVEL,
        rule=WeaponLevelRule(_LIGHTNINGUMBRELLA.name, 7),
    ),
    SACLocation(
        name=_LIGHTNINGUMBRELLA.level_location(8),
        index=437,
        type=WEAPON_LEVEL,
        rule=WeaponLevelRule(_LIGHTNINGUMBRELLA.name, 8),
    ),
)


def create_weapon_level_locations(world, menu_region):
    mode = world.options.weapon_level_checks.value
    if mode == WeaponLevelChecksOptions.OFF:
        return
    operatives = enabled_operatives(world.options)
    ng_plus = world.options.ng_plus.value
    names = {
        weapon.level_location(level)
        for weapon in WEAPONS
        if weapon.levelled and weapon.operative in operatives
        and (ng_plus or not (weapon.challenge_mode and weapon.source == Source.VENDOR))
        and (world.has_vendor or weapon.name not in VENDOR_ONLY_ITEM_NAMES)
        for level in weapon.checked_levels(mode, ng_plus)
    }
    region = Region("Weapon Levels", world.player, world.multiworld)
    region.add_locations({location.name: location.code for location in WEAPON_LEVEL_LOCATIONS
                          if location.name in names}, Location)
    menu_region.connect(region)
    world.multiworld.regions.append(region)
