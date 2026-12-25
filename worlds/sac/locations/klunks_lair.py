from worlds.sac.constants import SACCases, SACCutsceneLocations, SACMissionLocations, SACSkillPointLocations

from .model import CaseRegion, SACLocation, SACLocationType

REGION = CaseRegion(SACCases.KLUNKS_LAIR, (
    SACLocation(
        name=SACMissionLocations.KLUNKS_LAIR_COMPLETE,
        index=329,
        type=SACLocationType.CASE_COMPLETE,
    ),
    SACLocation(
        name=SACMissionLocations.KLUNKS_LAIR_ALL_THE_MARBLES,
        index=330,
        type=SACLocationType.MISSION,
    ),
    SACLocation(
        name=SACSkillPointLocations.KLUNKS_LAIR_TURN_THE_TABLES,
        index=331,
        type=SACLocationType.SKILL_POINT,
    ),
    SACLocation(
        name=SACSkillPointLocations.KLUNKS_LAIR_PRETTY_GOOD_LIKENESS,
        index=332,
        type=SACLocationType.SKILL_POINT,
    ),
    SACLocation(
        name=SACCutsceneLocations.KLUNKS_LAIR_ENTERE_CUTSCENE,
        index=333,
        type=SACLocationType.CUTSCENE,
    ),
    SACLocation(
        name=SACCutsceneLocations.KLUNKS_LAIR_MID_FIGHT_CUTSCENE_FOR_ROBO_RATCHET,
        index=334,
        type=SACLocationType.CUTSCENE,
    ),
    SACLocation(
        name=SACCutsceneLocations.KLUNKS_LAIR_COMPLETE_CUTSCENE,
        index=335,
        type=SACLocationType.CUTSCENE,
    ),
    SACLocation(
        name=SACCutsceneLocations.KLUNKS_LAIR_HIGH_IMPACT_GAMES_CUTSCENE_WITH_GIANT_CLANK,
        index=336,
        type=SACLocationType.CUTSCENE,
    ),
))
