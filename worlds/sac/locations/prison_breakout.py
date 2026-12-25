from rule_builder.rules import Has
from worlds.sac.constants import (
    SACCases,
    SACCutsceneLocations,
    SACMissionLocations,
    SACRatchetChallengeLocations,
    SACRatchetWeapons,
    SACSkillPointLocations,
    SACTitaniumBoltLocations,
    SACVendor,
)
from worlds.sac.rules import VendorCaseRule

from .model import CaseRegion, SACLocation, SACLocationType

_VENDOR = VendorCaseRule(SACCases.PRISON_BREAKOUT)

REGION = CaseRegion(SACCases.PRISON_BREAKOUT, (
    SACLocation(
        name=SACRatchetChallengeLocations.PRISON_BREAKOUT_CATCH_AS_CATCH_CAN,
        index=279,
        type=SACLocationType.RATCHET_CHALLENGE,
    ),
    SACLocation(
        name=SACRatchetChallengeLocations.PRISON_BREAKOUT_AMOEBOID_ON_A_POLE,
        index=280,
        type=SACLocationType.RATCHET_CHALLENGE,
    ),
    SACLocation(
        name=SACRatchetChallengeLocations.PRISON_BREAKOUT_IRON_MAN,
        index=281,
        type=SACLocationType.RATCHET_CHALLENGE,
    ),
    SACLocation(
        name=SACRatchetChallengeLocations.PRISON_BREAKOUT_TRIPLE_THREAT,
        index=282,
        type=SACLocationType.RATCHET_CHALLENGE,
    ),
    SACLocation(
        name=SACRatchetChallengeLocations.PRISON_BREAKOUT_MEGA_CHALLENGE_BATTLE_ROYAL,
        index=283,
        type=SACLocationType.RATCHET_CHALLENGE,
    ),
    SACLocation(
        name=SACTitaniumBoltLocations.PRISON_BREAKOUT_1,
        index=284,
        type=SACLocationType.TITANIUM_BOLT,
        flag_bit=0,
    ),
    SACLocation(
        name=SACMissionLocations.PRISON_BREAKOUT_COMPLETE,
        index=285,
        type=SACLocationType.CASE_COMPLETE,
    ),
    SACLocation(
        name=SACMissionLocations.PRISON_BREAKOUT_THE_GREAT_ESCAPE,
        index=286,
        type=SACLocationType.MISSION,
    ),
    SACLocation(
        name=SACMissionLocations.PRISON_BREAKOUT_AND_NOW_JUSTICE_FOR_ALL,
        index=287,
        type=SACLocationType.MISSION,
    ),
    SACLocation(
        name=SACSkillPointLocations.PRISON_BREAKOUT_WHIP_IT_GOOD,
        index=288,
        type=SACLocationType.SKILL_POINT,
        rule=Has(SACRatchetWeapons.PLASMAWHIP),
    ),
    SACLocation(
        name=SACSkillPointLocations.PRISON_BREAKOUT_HANGING_JUDGE,
        index=289,
        type=SACLocationType.SKILL_POINT,
    ),
    SACLocation(
        name=SACCutsceneLocations.PRISON_BREAKOUT_ENTER_CUTSCENE,
        index=290,
        type=SACLocationType.CUTSCENE,
    ),
    SACLocation(
        name=SACVendor.PRISON_BREAKOUT_SHOCK_ROCKET_TASER,
        index=291,
        type=SACLocationType.MOD_VENDOR,
        rule=_VENDOR,
    ),
    SACLocation(
        name=SACVendor.PRISON_BREAKOUT_PLASMA_WHIP_FLAME_TRAILS,
        index=292,
        type=SACLocationType.MOD_VENDOR,
        rule=_VENDOR,
    ),
))
