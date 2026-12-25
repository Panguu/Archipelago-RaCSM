from worlds.sac.constants import SACCases, SACCutsceneLocations, SACMissionLocations, SACSkillPointLocations

from .model import CaseRegion, SACLocation, SACLocationType

REGION = CaseRegion(SACCases.LARGER_THAN_LIFE, (
    SACLocation(
        name=SACMissionLocations.LARGER_THAN_LIFE_COMPLETE,
        index=75,
        type=SACLocationType.CASE_COMPLETE,
    ),
    SACLocation(
        name=SACMissionLocations.LARGER_THAN_LIFE_QWARKOGRAPHY_CH_1,
        index=76,
        type=SACLocationType.MISSION,
    ),
    SACLocation(
        name=SACSkillPointLocations.LARGER_THAN_LIFE_INVERSE_NINJA_LAW,
        index=77,
        type=SACLocationType.SKILL_POINT,
    ),
    SACLocation(
        name=SACSkillPointLocations.LARGER_THAN_LIFE_BLASTER_OVERLOAD,
        index=78,
        type=SACLocationType.SKILL_POINT,
    ),
    SACLocation(
        name=SACCutsceneLocations.LARGER_THAN_LIFE_ENTER_CUTSCENE,
        index=79,
        type=SACLocationType.CUTSCENE,
    ),
    SACLocation(
        name=SACCutsceneLocations.LARGER_THAN_LIFE_GODZILLA_LAZER_BEAM,
        index=80,
        type=SACLocationType.CUTSCENE,
    ),
    SACLocation(
        name=SACCutsceneLocations.LARGER_THAN_LIFE_COMPLETE_CUTSCENE,
        index=81,
        type=SACLocationType.CUTSCENE,
    ),
))
