from collections.abc import Callable, Iterable
from dataclasses import dataclass, replace
from enum import Enum, auto
from typing import TYPE_CHECKING

from rule_builder.rules import Rule
from worlds.sac.constants import (
    BASE_ID,
    CASE_NAME_TO_OPERATIVE,
    CASE_NAME_TO_PLANET,
    EQUIPMENT,
    SKILL_POINTS_BY_LOCATION,
    SACOperatives,
    Source,
)
from worlds.sac.constants.options import MissionsOptions, OmnikeyOptions
from worlds.sac.rules import enabled_operatives

if TYPE_CHECKING:
    from worlds.sac.options import SecretAgentClankOptions
    from worlds.sac.world import SecretAgentClankWorld


_NG_PLUS_VENDOR_LOCATIONS = frozenset(item.location for item in EQUIPMENT
                                      if item.challenge_mode and item.source == Source.VENDOR)
_NG_PLUS_PICKUP_LOCATIONS = frozenset(item.location for item in EQUIPMENT
                                      if item.challenge_mode and item.source == Source.PICKUP)


class SACLocationType(Enum):
    RATCHET_WEAPON = auto()
    CLANK_WEAPON = auto()
    CLANK_GADGET = auto()
    GADGET_PICKUP = auto()
    GADGETBOT_CHALLENGE = auto()
    SPECIAL_CHALLENGE = auto()
    RATCHET_CHALLENGE = auto()
    TITANIUM_BOLT = auto()
    CASE_COMPLETE = auto()
    MISSION = auto()
    SKILL_POINT = auto()
    CUTSCENE = auto()
    KEYCARD = auto()
    ALIEN_CODE = auto()
    VENDOR = auto()
    TITAN_VENDOR = auto()
    MOD_VENDOR = auto()
    WEAPON_LEVEL = auto()
    NANOTECH = auto()
    STEALTH_TAKEDOWN = auto()
    OMNI_KEY = auto()
    TREEHOUSE_CHALLENGE = auto()


_REGION_TYPE_ORDER: tuple[SACLocationType, ...] = (
    SACLocationType.RATCHET_WEAPON, SACLocationType.CLANK_WEAPON, SACLocationType.CLANK_GADGET,
    SACLocationType.GADGET_PICKUP, SACLocationType.GADGETBOT_CHALLENGE, SACLocationType.SPECIAL_CHALLENGE,
    SACLocationType.RATCHET_CHALLENGE, SACLocationType.TITANIUM_BOLT, SACLocationType.CASE_COMPLETE,
    SACLocationType.MISSION, SACLocationType.SKILL_POINT, SACLocationType.CUTSCENE,
    SACLocationType.KEYCARD, SACLocationType.ALIEN_CODE,
    SACLocationType.VENDOR, SACLocationType.MOD_VENDOR, SACLocationType.TITAN_VENDOR,
    SACLocationType.OMNI_KEY,
)


@dataclass(frozen=True, slots=True)
class SACLocation:
    name: str
    index: int
    type: SACLocationType
    rule: "Rule | Callable[[SecretAgentClankWorld], Rule] | None" = None
    case: str | None = None
    flag_bit: int | None = None

    @property
    def code(self) -> int:
        return BASE_ID + self.index

    def resolve_rule(self, world: "SecretAgentClankWorld") -> "Rule | None":
        return self.rule if self.rule is None or isinstance(self.rule, Rule) else self.rule(world)

    def available(self, options: "SecretAgentClankOptions") -> bool:
        """Whether this location exists at all under the given options (the category toggles)."""
        match self.type:
            case SACLocationType.TREEHOUSE_CHALLENGE:
                return (bool(options.treehouse_ratchet_challenges)
                        and SACOperatives.RATCHET in enabled_operatives(options))
            case SACLocationType.OMNI_KEY:
                return options.omni_key_options.value == OmnikeyOptions.LOCATION
            case SACLocationType.VENDOR:
                return self.name not in _NG_PLUS_VENDOR_LOCATIONS or bool(options.ng_plus.value)
            case SACLocationType.GADGET_PICKUP:
                return self.name not in _NG_PLUS_PICKUP_LOCATIONS or bool(options.ng_plus.value)
            case SACLocationType.CASE_COMPLETE:
                return options.missions.value != MissionsOptions.ALL
            case SACLocationType.MISSION:
                return options.missions.value == MissionsOptions.ALL
            case SACLocationType.SKILL_POINT:
                return (options.skill_points.value >= SKILL_POINTS_BY_LOCATION[self.name].difficulty
                        and self.operatives_enabled(options))
            case SACLocationType.CUTSCENE:
                return bool(options.all_cutscenes)
            case SACLocationType.KEYCARD | SACLocationType.ALIEN_CODE:
                return bool(options.keycards_and_alien_codes) and self.operatives_enabled(options)
        return True

    def operatives_enabled(self, options: "SecretAgentClankOptions") -> bool:
        return self.operatives <= enabled_operatives(options)

    @property
    def operatives(self) -> frozenset[str]:
        """Operatives that must be enabled to play this location: its case's, plus any a skill point also needs."""
        if self.case is None:
            return frozenset()
        skill_point = SKILL_POINTS_BY_LOCATION.get(self.name)
        extra = skill_point.extra_operatives if skill_point else ()
        return frozenset({CASE_NAME_TO_OPERATIVE[self.case], *extra})

    @property
    def region_order(self) -> int:
        return _REGION_TYPE_ORDER.index(self.type)


class CaseRegion:
    def __init__(self, case: str, locations: Iterable[SACLocation]) -> None:
        self.case = case
        self.locations: tuple[SACLocation, ...] = tuple(replace(location, case=case) for location in locations)

    @property
    def planet(self) -> str:
        return CASE_NAME_TO_PLANET[self.case]

    def __repr__(self) -> str:
        return f"CaseRegion({self.case!r}, {len(self.locations)} locations)"
