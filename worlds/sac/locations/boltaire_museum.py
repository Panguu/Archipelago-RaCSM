from rule_builder.rules import Has, HasAll, HasAny
from worlds.sac.constants import (
    SACAlienCodeLocations,
    SACCases,
    SACClankGadgets,
    SACClankWeapons,
    SACCutsceneLocations,
    SACMissionLocations,
    SACPickups,
    SACSkillPointLocations,
    SACTitaniumBoltLocations,
    SACVendor,
)
from worlds.sac.rules import ProgressiveChallengeModeRule, VendorCaseRule

from .model import CaseRegion, SACLocation, SACLocationType

_FINISH_MISSION = HasAll(SACClankGadgets.BLACK_OUT_PEN, SACClankGadgets.JETBOOTS)
_REACH_INSIDE_MUSEUM = Has(SACClankGadgets.BLACK_OUT_PEN) & HasAny(SACClankGadgets.JETBOOTS, SACClankWeapons.THROWTIE)


_VENDOR = VendorCaseRule(SACCases.BOLTAIRE_MUSEUM)
_CHALLENGE_VENDOR = _VENDOR & ProgressiveChallengeModeRule()

REGION = CaseRegion(
    SACCases.BOLTAIRE_MUSEUM,
    (
        SACLocation(
            name=SACPickups.BOLTAIRE_MUSEUM_DUAL_LACERATORS,
            index=0,
            type=SACLocationType.RATCHET_WEAPON,
            rule=Has(SACClankGadgets.BLACK_OUT_PEN),
        ),
        SACLocation(
            name=SACPickups.BOLTAIRE_MUSEUM_TIE_A_RANG,
            index=1,
            type=SACLocationType.CLANK_WEAPON,
        ),
        SACLocation(
            name=SACPickups.BOLTAIRE_MUSEUM_JET_BOOTS,
            index=2,
            type=SACLocationType.CLANK_GADGET,
            rule=_FINISH_MISSION,
        ),
        SACLocation(
            name=SACPickups.BOLTAIRE_MUSEUM_BLACKOUT_PEN,
            index=3,
            type=SACLocationType.GADGET_PICKUP,
        ),
        SACLocation(
            name=SACPickups.BOLTAIRE_MUSEUM_THERM_OPTIC_SHADES,
            index=4,
            type=SACLocationType.GADGET_PICKUP,
            rule=ProgressiveChallengeModeRule(),
        ),
        SACLocation(
            name=SACTitaniumBoltLocations.BOLTAIRE_MUSEUM_1,
            index=5,
            type=SACLocationType.TITANIUM_BOLT,
            rule=Has(SACClankGadgets.JETBOOTS),
            flag_bit=0,
        ),
        SACLocation(
            name=SACTitaniumBoltLocations.BOLTAIRE_MUSEUM_2,
            index=6,
            type=SACLocationType.TITANIUM_BOLT,
            rule=HasAll(SACClankGadgets.JETBOOTS, SACClankGadgets.BLACK_OUT_PEN),
            flag_bit=1,
        ),
        SACLocation(
            name=SACMissionLocations.BOLTAIRE_MUSEUM_COMPLETE,
            index=7,
            type=SACLocationType.CASE_COMPLETE,
            rule=_FINISH_MISSION,
        ),
        SACLocation(
            name=SACMissionLocations.BOLTAIRE_MUSEUM_ESCAPE_THE_RAVINE,
            index=8,
            type=SACLocationType.MISSION,
        ),
        SACLocation(
            name=SACMissionLocations.BOLTAIRE_MUSEUM_GET_INSIDE_THE_MUSEUM,
            index=9,
            type=SACLocationType.MISSION,
        ),
        SACLocation(
            name=SACMissionLocations.BOLTAIRE_MUSEUM_NOT_THE_GUIDED_TOUR,
            index=10,
            type=SACLocationType.MISSION,
            rule=_FINISH_MISSION,
        ),
        SACLocation(
            name=SACSkillPointLocations.BOLTAIRE_MUSEUM_FURIOUS_FISTS,
            index=11,
            type=SACLocationType.SKILL_POINT,
            rule=_FINISH_MISSION,
        ),
        SACLocation(
            name=SACSkillPointLocations.BOLTAIRE_MUSEUM_SILENT_NIGHT,
            index=12,
            type=SACLocationType.SKILL_POINT,
            rule=_FINISH_MISSION,
        ),
        SACLocation(
            name=SACCutsceneLocations.BOLTAIRE_MUSEUM_ENTER_CUTSCENE,
            index=13,
            type=SACLocationType.CUTSCENE,
        ),
        SACLocation(
            name=SACAlienCodeLocations.BOLTAIRE_MUSEUM_THE_LEGENDS,
            index=14,
            type=SACLocationType.ALIEN_CODE,
            rule=Has(SACClankGadgets.THERM_OPTIC_SHADES),
            flag_bit=1,
        ),
        SACLocation(
            name=SACAlienCodeLocations.BOLTAIRE_MUSEUM_RONNS_SECRET,
            index=15,
            type=SACLocationType.ALIEN_CODE,
            rule=HasAll(SACClankGadgets.BLACK_OUT_PEN, SACClankGadgets.THERM_OPTIC_SHADES),
            flag_bit=0,
        ),
        SACLocation(
            name=SACAlienCodeLocations.BOLTAIRE_MUSEUM_BENS_SECRET,
            index=16,
            type=SACLocationType.ALIEN_CODE,
            rule=_REACH_INSIDE_MUSEUM & Has(SACClankGadgets.THERM_OPTIC_SHADES),
            flag_bit=2,
        ),
        SACLocation(
            name=SACVendor.BOLTAIRE_MUSEUM_HOLO_KNUCKLES,
            index=17,
            type=SACLocationType.VENDOR,
            rule=_VENDOR,
        ),
        SACLocation(
            name=SACVendor.BOLTAIRE_MUSEUM_CLANK_FU_KICK,
            index=18,
            type=SACLocationType.VENDOR,
            rule=_VENDOR,
        ),
        SACLocation(
            name=SACVendor.BOLTAIRE_MUSEUM_PROTO_WHIRLWIND_THROWTIE,
            index=19,
            type=SACLocationType.TITAN_VENDOR,
            rule=_CHALLENGE_VENDOR,
        ),
        SACLocation(
            name=SACVendor.BOLTAIRE_MUSEUM_CLANK_PROTO_HARDLIGHT_FIST,
            index=20,
            type=SACLocationType.TITAN_VENDOR,
            rule=_CHALLENGE_VENDOR,
        ),
        SACLocation(
            name=SACVendor.BOLTAIRE_MUSEUM_TITAN_DUAL_VINDICATORS,
            index=21,
            type=SACLocationType.TITAN_VENDOR,
            rule=_CHALLENGE_VENDOR,
        ),
        SACLocation(
            name=SACVendor.CHALLENGE_MODE_RYNO,
            index=22,
            type=SACLocationType.VENDOR,
            rule=_CHALLENGE_VENDOR,
        ),
        SACLocation(
            name=SACVendor.CHALLENGE_MODE_HOT_FOOT_21_BETA,
            index=23,
            type=SACLocationType.VENDOR,
            rule=_CHALLENGE_VENDOR,
        ),
    ),
)
