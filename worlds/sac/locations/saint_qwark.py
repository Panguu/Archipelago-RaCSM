from worlds.sac.constants import (
    SACCases,
    SACCutsceneLocations,
    SACKeycardLocations,
    SACMissionLocations,
    SACSkillPointLocations,
)

from .model import CaseRegion, SACLocation, SACLocationType

REGION = CaseRegion(SACCases.SAINT_QWARK, (
    SACLocation(
        name=SACMissionLocations.SAINT_QWARK_COMPLETE,
        index=269,
        type=SACLocationType.CASE_COMPLETE,
    ),
    SACLocation(
        name=SACMissionLocations.SAINT_QWARK_QWARKOGRAPHY_CH_4,
        index=270,
        type=SACLocationType.MISSION,
    ),
    SACLocation(
        name=SACSkillPointLocations.SAINT_QWARK_PUNCHY,
        index=271,
        type=SACLocationType.SKILL_POINT,
    ),
    SACLocation(
        name=SACSkillPointLocations.SAINT_QWARK_SOUR_VICTORY,
        index=272,
        type=SACLocationType.SKILL_POINT,
    ),
    SACLocation(
        name=SACCutsceneLocations.SAINT_QWARK_ENTERE_CUTSCENE,
        index=273,
        type=SACLocationType.CUTSCENE,
    ),
    SACLocation(
        name=SACKeycardLocations.YELLOW_KEYCARD,
        index=274,
        type=SACLocationType.KEYCARD,
    ),
))
