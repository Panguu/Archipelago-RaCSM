from dataclasses import dataclass
from enum import IntEnum

from .clank_gadgets import SACClankGadgets, SACClankWeapons, SACProgressiveClankWeapons, SACProtoWeapons
from .operatives import SACOperatives
from .options import WeaponLevelChecksOptions
from .pickups import SACPickups
from .planets import SACCases
from .vendor import SACVendor
from .weapon_mods import SACWeaponMods
from .weapon_order import WeaponSlot
from .weapons import (
    PROGRESSIVE_WRENCH,
    SACProgressiveRatchetWeapons,
    SACRatchetWeapons,
    SACRatchetWrenchWeapons,
    SACTitanWeapons,
)

WEAPON_LEVEL_NAME = "Weapon Level: {weapon_name} V{level}"


class Source(IntEnum):
    NONE = 0
    PICKUP = 1
    VENDOR = 2


@dataclass(frozen=True, kw_only=True)
class WeaponMod:
    mod_id: int
    slot: int
    name: str
    location: str | None = None
    case: str | None = None
    challenge_mode: bool = False

    @property
    def challenge_reward(self) -> bool:
        return self.location is None


@dataclass(frozen=True, kw_only=True)
class Equipment:
    name: str
    slot: WeaponSlot | None
    operative: str
    case: str | None = None
    source: Source = Source.NONE
    location: str | None = None
    challenge_mode: bool = False


@dataclass(frozen=True, kw_only=True)
class Weapon(Equipment):
    progressive: str | None = None
    titan: str | None = None
    titan_location: str | None = None
    mods: tuple[WeaponMod, ...] = ()

    @property
    def levelled(self) -> bool:
        return self.progressive is not None

    @property
    def can_titan(self) -> bool:
        return self.titan is not None

    @property
    def titan_item(self) -> str | None:
        return f"Titan Upgrade: {self.titan}" if self.can_titan else None

    def max_level(self, ng_plus: int) -> int:
        if not self.levelled:
            return 1
        return 8 if ng_plus and self.can_titan else 4

    def level(self, copies: int, ng_plus: int) -> int:
        return min(copies, self.max_level(ng_plus))

    def stages(self, ng_plus: int) -> tuple[str, ...]:
        return (self.name, *(f"{self.name} V{level}" for level in range(2, self.max_level(ng_plus) + 1)))

    def checked_levels(self, mode: int, ng_plus: int) -> tuple[int, ...]:
        candidates = {
            WeaponLevelChecksOptions.OFF: (),
            WeaponLevelChecksOptions.LEVEL_4: (4,),
            WeaponLevelChecksOptions.LEVEL_8: (8,),
            WeaponLevelChecksOptions.LEVEL_4_AND_8: (4, 8),
            WeaponLevelChecksOptions.ALL: range(2, 9),
        }[mode]
        return tuple(level for level in candidates if level <= self.max_level(ng_plus))

    def level_location(self, level: int) -> str:
        return WEAPON_LEVEL_NAME.format(weapon_name=self.name, level=level)


@dataclass(frozen=True, kw_only=True)
class Wrench(Equipment):
    progressive: str
    powers: tuple[Equipment, ...]

    @property
    def unlocks(self) -> tuple[str, ...]:
        return (self.name, *(power.name for power in self.powers))


