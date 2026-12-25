from rule_builder.rules import Has, HasAll
from worlds.sac.constants import (
    SACAlienCodeLocations,
    SACCases,
    SACClankGadgets,
    SACClankWeapons,
    SACCutsceneLocations,
    SACMissionLocations,
    SACOmniKeyPuzzles,
    SACSkillPointLocations,
    SACTitaniumBoltLocations,
    SACVendor,
)
from worlds.sac.rules import HasProjectileWeapon, VendorCaseRule

from .model import CaseRegion, SACLocation, SACLocationType

_TANGLE_ITEMS = (SACClankGadgets.JETBOOTS, SACClankGadgets.OMNIKEY, SACClankWeapons.TANGLEVINE)
_BASE = Has(SACClankGadgets.JETBOOTS) & HasProjectileWeapon()
_TANGLE = HasAll(*_TANGLE_ITEMS) & HasProjectileWeapon()

_VENDOR = VendorCaseRule(SACCases.SPACESHIP_GRAVEYARD)

REGION = CaseRegion(
    SACCases.SPACESHIP_GRAVEYARD,
    (
        SACLocation(
            name=SACOmniKeyPuzzles.SPACESHIP_GRAVEYARD_1,
            index=663,
            type=SACLocationType.OMNI_KEY,
            rule=_BASE & Has(SACClankGadgets.OMNIKEY),
        ),
        SACLocation(
            name=SACOmniKeyPuzzles.SPACESHIP_GRAVEYARD_2,
            index=674,
            type=SACLocationType.OMNI_KEY,
            rule=_TANGLE,
        ),
        SACLocation(
            name=SACOmniKeyPuzzles.SPACESHIP_GRAVEYARD_3,
            index=675,
            type=SACLocationType.OMNI_KEY,
            rule=_TANGLE,
        ),
        SACLocation(
            name=SACOmniKeyPuzzles.SPACESHIP_GRAVEYARD_4,
            index=676,
            type=SACLocationType.OMNI_KEY,
            rule=_TANGLE,
        ),
        SACLocation(
            name=SACOmniKeyPuzzles.SPACESHIP_GRAVEYARD_5,
            index=677,
            type=SACLocationType.OMNI_KEY,
            rule=_TANGLE,
        ),
        SACLocation(
            name=SACTitaniumBoltLocations.SPACESHIP_GRAVEYARD_1,
            index=254,
            type=SACLocationType.TITANIUM_BOLT,
            rule=_BASE,
            flag_bit=0,
        ),
        SACLocation(
            name=SACTitaniumBoltLocations.SPACESHIP_GRAVEYARD_2,
            index=255,
            type=SACLocationType.TITANIUM_BOLT,
            rule=HasAll(SACClankGadgets.JETBOOTS, SACClankWeapons.THROWTIE, SACClankGadgets.OMNIKEY)
            & HasProjectileWeapon(),
            flag_bit=2,
        ),
        SACLocation(
            name=SACTitaniumBoltLocations.SPACESHIP_GRAVEYARD_3,
            index=256,
            type=SACLocationType.TITANIUM_BOLT,
            rule=_TANGLE,
            flag_bit=1,
        ),
        SACLocation(
            name=SACTitaniumBoltLocations.SPACESHIP_GRAVEYARD_4,
            index=257,
            type=SACLocationType.TITANIUM_BOLT,
            rule=_TANGLE,
            flag_bit=3,
        ),
        SACLocation(
            name=SACMissionLocations.SPACESHIP_GRAVEYARD_COMPLETE,
            index=258,
            type=SACLocationType.CASE_COMPLETE,
            rule=_TANGLE,
        ),
        SACLocation(
            name=SACMissionLocations.SPACESHIP_GRAVEYARD_TRACKING_THE_KINGPIN,
            index=259,
            type=SACLocationType.MISSION,
            rule=_TANGLE,
        ),
        SACLocation(
            name=SACSkillPointLocations.SPACESHIP_GRAVEYARD_DELICACY_SOMEWHERE,
            index=260,
            type=SACLocationType.SKILL_POINT,
            rule=_TANGLE,
        ),
        SACLocation(
            name=SACSkillPointLocations.SPACESHIP_GRAVEYARD_REVENANT,
            index=261,
            type=SACLocationType.SKILL_POINT,
            rule=HasAll(*_TANGLE_ITEMS, SACClankGadgets.HOLOMONOCLE) & HasProjectileWeapon(),
        ),
        SACLocation(
            name=SACCutsceneLocations.SPACESHIP_GRAVEYARD_COMPLETE_CUTSCENE,
            index=262,
            type=SACLocationType.CUTSCENE,
            rule=_TANGLE,
        ),
        SACLocation(
            name=SACAlienCodeLocations.SPACESHIP_GRAVEYARD_MATTS_SECRET,
            index=263,
            type=SACLocationType.ALIEN_CODE,
            rule=HasAll(SACClankGadgets.JETBOOTS, SACClankGadgets.THERM_OPTIC_SHADES) & HasProjectileWeapon(),
            flag_bit=0,
        ),
        SACLocation(
            name=SACAlienCodeLocations.SPACESHIP_GRAVEYARD_KENS_SECRET,
            index=264,
            type=SACLocationType.ALIEN_CODE,
            rule=HasAll(*_TANGLE_ITEMS, SACClankGadgets.THERM_OPTIC_SHADES) & HasProjectileWeapon(),
            flag_bit=1,
        ),
        SACLocation(
            name=SACAlienCodeLocations.SPACESHIP_GRAVEYARD_JAREDS_SECRET,
            index=265,
            type=SACLocationType.ALIEN_CODE,
            rule=HasAll(*_TANGLE_ITEMS, SACClankGadgets.THERM_OPTIC_SHADES) & HasProjectileWeapon(),
            flag_bit=2,
        ),
        SACLocation(
            name=SACVendor.SPACESHIP_GRAVEYARD_SHOCK_ROCKET_PORK_BOMB_GUN_TASTY_PIGS,
            index=266,
            type=SACLocationType.MOD_VENDOR,
            rule=_VENDOR,
        ),
        SACLocation(
            name=SACVendor.SPACESHIP_GRAVEYARD_SHOCK_ROCKET_STATIC_CHARGE,
            index=267,
            type=SACLocationType.MOD_VENDOR,
            rule=_VENDOR,
        ),
        SACLocation(
            name=SACVendor.SPACESHIP_GRAVEYARD_SHOCK_PLASMA_WHIP_FIRE_SNAKE,
            index=268,
            type=SACLocationType.MOD_VENDOR,
            rule=_VENDOR,
        ),
    ),
)
