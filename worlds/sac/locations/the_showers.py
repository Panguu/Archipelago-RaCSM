from worlds.sac.constants import (
    SACCases,
    SACCutsceneLocations,
    SACMissionLocations,
    SACRatchetChallengeLocations,
    SACSkillPointLocations,
    SACTitaniumBoltLocations,
    SACVendor,
)
from worlds.sac.rules import ProgressiveWrenchRule, VendorCaseRule

from .model import CaseRegion, SACLocation, SACLocationType

_VENDOR = VendorCaseRule(SACCases.THE_SHOWERS)

REGION = CaseRegion(SACCases.THE_SHOWERS, (
    SACLocation(
        name=SACRatchetChallengeLocations.THE_SHOWERS_NO_GOOD_DEED_GOES_UNPUNISHED,
        index=241,
        type=SACLocationType.RATCHET_CHALLENGE,
    ),
    SACLocation(
        name=SACRatchetChallengeLocations.THE_SHOWERS_COVER_YOUR_SHAME,
        index=242,
        type=SACLocationType.RATCHET_CHALLENGE,
    ),
    SACLocation(
        name=SACRatchetChallengeLocations.THE_SHOWERS_DIDNT_NEED_TO_SEE_THAT,
        index=243,
        type=SACLocationType.RATCHET_CHALLENGE,
    ),
    SACLocation(
        name=SACRatchetChallengeLocations.THE_SHOWERS_ITS_A_DRY_HEAT,
        index=244,
        type=SACLocationType.RATCHET_CHALLENGE,
    ),
    SACLocation(
        name=SACRatchetChallengeLocations.THE_SHOWERS_MEGA_CHALLENGE_SHOWER,
        index=245,
        type=SACLocationType.RATCHET_CHALLENGE,
    ),
    SACLocation(
        name=SACTitaniumBoltLocations.THE_SHOWERS_1,
        index=246,
        type=SACLocationType.TITANIUM_BOLT,
        flag_bit=0,
    ),
    SACLocation(
        name=SACMissionLocations.THE_SHOWERS_COMPLETE,
        index=247,
        type=SACLocationType.CASE_COMPLETE,
    ),
    SACLocation(
        name=SACMissionLocations.THE_SHOWERS_PLUMBING_TROUBLES,
        index=248,
        type=SACLocationType.MISSION,
    ),
    SACLocation(
        name=SACMissionLocations.THE_SHOWERS_RUB_A_DUB_DEATH,
        index=249,
        type=SACLocationType.MISSION,
    ),
    SACLocation(
        name=SACSkillPointLocations.THE_SHOWERS_RUBA_DUB_CLUB,
        index=250,
        type=SACLocationType.SKILL_POINT,
        rule=ProgressiveWrenchRule(),
    ),
    SACLocation(
        name=SACSkillPointLocations.THE_SHOWERS_MODESTY,
        index=251,
        type=SACLocationType.SKILL_POINT,
    ),
    SACLocation(
        name=SACCutsceneLocations.THE_SHOWERS_ENTER_CUTSCENE,
        index=252,
        type=SACLocationType.CUTSCENE,
    ),
    SACLocation(
        name=SACVendor.THE_SHOWERS_PORK_BOMB_GUN_WAR_PIGS,
        index=253,
        type=SACLocationType.MOD_VENDOR,
        rule=_VENDOR,
    ),
))
