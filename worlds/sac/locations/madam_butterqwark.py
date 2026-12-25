from worlds.sac.constants import SACCases, SACCutsceneLocations, SACMissionLocations, SACSkillPointLocations

from .model import CaseRegion, SACLocation, SACLocationType

REGION = CaseRegion(SACCases.MADAM_BUTTERQWARK, (
    SACLocation(
        name=SACMissionLocations.MADAM_BUTTERQWARK_COMPLETE,
        index=208,
        type=SACLocationType.CASE_COMPLETE,
    ),
    SACLocation(
        name=SACMissionLocations.MADAM_BUTTERQWARK_QWARKOGRAPHY_CH_3,
        index=209,
        type=SACLocationType.MISSION,
    ),
    SACLocation(
        name=SACSkillPointLocations.MADAM_BUTTERQWARK_TWINKLE_TOES,
        index=210,
        type=SACLocationType.SKILL_POINT,
    ),
    SACLocation(
        name=SACSkillPointLocations.MADAM_BUTTERQWARK_MAGNUM_OPUS,
        index=211,
        type=SACLocationType.SKILL_POINT,
    ),
    SACLocation(
        name=SACSkillPointLocations.MADAM_BUTTERQWARK_SOLD_OUT,
        index=212,
        type=SACLocationType.SKILL_POINT,
    ),
    SACLocation(
        name=SACCutsceneLocations.MADAM_BUTTERQWARK_ENTER_CUTSCENE,
        index=213,
        type=SACLocationType.CUTSCENE,
    ),
    SACLocation(
        name=SACCutsceneLocations.MADAM_BUTTERQWARK_COMPLETE_CUTSCENE,
        index=214,
        type=SACLocationType.CUTSCENE,
    ),
))
