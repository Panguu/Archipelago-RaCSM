from rule_builder.rules import Has, HasAll
from worlds.sac.constants import (
    SACAlienCodeLocations,
    SACCases,
    SACClankGadgets,
    SACClankWeapons,
    SACCutsceneLocations,
    SACMissionLocations,
    SACOmniKeyPuzzles,
    SACPickups,
    SACSkillPointLocations,
    SACTitaniumBoltLocations,
    SACVendor,
)
from worlds.sac.rules import ProgressiveChallengeModeRule, VendorCaseRule

from .model import CaseRegion, SACLocation, SACLocationType

_BASE_ITEMS = (SACClankWeapons.CUFFLINK, SACClankGadgets.OMNIKEY)
_BRIEFCASE_ITEMS = (SACClankWeapons.FLAMETHROWERPEN, SACClankWeapons.CUFFLINK)
_BRIEFCASE_JETBOOTS_ITEMS = (*_BRIEFCASE_ITEMS, SACClankGadgets.JETBOOTS)
_BASE = HasAll(*_BASE_ITEMS)
_BRIEFCASE_PATH = HasAll(*_BRIEFCASE_ITEMS)
_BRIEFCASE_JETBOOTS = HasAll(*_BRIEFCASE_JETBOOTS_ITEMS)
_FINISH = HasAll(*_BRIEFCASE_JETBOOTS_ITEMS, SACClankGadgets.OMNIKEY)

_VENDOR = VendorCaseRule(SACCases.VENANTONIO_LABS)
_CHALLENGE_VENDOR = _VENDOR & ProgressiveChallengeModeRule()

