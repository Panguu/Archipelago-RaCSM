from rule_builder.rules import Has, HasAll, HasAny
from worlds.sac.constants import (
    SACAlienCodeLocations,
    SACCases,
    SACClankGadgets,
    SACClankWeapons,
    SACMissionLocations,
    SACOmniKeyPuzzles,
    SACSkillPointLocations,
    SACTitaniumBoltLocations,
)

from .model import CaseRegion, SACLocation, SACLocationType

_BASE_ITEMS = (SACClankGadgets.JETBOOTS, SACClankGadgets.OMNIKEY, SACClankWeapons.THROWTIE)
_VESSUPS_SECRET_LOGIC = (Has(SACClankGadgets.THERM_OPTIC_SHADES) &
                         HasAny(SACClankWeapons.FLAMETHROWERPEN, SACClankGadgets.BLACK_OUT_PEN))
_BASE = HasAll(*_BASE_ITEMS) & HasAny(SACClankWeapons.FLAMETHROWERPEN, SACClankGadgets.BLACK_OUT_PEN)
_BASE_SHADES = _BASE & Has(SACClankGadgets.THERM_OPTIC_SHADES)

REGION = CaseRegion(SACCases.UNDERWATER_BUNKER, (
    SACLocation(
        name=SACOmniKeyPuzzles.UNDERWATER_BUNKER_1,
        index=664,
        type=SACLocationType.OMNI_KEY,
        rule=_BASE,
    ),
    SACLocation(
        name=SACOmniKeyPuzzles.UNDERWATER_BUNKER_2,
        index=678,
        type=SACLocationType.OMNI_KEY,
        rule=_BASE,
    ),
    SACLocation(
        name=SACOmniKeyPuzzles.UNDERWATER_BUNKER_3,
        index=679,
        type=SACLocationType.OMNI_KEY,
        rule=_BASE,
    ),
    SACLocation(
        name=SACOmniKeyPuzzles.UNDERWATER_BUNKER_4,
        index=680,
        type=SACLocationType.OMNI_KEY,
        rule=_BASE,
    ),
    SACLocation(
        name=SACTitaniumBoltLocations.UNDERWATER_BUNKER_1,
        index=320,
        type=SACLocationType.TITANIUM_BOLT,
        rule=_BASE,
        flag_bit=0,
    ),
    SACLocation(
        name=SACMissionLocations.UNDERWATER_BUNKER_COMPLETE,
        index=321,
        type=SACLocationType.CASE_COMPLETE,
        rule=_BASE,
    ),
    SACLocation(
        name=SACMissionLocations.UNDERWATER_BUNKER_CLANK_UNDER_GLASS,
        index=322,
        type=SACLocationType.MISSION,
        rule=_BASE,
    ),
    SACLocation(
        name=SACSkillPointLocations.UNDERWATER_BUNKER_LEET_HAXXOR,
        index=323,
        type=SACLocationType.SKILL_POINT,
        rule=_BASE,
    ),
    SACLocation(
        name=SACSkillPointLocations.UNDERWATER_BUNKER_RUST_PROOF,
        index=324,
        type=SACLocationType.SKILL_POINT,
        rule=_BASE,
    ),
    SACLocation(
        name=SACSkillPointLocations.UNDERWATER_BUNKER_IM_NOT_THERE,
        index=325,
        type=SACLocationType.SKILL_POINT,
        rule=HasAll(*_BASE_ITEMS, SACClankGadgets.BLACK_OUT_PEN),
    ),
    SACLocation(
        name=SACAlienCodeLocations.UNDERWATER_BUNKER_VESSUPS_SECRET,
        index=326,
        type=SACLocationType.ALIEN_CODE,
        rule=_VESSUPS_SECRET_LOGIC,
        flag_bit=0,
    ),
    SACLocation(
        name=SACAlienCodeLocations.UNDERWATER_BUNKER_ADAMS_SECRET,
        index=327,
        type=SACLocationType.ALIEN_CODE,
        rule=_BASE_SHADES,
        flag_bit=1,
    ),
    SACLocation(
        name=SACAlienCodeLocations.UNDERWATER_BUNKER_JEFFS_SECRET,
        index=328,
        type=SACLocationType.ALIEN_CODE,
        rule=_BASE_SHADES,
        flag_bit=2,
    ),
))
