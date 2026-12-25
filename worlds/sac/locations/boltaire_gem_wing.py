from worlds.sac.constants import SACCases, SACCutsceneLocations, SACMissionLocations, SACSkillPointLocations

from .model import CaseRegion, SACLocation, SACLocationType

REGION = CaseRegion(SACCases.BOLTAIRE_GEM_WING, (
    SACLocation(
        name=SACMissionLocations.BOLTAIRE_GEM_WING_COMPLETE,
        index=24,
        type=SACLocationType.CASE_COMPLETE,
    ),
    SACLocation(
        name=SACMissionLocations.BOLTAIRE_GEM_WING_THE_NIGHT_FOX,
        index=25,
        type=SACLocationType.MISSION,
    ),
    SACLocation(
        name=SACSkillPointLocations.BOLTAIRE_GEM_WING_PYRRHIC_VICTORY,
        index=26,
        type=SACLocationType.SKILL_POINT,
    ),
    SACLocation(
        name=SACSkillPointLocations.BOLTAIRE_GEM_WING_TRIPLE_PLATINUM,
        index=27,
        type=SACLocationType.SKILL_POINT,
    ),
    SACLocation(
        name=SACCutsceneLocations.BOLTAIRE_GEM_WING_COMPLETE_CASE_CUTSCENE,
        index=28,
        type=SACLocationType.CUTSCENE,
    ),
))
