from rule_builder.rules import HasAll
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
from worlds.sac.rules import ProgressiveChallengeModeRule, VendorCaseRule

from .model import CaseRegion, SACLocation, SACLocationType

_BASE_ITEMS = (SACClankWeapons.CUFFLINK, SACClankWeapons.THROWTIE, SACClankGadgets.JETBOOTS)
_OMNIKEY_ITEMS = (*_BASE_ITEMS, SACClankGadgets.OMNIKEY)
_HOLOMONICLE_ITEMS = (*_OMNIKEY_ITEMS, SACClankGadgets.HOLOMONOCLE)
_BASE = HasAll(*_BASE_ITEMS)
_OMNIKEY = HasAll(*_OMNIKEY_ITEMS)
_HOLOMONICLE = HasAll(*_HOLOMONICLE_ITEMS)

_VENDOR = VendorCaseRule(SACCases.GALACTIC_BOLT_RESERVE)
_CHALLENGE_VENDOR = _VENDOR & ProgressiveChallengeModeRule()

REGION = CaseRegion(SACCases.GALACTIC_BOLT_RESERVE, (
    SACLocation(
        name=SACOmniKeyPuzzles.GALACTIC_BOLT_RESERVE_1,
        index=662,
        type=SACLocationType.OMNI_KEY,
        rule=_OMNIKEY,
    ),
    SACLocation(
        name=SACOmniKeyPuzzles.GALACTIC_BOLT_RESERVE_2,
        index=673,
        type=SACLocationType.OMNI_KEY,
        rule=_HOLOMONICLE,
    ),
    SACLocation(
        name=SACTitaniumBoltLocations.GALACTIC_BOLT_RESERVE_1,
        index=215,
        type=SACLocationType.TITANIUM_BOLT,
        rule=_BASE,
        flag_bit=0,
    ),
    SACLocation(
        name=SACTitaniumBoltLocations.GALACTIC_BOLT_RESERVE_2,
        index=216,
        type=SACLocationType.TITANIUM_BOLT,
        rule=_OMNIKEY,
        flag_bit=1,
    ),
    SACLocation(
        name=SACTitaniumBoltLocations.GALACTIC_BOLT_RESERVE_3,
        index=217,
        type=SACLocationType.TITANIUM_BOLT,
        rule=_HOLOMONICLE,
        flag_bit=2,
    ),
    SACLocation(
        name=SACMissionLocations.GALACTIC_BOLT_RESERVE_COMPLETE,
        index=218,
        type=SACLocationType.CASE_COMPLETE,
        rule=_HOLOMONICLE,
    ),
    SACLocation(
        name=SACMissionLocations.GALACTIC_BOLT_RESERVE_HARD_CURRENCY,
        index=219,
        type=SACLocationType.MISSION,
        rule=_OMNIKEY,
    ),
    SACLocation(
        name=SACMissionLocations.GALACTIC_BOLT_RESERVE_THE_BIG_HEIST,
        index=220,
        type=SACLocationType.MISSION,
        rule=_HOLOMONICLE,
    ),
    SACLocation(
        name=SACSkillPointLocations.GALACTIC_BOLT_RESERVE_WITH_INTEREST,
        index=221,
        type=SACLocationType.SKILL_POINT,
        rule=_HOLOMONICLE,
    ),
    SACLocation(
        name=SACSkillPointLocations.GALACTIC_BOLT_RESERVE_ANDROIDS_IN_DISGUISE,
        index=222,
        type=SACLocationType.SKILL_POINT,
        rule=_HOLOMONICLE,
    ),
    SACLocation(
        name=SACCutsceneLocations.GALACTIC_BOLT_RESERVE_ENTER_CUTSCENE,
        index=223,
        type=SACLocationType.CUTSCENE,
    ),
    SACLocation(
        name=SACCutsceneLocations.GALACTIC_BOLT_RESERVE_COMPLETE_CUTSCENE,
        index=224,
        type=SACLocationType.CUTSCENE,
        rule=_HOLOMONICLE,
    ),
    SACLocation(
        name=SACAlienCodeLocations.GALACTIC_BOLT_RESERVE_AVERYS_SECRET,
        index=225,
        type=SACLocationType.ALIEN_CODE,
        rule=HasAll(*_BASE_ITEMS, SACClankGadgets.THERM_OPTIC_SHADES),
        flag_bit=1,
    ),
    SACLocation(
        name=SACAlienCodeLocations.GALACTIC_BOLT_RESERVE_LESLEYS_SECRET,
        index=226,
        type=SACLocationType.ALIEN_CODE,
        rule=HasAll(*_OMNIKEY_ITEMS, SACClankGadgets.THERM_OPTIC_SHADES),
        flag_bit=0,
    ),
    SACLocation(
        name=SACAlienCodeLocations.GALACTIC_BOLT_RESERVE_DAVES_SECRET,
        index=227,
        type=SACLocationType.ALIEN_CODE,
        rule=HasAll(*_HOLOMONICLE_ITEMS, SACClankGadgets.THERM_OPTIC_SHADES),
        flag_bit=2,
    ),
    SACLocation(
        name=SACVendor.GALACTIC_BOLT_RESERVE_SHOCK_ROCKET,
        index=228,
        type=SACLocationType.VENDOR,
        rule=_VENDOR,
    ),
    SACLocation(
        name=SACVendor.GALACTIC_BOLT_RESERVE_BOLT_GRABBER,
        index=229,
        type=SACLocationType.VENDOR,
        rule=_VENDOR,
    ),
    SACLocation(
        name=SACVendor.GALACTIC_BOLT_RESERVE_TITAN_ELECTRO_ROCKET,
        index=230,
        type=SACLocationType.TITAN_VENDOR,
        rule=_CHALLENGE_VENDOR,
    ),
))
