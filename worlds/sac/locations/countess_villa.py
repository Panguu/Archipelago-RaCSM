from worlds.sac.constants import SACCases, SACCutsceneLocations, SACMissionLocations, SACSkillPointLocations

from .model import CaseRegion, SACLocation, SACLocationType

REGION = CaseRegion(SACCases.COUNTESS_VILLA, (
    SACLocation(
        name=SACMissionLocations.COUNTESS_VILLA_COMPLETE,
        index=82,
        type=SACLocationType.CASE_COMPLETE,
    ),
    SACLocation(
        name=SACMissionLocations.COUNTESS_VILLA_TANGO_OF_100_SORROWS,
        index=83,
        type=SACLocationType.MISSION,
    ),
    SACLocation(
        name=SACSkillPointLocations.COUNTESS_VILLA_PERFECT_TANGO,
        index=84,
        type=SACLocationType.SKILL_POINT,
    ),
    SACLocation(
        name=SACCutsceneLocations.COUNTESS_VILLA_ENTER_THE_MANSION,
        index=85,
        type=SACLocationType.CUTSCENE,
    ),
    SACLocation(
        name=SACCutsceneLocations.COUNTESS_VILLA_COMPLETE_DANCE_CUTSCENE,
        index=86,
        type=SACLocationType.CUTSCENE,
    ),
))