# Ordered by item ID: Ratchet's in RATCHET_WEAPONS order, then Clank's in GADGETS_FROM_WEAPON_TABLE order.
EQUIPMENT_TABLE: tuple[Equipment, ...] = (
    Weapon(
        name=SACRatchetWeapons.SHOCKROCKET,
        slot=WeaponSlot.SHOCKROCKET,
        operative=SACOperatives.RATCHET,
        case=SACCases.GALACTIC_BOLT_RESERVE,
        source=Source.VENDOR,
        location=SACVendor.GALACTIC_BOLT_RESERVE_SHOCK_ROCKET,
        progressive=SACProgressiveRatchetWeapons.SHOCKROCKET,
        titan=SACTitanWeapons.SHOCKROCKET,
        titan_location=SACVendor.GALACTIC_BOLT_RESERVE_TITAN_ELECTRO_ROCKET,
        mods=(
            WeaponMod(
                mod_id=10,
                slot=0,
                name=SACWeaponMods.SHOCK_ROCKET_STATIC_CHARGE,
                location=SACVendor.SPACESHIP_GRAVEYARD_SHOCK_ROCKET_STATIC_CHARGE,
                case=SACCases.SPACESHIP_GRAVEYARD
                ),
            WeaponMod(
                mod_id=11,
                slot=1,
                name=SACWeaponMods.SHOCK_ROCKET_TASER,
                location=SACVendor.PRISON_BREAKOUT_SHOCK_ROCKET_TASER,
                case=SACCases.PRISON_BREAKOUT
                ),
        ),
    ),
    Weapon(
        name=SACRatchetWeapons.PLASMAWHIP,
        slot=WeaponSlot.PLASMAWHIP,
        operative=SACOperatives.RATCHET,
        case=SACCases.VENANTONIO_LABS,
        source=Source.VENDOR,
        location=SACVendor.VENANTONIO_LABS_PLASMA_WHIP,
        progressive=SACProgressiveRatchetWeapons.PLASMAWHIP,
        titan=SACTitanWeapons.PLASMAWHIP,
        titan_location=SACVendor.VENANTONIO_LABS_TITAN_PLASMA_CORD,
        mods=(
            WeaponMod(
                mod_id=16,
                slot=0,
                name=SACWeaponMods.PLASMA_WHIP_FLAME_TRAILS,
                location=SACVendor.PRISON_BREAKOUT_PLASMA_WHIP_FLAME_TRAILS,
                case=SACCases.PRISON_BREAKOUT
                ),
            WeaponMod(
                mod_id=17,
                slot=1,
                name=SACWeaponMods.PLASMA_WHIP_FIRE_SNAKE,
                location=SACVendor.SPACESHIP_GRAVEYARD_SHOCK_PLASMA_WHIP_FIRE_SNAKE,
                case=SACCases.SPACESHIP_GRAVEYARD
                ),
        ),
    ),
    Weapon(
        name=SACRatchetWeapons.PORKBOMB,
        slot=WeaponSlot.PORKBOMB,
        operative=SACOperatives.RATCHET,
        case=SACCases.HIGH_ROLLERS_CASINO,
        source=Source.VENDOR,
        location=SACVendor.HIGH_ROLLERS_CASINO_PORK_BOBM_GUN,
        progressive=SACProgressiveRatchetWeapons.PORKBOMB,
        titan=SACTitanWeapons.PORKBOMB,
        titan_location=SACVendor.HIGH_ROLLERS_CASINO_TITAN_MEAT_MORTAR,
        mods=(
            WeaponMod(
                mod_id=19,
                slot=0,
                name=SACWeaponMods.PORK_BOMB_GUN_WAR_PIGS,
                location=SACVendor.THE_SHOWERS_PORK_BOMB_GUN_WAR_PIGS,
                case=SACCases.THE_SHOWERS
                ),
            WeaponMod(
                mod_id=20,
                slot=1,
                name=SACWeaponMods.PORK_BOMB_GUN_TASTY_PIGS,
                location=SACVendor.SPACESHIP_GRAVEYARD_SHOCK_ROCKET_PORK_BOMB_GUN_TASTY_PIGS,
                case=SACCases.SPACESHIP_GRAVEYARD
                ),
        ),
    ),
    Weapon(
        name=SACRatchetWeapons.BLASTER,
        slot=WeaponSlot.BLASTER,
        operative=SACOperatives.RATCHET,
        case=SACCases.BOLTAIRE_MUSEUM,
        source=Source.PICKUP,
        location=SACPickups.BOLTAIRE_MUSEUM_DUAL_LACERATORS,
        progressive=SACProgressiveRatchetWeapons.BLASTER,
        titan=SACTitanWeapons.BLASTER,
        titan_location=SACVendor.BOLTAIRE_MUSEUM_TITAN_DUAL_VINDICATORS,
        mods=(
            WeaponMod(
                mod_id=1,
                slot=0,
                name=SACWeaponMods.DUAL_LACERATORS_SEEKER,
                location=SACVendor.ASYANICA_ROOFTOPS_DUAL_LACERATOR_SEEKER,
                case=SACCases.ASYANICA_ROOFTOPS
                ),
            WeaponMod(
                mod_id=2,
                slot=1,
                name=SACWeaponMods.DUAL_LACERATORS_HUNTER,
                location=SACVendor.ASYANICA_ROOFTOPS_DUAL_LACERATOR_HUNTER,
                case=SACCases.ASYANICA_ROOFTOPS
                ),
        ),
    ),
    Weapon(
        name=SACRatchetWeapons.SHARDGUN,
        slot=WeaponSlot.SHARDGUN,
        operative=SACOperatives.RATCHET,
        case=SACCases.MAX_SECURITY_CELLS,
        source=Source.PICKUP,
        location=SACPickups.MAX_SECURITY_CELLS_SHARDGUN,
        progressive=SACProgressiveRatchetWeapons.SHARDGUN,
        titan=SACTitanWeapons.SHARDGUN,
        titan_location=SACVendor.MAX_SECURITY_CELLS_TITAN_SHARD_CANNON,
        mods=(
            WeaponMod(
                mod_id=4,
                slot=0,
                name=SACWeaponMods.SHARD_GUN_ICY_HALO,
                location=SACVendor.ASYANICA_ROOFTOPS_DUAL_SHARD_GUN_ICE_HALO,
                case=SACCases.ASYANICA_ROOFTOPS
                ),
            WeaponMod(
                mod_id=5,
                slot=1,
                name=SACWeaponMods.SHARD_GUN_CHARGE_UP
                ),
        ),
    ),
    Weapon(
        name=SACRatchetWeapons.BEEMINEGLOVE,
        slot=WeaponSlot.BEEMINEGLOVE,
        operative=SACOperatives.RATCHET,
        case=SACCases.AZCOTAL_ALLEY,
        source=Source.PICKUP,
        location=SACPickups.AZCOTAL_ALLEY_BEE_MINE_MK_II,
        progressive=SACProgressiveRatchetWeapons.BEEMINEGLOVE,
        titan=SACTitanWeapons.BEEMINEGLOVE,
        titan_location=SACVendor.AZCOTAL_ALLEY_TITAN_KILLER_BEE_MINE,
        mods=(
            WeaponMod(
                mod_id=7,
                slot=0,
                name=SACWeaponMods.BEE_MINE_MK_II_EXPLOSIVE_NATURE,
                location=SACVendor.AZCOTAL_ALLEY_BEE_MINE_MK_II_EXPLOSIVE_NATURE,
                case=SACCases.AZCOTAL_ALLEY
                ),
            WeaponMod(
                mod_id=8,
                slot=1,
                name=SACWeaponMods.BEE_MINE_MK_II_KILLER_HONEY,
                location=SACVendor.HIGH_ROLLERS_CASINO_BEE_MINE_MK_II_KILLER_HONEY,
                case=SACCases.HIGH_ROLLERS_CASINO
                ),
        ),
    ),
    Weapon(
        name=SACRatchetWeapons.WALLOPER,
        slot=WeaponSlot.WALLOPER,
        operative=SACOperatives.RATCHET,
        case=SACCases.MAX_SECURITY_CELLS,
        source=Source.PICKUP,
        location=SACPickups.MAX_SECURITY_CELLS_WALLOPER,
        progressive=SACProgressiveRatchetWeapons.WALLOPER,
        titan=SACTitanWeapons.WALLOPER,
        titan_location=SACVendor.MAX_SECURITY_CELLS_TITAN_MARAUDER,
        mods=(
            WeaponMod(
                mod_id=13,
                slot=0,
                name=SACWeaponMods.WALLOPER_LIGHTNING_SPEED,
                location=SACVendor.ASYANICA_ROOFTOPS_WALLOPER_LIGHTNING_SPEED,
                case=SACCases.ASYANICA_ROOFTOPS
                ),
            WeaponMod(
                mod_id=14,
                slot=1,
                name=SACWeaponMods.WALLOPER_EARTHQUAKE
                ),
        ),
    ),
    Weapon(
        name=SACRatchetWeapons.MINELAUNCHER,
        slot=WeaponSlot.MINELAUNCHER,
        operative=SACOperatives.RATCHET,
        case=SACCases.ASYANICA_ROOFTOPS,
        source=Source.PICKUP,
        location=SACPickups.ASYANICA_ROOFTOPS_MINE_LAUNCHER,
        progressive=SACProgressiveRatchetWeapons.MINELAUNCHER,
        titan=SACTitanWeapons.MINELAUNCHER,
        titan_location=SACVendor.ASYANICA_ROOFTOPS_TITAN_ORDNANCE_LAUNCHER,
        mods=(
            WeaponMod(
                mod_id=22,
                slot=0,
                name=SACWeaponMods.MINE_LAUNCHER_ORDNANCE,
                location=SACVendor.AZCOTAL_ALLEY_MINE_LAUNCHER_ORDNANCE,
                case=SACCases.AZCOTAL_ALLEY
                ),
            WeaponMod(
                mod_id=23,
                slot=1,
                name=SACWeaponMods.MINE_LAUNCHER_PERSISTENCE,
                location=SACVendor.AZCOTAL_ALLEY_MINE_LAUNCHER_PERSISTENCE,
                case=SACCases.AZCOTAL_ALLEY
                ),
        ),
    ),
    Equipment(
        name=SACRatchetWeapons.RATCHETPDA,
        slot=WeaponSlot.RATCHETPDA,
        operative=SACOperatives.RATCHET,
    ),
    Equipment(
        name=SACRatchetWeapons.BOLTTRANSFER,
        slot=WeaponSlot.BOLTTRANSFER,
        operative=SACOperatives.RATCHET,
    ),
    Weapon(
        name=SACRatchetWeapons.RYNO,
        slot=WeaponSlot.RYNO,
        operative=SACOperatives.RATCHET,
        case=SACCases.BOLTAIRE_MUSEUM,
        source=Source.VENDOR,
        location=SACVendor.CHALLENGE_MODE_RYNO,
        challenge_mode=True,
        progressive=SACProgressiveRatchetWeapons.RYNO,
    ),
    Equipment(
        name=SACClankGadgets.CLANKPDA,
        slot=WeaponSlot.CLANKPDA,
        operative=SACOperatives.CLANK,
        case=SACCases.AZCOTAL_ALLEY,
        source=Source.VENDOR,
        location=SACVendor.AZCOTAL_ALLEY_AGENCY_PDA,
    ),
    Equipment(
        name=SACClankGadgets.JETBOOTS,
        slot=WeaponSlot.JETBOOTS,
        operative=SACOperatives.CLANK,
        source=Source.PICKUP,
        location=SACPickups.BOLTAIRE_MUSEUM_JET_BOOTS,
    ),
    Equipment(
        name=SACClankGadgets.OMNIKEY,
        slot=WeaponSlot.OMNIKEY,
        operative=SACOperatives.CLANK,
        source=Source.PICKUP,
        location=SACPickups.ASYANICA_ROOFTOPS_OMNI_KEY,
    ),
    Equipment(
        name=SACClankGadgets.HYPNOWATCH,
        slot=WeaponSlot.HYPNOWATCH,
        operative=SACOperatives.CLANK,
        case=SACCases.HIGH_ROLLERS_CASINO,
        source=Source.VENDOR,
        location=SACVendor.HIGH_ROLLERS_CASINO_HYPNO_WATCH,
    ),
    Equipment(
        name=SACClankGadgets.HOLOMONOCLE,
        slot=WeaponSlot.HOLOMONOCLE,
        operative=SACOperatives.CLANK,
        source=Source.PICKUP,
        location=SACPickups.HIGH_ROLLERS_CASINO_HOLO_MONOCLE,
    ),
    Equipment(
        name=SACClankGadgets.BOLTGRABBER,
        slot=WeaponSlot.BOLTGRABBER,
        operative=SACOperatives.CLANK,
        case=SACCases.GALACTIC_BOLT_RESERVE,
        source=Source.VENDOR,
        location=SACVendor.GALACTIC_BOLT_RESERVE_BOLT_GRABBER,
    ),
    Weapon(
        name=SACClankWeapons.THROWTIE,
        slot=WeaponSlot.THROWTIE,
        operative=SACOperatives.CLANK,
        case=SACCases.BOLTAIRE_MUSEUM,
        source=Source.PICKUP,
        location=SACPickups.BOLTAIRE_MUSEUM_TIE_A_RANG,
        progressive=SACProgressiveClankWeapons.THROWTIE,
        titan=SACProtoWeapons.THROWTIE,
        titan_location=SACVendor.BOLTAIRE_MUSEUM_PROTO_WHIRLWIND_THROWTIE,
    ),
    Weapon(
        name=SACClankWeapons.CUFFLINK,
        slot=WeaponSlot.CUFFLINK,
        operative=SACOperatives.CLANK,
        case=SACCases.ASYANICA_ROOFTOPS,
        source=Source.PICKUP,
        location=SACPickups.ASYANICA_ROOFTOPS_CUFFLINK_BOMB,
        progressive=SACProgressiveClankWeapons.CUFFLINK,
        titan=SACProtoWeapons.CUFFLINK,
        titan_location=SACVendor.ASYANICA_ROOFTOPS_PROTO_WRIST_MORTAR,
    ),
    Weapon(
        name=SACClankWeapons.TANGLEVINE,
        slot=WeaponSlot.TANGLEVINE,
        operative=SACOperatives.CLANK,
        case=SACCases.AZCOTAL_ALLEY,
        source=Source.PICKUP,
        location=SACPickups.AZCOTAL_ALLEY_TANGLEVINE_CARNATION,
        progressive=SACProgressiveClankWeapons.TANGLEVINE,
        titan=SACProtoWeapons.TANGLEVINE,
        titan_location=SACVendor.AZCOTAL_ALLEY_PROTO_KUDZU_TANGLE,
    ),
    Weapon(
        name=SACClankWeapons.FLAMETHROWERPEN,
        slot=WeaponSlot.FLAMETHROWERPEN,
        operative=SACOperatives.CLANK,
        case=SACCases.VENANTONIO_LABS,
        source=Source.PICKUP,
        location=SACPickups.VENANTONIO_LABS_BLOWTORCH_BRIEFCASE,
        progressive=SACProgressiveClankWeapons.FLAMETHROWERPEN,
        titan=SACProtoWeapons.FLAMETHROWERPEN,
        titan_location=SACVendor.VENANTONIO_LABS_PROTO_HELLFIRE_HAVERSACK,
        mods=(
            WeaponMod(
                mod_id=25,
                slot=0,
                name=SACWeaponMods.BLOWTORCH_BRIEFCASE_MOLTEN_BOLT,
                location=SACVendor.CHALLENGE_MODE_BLOWTORCH_BRIEFCASE_MOLTEN_BOLT,
                case=SACCases.VENANTONIO_LABS,
                challenge_mode=True
                ),
        ),
    ),
    Weapon(
        name=SACClankWeapons.HOLOKNUCKLES,
        slot=WeaponSlot.HOLOKNUCKLES,
        operative=SACOperatives.CLANK,
        case=SACCases.BOLTAIRE_MUSEUM,
        source=Source.VENDOR,
        location=SACVendor.BOLTAIRE_MUSEUM_HOLO_KNUCKLES,
        progressive=SACProgressiveClankWeapons.HOLOKNUCKLES,
        titan=SACProtoWeapons.HOLOKNUCKLES,
        titan_location=SACVendor.BOLTAIRE_MUSEUM_CLANK_PROTO_HARDLIGHT_FIST,
    ),
    Weapon(
        name=SACClankWeapons.SUPERKICK,
        slot=WeaponSlot.SUPERKICK,
        operative=SACOperatives.CLANK,
        case=SACCases.BOLTAIRE_MUSEUM,
        source=Source.VENDOR,
        location=SACVendor.BOLTAIRE_MUSEUM_CLANK_FU_KICK,
    ),
    Weapon(
        name=SACClankWeapons.KICKBLAST,
        slot=WeaponSlot.KICKBLAST,
        operative=SACOperatives.CLANK,
        case=SACCases.VENANTONIO_LABS,
        source=Source.VENDOR,
        location=SACVendor.VENANTONIO_LABS_CLANK_FU_HOT_FOOT,
    ),
    Weapon(
        name=SACClankWeapons.LIGHTNINGUMBRELLA,
        slot=WeaponSlot.LIGHTNINGUMBRELLA,
        operative=SACOperatives.CLANK,
        case=SACCases.VENANTONIO_LABS,
        source=Source.VENDOR,
        location=SACVendor.VENANTONIO_LABS_THUNDERSTORM_UMBRELLA,
        progressive=SACProgressiveClankWeapons.LIGHTNINGUMBRELLA,
        titan=SACProtoWeapons.LIGHTNINGUMBRELLA,
        titan_location=SACVendor.VENANTONIO_LABS_PROTO_LIGHTNING_ROD,
        mods=(
            WeaponMod(
                mod_id=28,
                slot=0,
                name=SACWeaponMods.THUNDERSTORM_UMBRELLA_XENOS_CAPACITOR,
                location=SACVendor.CHALLENGE_MODE_THUNDERSTORM_UMBRELLA_XENOS_CAPACITOR,
                case=SACCases.VENANTONIO_LABS,
                challenge_mode=True
                ),
            WeaponMod(
                mod_id=29,
                slot=1,
                name=SACWeaponMods.THUNDERSTORM_UMBRELLA_THUNDERCLOUD,
                location=SACVendor.CHALLENGE_MODE_THUNDERSTORM_UMBRELLA_THUNDERCLOUD,
                case=SACCases.VENANTONIO_LABS,
                challenge_mode=True
                ),
        ),
    ),
    Weapon(
        name=SACClankWeapons.KICKSPLOSION,
        slot=WeaponSlot.KICKSPLOSION,
        operative=SACOperatives.CLANK,
        case=SACCases.BOLTAIRE_MUSEUM,
        source=Source.VENDOR,
        location=SACVendor.CHALLENGE_MODE_HOT_FOOT_21_BETA,
        challenge_mode=True,
    ),
    Equipment(
        name=SACClankGadgets.BLACK_OUT_PEN,
        slot=WeaponSlot.FOUNTAINPEN,
        operative=SACOperatives.CLANK,
        source=Source.PICKUP,
        location=SACPickups.BOLTAIRE_MUSEUM_BLACKOUT_PEN,
    ),
    Equipment(
        name=SACClankGadgets.THERM_OPTIC_SHADES,
        slot=WeaponSlot.SUNGLASSES,
        operative=SACOperatives.CLANK,
        source=Source.PICKUP,
        location=SACPickups.BOLTAIRE_MUSEUM_THERM_OPTIC_SHADES,
        challenge_mode=True,
    ),
)

