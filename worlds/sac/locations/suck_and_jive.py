from worlds.sac.constants import SACCases, SACCutsceneLocations, SACMissionLocations, SACSkillPointLocations

from .model import CaseRegion, SACLocation, SACLocationType

REGION = CaseRegion(SACCases.SUCK_AND_JIVE, (
    SACLocation(
        name=SACMissionLocations.SUCK_AND_JIVE_COMPLETE,
        index=138,
        type=SACLocationType.CASE_COMPLETE,
    ),
    SACLocation(
        name=SACMissionLocations.SUCK_AND_JIVE_QWARKOGRAPHY_THE_GAMBLIN_YEARS,
        index=139,
        type=SACLocationType.MISSION,
    ),
    SACLocation(
        name=SACSkillPointLocations.SUCK_AND_JIVE_CARD_PICKUP,
        index=140,
        type=SACLocationType.SKILL_POINT,
    ),
    SACLocation(
        name=SACSkillPointLocations.SUCK_AND_JIVE_DRESS_FOR_SUCCESS,
        index=141,
        type=SACLocationType.SKILL_POINT,
    ),
    SACLocation(
        name=SACCutsceneLocations.SUCK_AND_JIVE_DEFEAT_JACK_CUTSCENE,
        index=142,
        type=SACLocationType.CUTSCENE,
    ),
))
