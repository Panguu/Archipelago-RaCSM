from rule_builder.rules import Has, HasAll
from worlds.sac.constants import (
    SACAlienCodeLocations,
    SACCases,
    SACClankGadgets,
    SACClankWeapons,
    SACCutsceneLocations,
    SACMissionLocations,
    SACOmniKeyPuzzles,
    SACSkillPointLocations,
    SACTitaniumBoltLocations,
)

from .model import CaseRegion, SACLocation, SACLocationType

_BASE_ITEMS = (SACClankGadgets.JETBOOTS, SACClankWeapons.TANGLEVINE)
_BASE = HasAll(*_BASE_ITEMS)
_OMNIKEY = HasAll(*_BASE_ITEMS, SACClankGadgets.OMNIKEY)

REGION = CaseRegion(SACCases.GONDOLA_ASCENT, (
    SACLocation(
        name=SACOmniKeyPuzzles.GONDOLA_ASCENT_1,
        index=659,
        type=SACLocationType.OMNI_KEY,
        rule=_OMNIKEY,
    ),
    SACLocation(
        name=SACTitaniumBoltLocations.GONDOLA_ASCENT_1,
        index=130,
        type=SACLocationType.TITANIUM_BOLT,
        rule=_BASE,
        flag_bit=0,
    ),
    SACLocation(
        name=SACMissionLocations.GONDOLA_ASCENT_COMPLETE,
        index=131,
        type=SACLocationType.CASE_COMPLETE,
        rule=_OMNIKEY,
    ),
    SACLocation(
        name=SACMissionLocations.GONDOLA_ASCENT_GET_A_LIFT,
        index=132,
        type=SACLocationType.MISSION,
        rule=_OMNIKEY,
    ),
    SACLocation(
        name=SACSkillPointLocations.GONDOLA_ASCENT_STEEL_RAIN,
        index=133,
        type=SACLocationType.SKILL_POINT,
        rule=Has(SACClankWeapons.HOLOKNUCKLES),
    ),
    SACLocation(
        name=SACCutsceneLocations.GONDOLA_ASCENT_FINISH_GONDOLA_CUTSCENE,
        index=134,
        type=SACLocationType.CUTSCENE,
        rule=_OMNIKEY,
    ),
    SACLocation(
        name=SACAlienCodeLocations.GONDOLA_ASCENT_LEVITICUS_SECRET,
        index=135,
        type=SACLocationType.ALIEN_CODE,
        rule=Has(SACClankGadgets.THERM_OPTIC_SHADES),
        flag_bit=0,
    ),
    SACLocation(
        name=SACAlienCodeLocations.GONDOLA_ASCENT_CARLS_SECRET,
        index=136,
        type=SACLocationType.ALIEN_CODE,
        rule=HasAll(*_BASE_ITEMS, SACClankGadgets.THERM_OPTIC_SHADES),
        flag_bit=1,
    ),
    SACLocation(
        name=SACAlienCodeLocations.GONDOLA_ASCENT_JESS_SECRET,
        index=137,
        type=SACLocationType.ALIEN_CODE,
        rule=HasAll(*_BASE_ITEMS, SACClankGadgets.THERM_OPTIC_SHADES),
        flag_bit=2,
    ),
))