WRENCH = Wrench(
    name=SACRatchetWrenchWeapons.WRENCH,
    slot=None,
    operative=SACOperatives.RATCHET,
    progressive=PROGRESSIVE_WRENCH,
    powers=(
        Equipment(
            name=SACRatchetWrenchWeapons.FIREBOMBWRENCHMOD,
            slot=WeaponSlot.WRENCHPOWER_FIREBOMB,
            operative=SACOperatives.RATCHET
            ),
        Equipment(
            name=SACRatchetWrenchWeapons.TRIPLEWAVEWRENCHMOD,
            slot=WeaponSlot.WRENCHPOWER_TRIPLEWAVE,
            operative=SACOperatives.RATCHET
            ),
        Equipment(
            name=SACRatchetWrenchWeapons.SHOCKCRYSTALWRENCHMOD,
            slot=WeaponSlot.WRENCHPOWER_CRYSTALLIX,
            operative=SACOperatives.RATCHET
            ),
        Equipment(
            name=SACRatchetWrenchWeapons.WILDBURSTWRENCHMOD,
            slot=WeaponSlot.WRENCHPOWER_WILDBURST,
            operative=SACOperatives.RATCHET
            ),
    ),
)

EQUIPMENT: tuple[Equipment, ...] = (*EQUIPMENT_TABLE, WRENCH, *WRENCH.powers)
WEAPONS: tuple[Weapon, ...] = tuple(item for item in EQUIPMENT if isinstance(item, Weapon))
WEAPON_MODS: tuple[WeaponMod, ...] = tuple(sorted(
    (mod for weapon in WEAPONS for mod in weapon.mods), key=lambda mod: mod.mod_id,
))

