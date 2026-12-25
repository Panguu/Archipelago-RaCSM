from worlds.sac.constants import (
    SACCases,
    SACCutsceneLocations,
    SACGadgetbotChallengeLocations,
    SACMissionLocations,
    SACSkillPointLocations,
)

from .model import CaseRegion, SACLocation, SACLocationType

REGION = CaseRegion(SACCases.BULKHEAD_LOCK, (
    SACLocation(
        name=SACGadgetbotChallengeLocations.BULKHEAD_LOCK_KNOCKIN_ON_KLUNKS_DOOR,
        index=312,
        type=SACLocationType.GADGETBOT_CHALLENGE,
    ),
    SACLocation(
        name=SACGadgetbotChallengeLocations.BULKHEAD_LOCK_MISSION_POSSIBLE,
        index=313,
        type=SACLocationType.GADGETBOT_CHALLENGE,
    ),
    SACLocation(
        name=SACMissionLocations.BULKHEAD_LOCK_COMPLETE,
        index=314,
        type=SACLocationType.CASE_COMPLETE,
    ),
    SACLocation(
        name=SACMissionLocations.BULKHEAD_LOCK_UNDERWATER_BASE,
        index=315,
        type=SACLocationType.MISSION,
    ),
    SACLocation(
        name=SACMissionLocations.BULKHEAD_LOCK_LOCKED_DOOR,
        index=316,
        type=SACLocationType.MISSION,
    ),
    SACLocation(
        name=SACMissionLocations.BULKHEAD_LOCK_INSULT_TO_INJURY,
        index=317,
        type=SACLocationType.MISSION,
    ),
    SACLocation(
        name=SACSkillPointLocations.BULKHEAD_LOCK_CEREAL_DECODER_RING,
        index=318,
        type=SACLocationType.SKILL_POINT,
    ),
    SACLocation(
        name=SACCutsceneLocations.BULKHEAD_LOCK_ENTER_CUTSCENE,
        index=319,
        type=SACLocationType.CUTSCENE,
    ),
))