REGION = CaseRegion(SACCases.VENANTONIO_LABS, (
    SACLocation(
        name=SACOmniKeyPuzzles.VENANTONIO_LABS_1,
        index=661,
        type=SACLocationType.OMNI_KEY,
        rule=_BASE,
    ),
    SACLocation(
        name=SACOmniKeyPuzzles.VENANTONIO_LABS_2,
        index=672,
        type=SACLocationType.OMNI_KEY,
        rule=_FINISH,
    ),
    SACLocation(
        name=SACPickups.VENANTONIO_LABS_BLOWTORCH_BRIEFCASE,
        index=174,
        type=SACLocationType.CLANK_WEAPON,
        rule=_BASE,
    ),
    SACLocation(
        name=SACTitaniumBoltLocations.VENANTONIO_LABS_1,
        index=175,
        type=SACLocationType.TITANIUM_BOLT,
        rule=HasAll(*_BASE_ITEMS, SACClankWeapons.FLAMETHROWERPEN),
        flag_bit=0,
    ),
    SACLocation(
        name=SACTitaniumBoltLocations.VENANTONIO_LABS_2,
        index=176,
        type=SACLocationType.TITANIUM_BOLT,
        rule=_BRIEFCASE_JETBOOTS,
        flag_bit=1,
    ),
    SACLocation(
        name=SACMissionLocations.VENANTONIO_LABS_COMPLETE,
        index=177,
        type=SACLocationType.CASE_COMPLETE,
        rule=_FINISH,
    ),
    SACLocation(
        name=SACMissionLocations.VENANTONIO_LABS_CRASHING_THE_PARTY,
        index=178,
        type=SACLocationType.MISSION,
        rule=_FINISH,
    ),
    SACLocation(
        name=SACMissionLocations.VENANTONIO_LABS_OUT_OF_THE_FRYING_PAN,
        index=179,
        type=SACLocationType.MISSION,
        rule=_FINISH,
    ),
    SACLocation(
        name=SACSkillPointLocations.VENANTONIO_LABS_ALL_SLIME_MUST_BURN,
        index=180,
        type=SACLocationType.SKILL_POINT,
        rule=HasAll(*_BASE_ITEMS, SACClankWeapons.FLAMETHROWERPEN),
    ),
    SACLocation(
        name=SACSkillPointLocations.VENANTONIO_LABS_RAMMING_SPEED,
        index=181,
        type=SACLocationType.SKILL_POINT,
        rule=_BRIEFCASE_PATH,
    ),
    SACLocation(
        name=SACCutsceneLocations.VENANTONIO_LABS_ENTER_CUTSCENE,
        index=182,
        type=SACLocationType.CUTSCENE,
    ),
    SACLocation(
        name=SACCutsceneLocations.VENANTONIO_LABS_OPEN_GREEN_DOOR_CUTSCENE,
        index=183,
        type=SACLocationType.CUTSCENE,
    ),
    SACLocation(
        name=SACCutsceneLocations.VENANTONIO_LABS_COMPLETE_CUTSCENE,
        index=184,
        type=SACLocationType.CUTSCENE,
        rule=_FINISH,
    ),
    SACLocation(
        name=SACAlienCodeLocations.VENANTONIO_LABS_GERARDS_SECRET,
        index=185,
        type=SACLocationType.ALIEN_CODE,
        rule=Has(SACClankGadgets.THERM_OPTIC_SHADES),
        flag_bit=0,
    ),
    SACLocation(
        name=SACAlienCodeLocations.VENANTONIO_LABS_ALEXS_SECRET,
        index=186,
        type=SACLocationType.ALIEN_CODE,
        rule=HasAll(*_BRIEFCASE_JETBOOTS_ITEMS, SACClankGadgets.THERM_OPTIC_SHADES),
        flag_bit=1,
    ),
    SACLocation(
        name=SACAlienCodeLocations.VENANTONIO_LABS_HAROONS_SECRET,
        index=187,
        type=SACLocationType.ALIEN_CODE,
        rule=HasAll(*_BRIEFCASE_JETBOOTS_ITEMS, SACClankGadgets.THERM_OPTIC_SHADES),
        flag_bit=2,
    ),
    SACLocation(
        name=SACVendor.VENANTONIO_LABS_PLASMA_WHIP,
        index=188,
        type=SACLocationType.VENDOR,
        rule=_VENDOR,
    ),
    SACLocation(
        name=SACVendor.VENANTONIO_LABS_CLANK_FU_HOT_FOOT,
        index=189,
        type=SACLocationType.VENDOR,
        rule=_VENDOR,
    ),
    SACLocation(
        name=SACVendor.VENANTONIO_LABS_THUNDERSTORM_UMBRELLA,
        index=190,
        type=SACLocationType.VENDOR,
        rule=_VENDOR,
    ),
    SACLocation(
        name=SACVendor.VENANTONIO_LABS_PROTO_LIGHTNING_ROD,
        index=191,
        type=SACLocationType.TITAN_VENDOR,
        rule=_CHALLENGE_VENDOR,
    ),
    SACLocation(
        name=SACVendor.VENANTONIO_LABS_PROTO_HELLFIRE_HAVERSACK,
        index=192,
        type=SACLocationType.TITAN_VENDOR,
        rule=_CHALLENGE_VENDOR,
    ),
    SACLocation(
        name=SACVendor.VENANTONIO_LABS_TITAN_PLASMA_CORD,
        index=193,
        type=SACLocationType.TITAN_VENDOR,
        rule=_CHALLENGE_VENDOR,
    ),
    SACLocation(
        name=SACVendor.CHALLENGE_MODE_BLOWTORCH_BRIEFCASE_MOLTEN_BOLT,
        index=194,
        type=SACLocationType.MOD_VENDOR,
        rule=_CHALLENGE_VENDOR,
    ),
    SACLocation(
        name=SACVendor.CHALLENGE_MODE_THUNDERSTORM_UMBRELLA_XENOS_CAPACITOR,
        index=195,
        type=SACLocationType.MOD_VENDOR,
        rule=_CHALLENGE_VENDOR,
    ),
    SACLocation(
        name=SACVendor.CHALLENGE_MODE_THUNDERSTORM_UMBRELLA_THUNDERCLOUD,
        index=196,
        type=SACLocationType.MOD_VENDOR,
        rule=_CHALLENGE_VENDOR,
    ),
))
