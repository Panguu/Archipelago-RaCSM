from worlds.sac.constants import SACCases, SACCutsceneLocations, SACMissionLocations, SACSkillPointLocations

from .model import CaseRegion, SACLocation, SACLocationType

REGION = CaseRegion(SACCases.A_FICTION_FULL_OF_DOLLARS, (
    SACLocation(
        name=SACMissionLocations.A_FICTION_FULL_OF_DOLLARS_COMPLETE,
        index=306,
        type=SACLocationType.CASE_COMPLETE,
    ),
    SACLocation(
        name=SACMissionLocations.A_FICTION_FULL_OF_DOLLARS_QWARKOGRAPHY_CH_5,
        index=307,
        type=SACLocationType.MISSION,
    ),
    SACLocation(
        name=SACSkillPointLocations.A_FICTION_FULL_OF_DOLLARS_CLEANS_POOLS_TOO,
        index=308,
        type=SACLocationType.SKILL_POINT,
    ),
    SACLocation(
        name=SACSkillPointLocations.A_FICTION_FULL_OF_DOLLARS_PERFECT_MIRROR,
        index=309,
        type=SACLocationType.SKILL_POINT,
    ),
    SACLocation(
        name=SACCutsceneLocations.A_FICTION_FULL_OF_DOLLARS_ENTER_CUTSCENE,
        index=310,
        type=SACLocationType.CUTSCENE,
    ),
    SACLocation(
        name=SACCutsceneLocations.A_FICTION_FULL_OF_DOLLARS_COMPLETE_CUTSCENE,
        index=311,
        type=SACLocationType.CUTSCENE,
    ),
))
