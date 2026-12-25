from rule_builder.rules import HasAll
from worlds.sac.constants import (
    SACAlienCodeLocations,
    SACCases,
    SACClankGadgets,
    SACClankWeapons,
    SACKeycardLocations,
    SACMissionLocations,
    SACOmniKeyPuzzles,
    SACPickups,
    SACSkillPointLocations,
    SACTitaniumBoltLocations,
    SACVendor,
)
from worlds.sac.rules import ProgressiveChallengeModeRule, VendorCaseRule

from .model import CaseRegion, SACLocation, SACLocationType

_BASE_ITEMS = (SACClankWeapons.THROWTIE, SACClankGadgets.JETBOOTS)
_OMNIKEY_ITEMS = (*_BASE_ITEMS, SACClankGadgets.OMNIKEY)
_BASE_RULE = HasAll(*_BASE_ITEMS)
_OMNIKEY = HasAll(*_OMNIKEY_ITEMS)

_VENDOR = VendorCaseRule(SACCases.ASYANICA_ROOFTOPS)
_CHALLENGE_VENDOR = _VENDOR & ProgressiveChallengeModeRule()

REGION = CaseRegion(SACCases.ASYANICA_ROOFTOPS, (
    SACLocation(
        name=SACOmniKeyPuzzles.ASYANICA_ROOFTOPS_1,
        index=658,
        type=SACLocationType.OMNI_KEY,
        rule=_OMNIKEY,
    ),
    SACLocation(
        name=SACOmniKeyPuzzles.ASYANICA_ROOFTOPS_2,
        index=670,
        type=SACLocationType.OMNI_KEY,
        rule=_OMNIKEY,
    ),
    SACLocation(
        name=SACOmniKeyPuzzles.ASYANICA_ROOFTOPS_3,
        index=671,
        type=SACLocationType.OMNI_KEY,
        rule=_OMNIKEY,
    ),
    SACLocation(
        name=SACPickups.ASYANICA_ROOFTOPS_MINE_LAUNCHER,
        index=56,
        type=SACLocationType.RATCHET_WEAPON,
        rule=_OMNIKEY,
    ),
    SACLocation(
        name=SACPickups.ASYANICA_ROOFTOPS_CUFFLINK_BOMB,
        index=57,
        type=SACLocationType.CLANK_WEAPON,
        rule=_OMNIKEY,
    ),
    SACLocation(
        name=SACPickups.ASYANICA_ROOFTOPS_OMNI_KEY,
        index=58,
        type=SACLocationType.CLANK_GADGET,
        rule=_BASE_RULE,
    ),
    SACLocation(
        name=SACTitaniumBoltLocations.ASYANICA_ROOFTOPS_1,
        index=59,
        type=SACLocationType.TITANIUM_BOLT,
        rule=_BASE_RULE,
        flag_bit=0,
    ),
    SACLocation(
        name=SACMissionLocations.ASYANICA_ROOFTOPS_COMPLETE,
        index=60,
        type=SACLocationType.CASE_COMPLETE,
        rule=_BASE_RULE,
    ),
    SACLocation(
        name=SACMissionLocations.ASYANICA_ROOFTOPS_NUMBER_WOO_WORKS_FOR,
        index=61,
        type=SACLocationType.MISSION,
        rule=_OMNIKEY,
    ),
    SACLocation(
        name=SACSkillPointLocations.ASYANICA_ROOFTOPS_ROBOT_FINDS_NINJA,
        index=62,
        type=SACLocationType.SKILL_POINT,
        rule=_OMNIKEY,
    ),
    SACLocation(
        name=SACSkillPointLocations.ASYANICA_ROOFTOPS_BLACK_TIE_AFFAIR,
        index=63,
        type=SACLocationType.SKILL_POINT,
        rule=_OMNIKEY,
    ),
    SACLocation(
        name=SACSkillPointLocations.ASYANICA_ROOFTOPS_LIKE_THE_WIND,
        index=64,
        type=SACLocationType.SKILL_POINT,
        rule=_OMNIKEY,
    ),
    SACLocation(
        name=SACKeycardLocations.RED_KEYCARD,
        index=65,
        type=SACLocationType.KEYCARD,
        rule=_OMNIKEY,
    ),
    SACLocation(
        name=SACAlienCodeLocations.ASYANICA_ROOFTOPS_JHAIROS_SECRET,
        index=66,
        type=SACLocationType.ALIEN_CODE,
        rule=HasAll(*_BASE_ITEMS, SACClankGadgets.THERM_OPTIC_SHADES),
        flag_bit=0,
    ),
    SACLocation(
        name=SACAlienCodeLocations.ASYANICA_ROOFTOPS_GILBERTS_SECRET,
        index=67,
        type=SACLocationType.ALIEN_CODE,
        rule=HasAll(*_OMNIKEY_ITEMS, SACClankGadgets.THERM_OPTIC_SHADES),
        flag_bit=1,
    ),
    SACLocation(
        name=SACAlienCodeLocations.ASYANICA_ROOFTOPS_RICARDOS_SECRET,
        index=68,
        type=SACLocationType.ALIEN_CODE,
        rule=HasAll(*_OMNIKEY_ITEMS, SACClankGadgets.THERM_OPTIC_SHADES),
        flag_bit=2,
    ),
    SACLocation(
        name=SACVendor.ASYANICA_ROOFTOPS_DUAL_LACERATOR_SEEKER,
        index=69,
        type=SACLocationType.MOD_VENDOR,
        rule=_VENDOR,
    ),
    SACLocation(
        name=SACVendor.ASYANICA_ROOFTOPS_DUAL_LACERATOR_HUNTER,
        index=70,
        type=SACLocationType.MOD_VENDOR,
        rule=_VENDOR,
    ),
    SACLocation(
        name=SACVendor.ASYANICA_ROOFTOPS_DUAL_SHARD_GUN_ICE_HALO,
        index=71,
        type=SACLocationType.MOD_VENDOR,
        rule=_VENDOR,
    ),
    SACLocation(
        name=SACVendor.ASYANICA_ROOFTOPS_WALLOPER_LIGHTNING_SPEED,
        index=72,
        type=SACLocationType.MOD_VENDOR,
        rule=_VENDOR,
    ),
    SACLocation(
        name=SACVendor.ASYANICA_ROOFTOPS_PROTO_WRIST_MORTAR,
        index=73,
        type=SACLocationType.TITAN_VENDOR,
        rule=_CHALLENGE_VENDOR,
    ),
    SACLocation(
        name=SACVendor.ASYANICA_ROOFTOPS_TITAN_ORDNANCE_LAUNCHER,
        index=74,
        type=SACLocationType.TITAN_VENDOR,
        rule=_CHALLENGE_VENDOR,
    ),
))
