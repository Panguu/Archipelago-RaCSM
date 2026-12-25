from worlds.sac.constants import SACCases, SACMissionLocations, SACSkillPointLocations

from .model import CaseRegion, SACLocation, SACLocationType

REGION = CaseRegion(SACCases.HIGH_STAKES_ROOM, (
    SACLocation(
        name=SACMissionLocations.HIGH_STAKES_ROOM_COMPLETE,
        index=170,
        type=SACLocationType.CASE_COMPLETE,
    ),
    SACLocation(
        name=SACMissionLocations.HIGH_STAKES_ROOM_HIGH_RISK_VS_HIGH_STAKES,
        index=171,
        type=SACLocationType.MISSION,
    ),
    SACLocation(
        name=SACSkillPointLocations.HIGH_STAKES_ROOM_LUCKY_SEVENS,
        index=172,
        type=SACLocationType.SKILL_POINT,
    ),
    SACLocation(
        name=SACSkillPointLocations.HIGH_STAKES_ROOM_GADGEBOT_STANDS_ALONE,
        index=173,
        type=SACLocationType.SKILL_POINT,
    ),
))
