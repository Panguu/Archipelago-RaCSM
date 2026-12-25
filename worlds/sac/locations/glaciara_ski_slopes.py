from worlds.sac.constants import SACCases, SACMissionLocations, SACSkillPointLocations, SACSpecialChallengeLocations

from .model import CaseRegion, SACLocation, SACLocationType

REGION = CaseRegion(SACCases.GLACIARA_SKI_SLOPES, (
    SACLocation(
        name=SACSpecialChallengeLocations.GLACIARA_SKI_SLOPES_VEHICLE_VILLA_ESCAPE,
        index=87,
        type=SACLocationType.SPECIAL_CHALLENGE,
    ),
    SACLocation(
        name=SACSpecialChallengeLocations.GLACIARA_SKI_SLOPES_VEHICLE_BLACK_DIAMOND,
        index=88,
        type=SACLocationType.SPECIAL_CHALLENGE,
    ),
    SACLocation(
        name=SACSpecialChallengeLocations.GLACIARA_SKI_SLOPES_VEHICLE_GO_FOR_THE_GOLD,
        index=89,
        type=SACLocationType.SPECIAL_CHALLENGE,
    ),
    SACLocation(
        name=SACMissionLocations.GLACIARA_SKI_SLOPES_COMPLETE,
        index=90,
        type=SACLocationType.CASE_COMPLETE,
    ),
    SACLocation(
        name=SACMissionLocations.GLACIARA_SKI_SLOPES_BLACK_DIAMOND_OF_DOOM,
        index=91,
        type=SACLocationType.MISSION,
    ),
    SACLocation(
        name=SACMissionLocations.GLACIARA_SKI_SLOPES_PRO_BOARDING,
        index=92,
        type=SACLocationType.MISSION,
    ),
    SACLocation(
        name=SACSkillPointLocations.GLACIARA_SKI_SLOPES_BLACK_DIAMOND,
        index=93,
        type=SACLocationType.SKILL_POINT,
    ),
    SACLocation(
        name=SACSkillPointLocations.GLACIARA_SKI_SLOPES_SMOOTH_MOVES,
        index=94,
        type=SACLocationType.SKILL_POINT,
    ),
    SACLocation(
        name=SACSkillPointLocations.GLACIARA_SKI_SLOPES_RINGLEADER,
        index=95,
        type=SACLocationType.SKILL_POINT,
    ),
))