EQUIPMENT_BY_NAME: dict[str, Equipment] = {item.name: item for item in EQUIPMENT}
EQUIPMENT_BY_SLOT: dict[WeaponSlot, Equipment] = {item.slot: item for item in EQUIPMENT if item.slot}
WEAPONS_BY_PROGRESSIVE: dict[str, Weapon] = {weapon.progressive: weapon for weapon in WEAPONS if weapon.levelled}
MOD_WEAPON: dict[str, Weapon] = {mod.name: weapon for weapon in WEAPONS for mod in weapon.mods}

VENDOR_ITEMS: tuple[Equipment, ...] = tuple(
    sorted((item for item in EQUIPMENT if item.source == Source.VENDOR), key=lambda item: item.slot)
)
_VENDOR_MODS = tuple(mod for mod in WEAPON_MODS if not mod.challenge_reward)
_TITAN_WEAPONS = tuple(weapon for weapon in WEAPONS if weapon.can_titan)

VENDOR_CASES: dict[str, str] = {
    **{item.location: item.case for item in VENDOR_ITEMS},
    **{mod.location: mod.case for mod in _VENDOR_MODS},
    **{weapon.titan_location: weapon.case for weapon in _TITAN_WEAPONS},
}
VENDOR_ROW_CASES: dict[tuple[int, int], str] = {
    **{(0, item.slot): item.case for item in VENDOR_ITEMS},
    **{(3, mod.mod_id): mod.case for mod in _VENDOR_MODS},
    **{(4, weapon.slot): weapon.case for weapon in _TITAN_WEAPONS},
}


def enabled_mods(characters, ng_plus):
    return tuple(mod for mod in WEAPON_MODS
                 if not mod.challenge_reward
                 and MOD_WEAPON[mod.name].operative in characters
                 and (not mod.challenge_mode or ng_plus > 0))


def enabled_challenge_mods(characters):
    return tuple(mod for mod in WEAPON_MODS
                 if mod.challenge_reward and MOD_WEAPON[mod.name].operative in characters)
