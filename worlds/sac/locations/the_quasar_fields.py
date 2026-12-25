from worlds.sac.constants import SACCases, SACMissionLocations, SACSkillPointLocations

from .model import CaseRegion, SACLocation, SACLocationType

REGION = CaseRegion(SACCases.THE_QUASAR_FIELDS, (
    SACLocation(
        name=SACMissionLocations.THE_QUASAR_FIELDS_COMPLETE,
        index=275,
        type=SACLocationType.CASE_COMPLETE,
    ),
    SACLocation(
        name=SACMissionLocations.THE_QUASAR_FIELDS_ESCAPE_THE_KUDZU,
        index=276,
        type=SACLocationType.MISSION,
    ),
    SACLocation(
        name=SACSkillPointLocations.THE_QUASAR_FIELDS_MIN_MAXING,
        index=277,
        type=SACLocationType.SKILL_POINT,
    ),
    SACLocation(
        name=SACSkillPointLocations.THE_QUASAR_FIELDS_KILL_THE_ROCK,
        index=278,
        type=SACLocationType.SKILL_POINT,
    ),
))
