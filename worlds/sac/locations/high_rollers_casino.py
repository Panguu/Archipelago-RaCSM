from rule_builder.rules import Has, HasAll, True_
from worlds.sac.constants import (
    SACAlienCodeLocations,
    SACCases,
    SACClankGadgets,
    SACClankWeapons,
    SACCutsceneLocations,
    SACMissionLocations,
    SACOmniKeyPuzzles,
    SACPickups,
    SACSkillPointLocations,
    SACTitaniumBoltLocations,
    SACVendor,
)
from worlds.sac.rules import ProgressiveChallengeModeRule, VendorCaseRule

from .model import CaseRegion, SACLocation, SACLocationType

_BASE = Has(SACClankGadgets.HOLOMONOCLE)
_complete = HasAll(SACClankGadgets.HOLOMONOCLE, SACClankWeapons.CUFFLINK)

_VENDOR = VendorCaseRule(SACCases.HIGH_ROLLERS_CASINO)
_CHALLENGE_VENDOR = _VENDOR & ProgressiveChallengeModeRule()

REGION = CaseRegion(SACCases.HIGH_ROLLERS_CASINO, (
    SACLocation(
        name=SACOmniKeyPuzzles.HIGH_ROLLERS_CASINO_1,
        index=660,
        type=SACLocationType.OMNI_KEY,
        rule=HasAll(SACClankGadgets.HOLOMONOCLE, SACClankGadgets.OMNIKEY),
    ),
    SACLocation(
        name=SACPickups.HIGH_ROLLERS_CASINO_HOLO_MONOCLE,
        index=143,
        type=SACLocationType.CLANK_GADGET,
    ),
    SACLocation(
        name=SACTitaniumBoltLocations.HIGH_ROLLERS_CASINO_1,
        index=144,
        type=SACLocationType.TITANIUM_BOLT,
        rule=HasAll(SACClankGadgets.HOLOMONOCLE, SACClankGadgets.OMNIKEY),
        flag_bit=0,
    ),
    SACLocation(
        name=SACMissionLocations.HIGH_ROLLERS_CASINO_COMPLETE,
        index=145,
        type=SACLocationType.CASE_COMPLETE,
        rule=_complete,
    ),
    SACLocation(
        name=SACMissionLocations.HIGH_ROLLERS_CASINO_EXPLORE_PARADISE,
        index=146,
        type=SACLocationType.MISSION,
        rule=_BASE,
    ),
    SACLocation(
        name=SACMissionLocations.HIGH_ROLLERS_CASINO_PARADISE_EXPLOITED,
        index=147,
        type=SACLocationType.MISSION,
        rule=_complete,
    ),
    SACLocation(
        name=SACSkillPointLocations.HIGH_ROLLERS_CASINO_BEAT_THE_HOUSE,
        index=148,
        type=SACLocationType.SKILL_POINT,
        rule=_BASE,
    ),
    SACLocation(
        name=SACCutsceneLocations.HIGH_ROLLERS_CASINO_ENTER_CUTSCENE,
        index=149,
        type=SACLocationType.CUTSCENE,
        rule=True_(),
    ),
    SACLocation(
        name=SACCutsceneLocations.HIGH_ROLLERS_CASINO_COMPLETE_CUTSCENE,
        index=150,
        type=SACLocationType.CUTSCENE,
        rule=_complete,
    ),
    SACLocation(
        name=SACAlienCodeLocations.HIGH_ROLLERS_CASINO_COLINS_SECRET,
        index=151,
        type=SACLocationType.ALIEN_CODE,
        rule=Has(SACClankGadgets.THERM_OPTIC_SHADES),
        flag_bit=0,
    ),
    SACLocation(
        name=SACAlienCodeLocations.HIGH_ROLLERS_CASINO_SHANES_SECRET,
        index=152,
        type=SACLocationType.ALIEN_CODE,
        rule=HasAll(SACClankGadgets.HOLOMONOCLE, SACClankGadgets.THERM_OPTIC_SHADES),
        flag_bit=1,
    ),
    SACLocation(
        name=SACAlienCodeLocations.HIGH_ROLLERS_CASINO_THE_PING_PONG_SECRET,
        index=153,
        type=SACLocationType.ALIEN_CODE,
        rule=HasAll(SACClankGadgets.HOLOMONOCLE, SACClankGadgets.THERM_OPTIC_SHADES),
        flag_bit=2,
    ),
    SACLocation(
        name=SACVendor.HIGH_ROLLERS_CASINO_HYPNO_WATCH,
        index=154,
        type=SACLocationType.VENDOR,
        rule=_VENDOR,
    ),
    SACLocation(
        name=SACVendor.HIGH_ROLLERS_CASINO_PORK_BOBM_GUN,
        index=155,
        type=SACLocationType.VENDOR,
        rule=_VENDOR,
    ),
    SACLocation(
        name=SACVendor.HIGH_ROLLERS_CASINO_BEE_MINE_MK_II_KILLER_HONEY,
        index=156,
        type=SACLocationType.MOD_VENDOR,
        rule=_VENDOR,
    ),
    SACLocation(
        name=SACVendor.HIGH_ROLLERS_CASINO_TITAN_MEAT_MORTAR,
        index=157,
        type=SACLocationType.TITAN_VENDOR,
        rule=_CHALLENGE_VENDOR,
    ),
))
