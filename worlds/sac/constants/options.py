from dataclasses import dataclass

from .cheats import DEFAULT_TRAP_DURATION, TRAPS
from .stealth import STEALTH_MAX_PER_CASE


# Skin options uses values for the in-game skin they correspond to
@dataclass(frozen=True)
class ClankSkinOptions:
    IN_GAME = 0
    SUIT = 11
    COWBOY = 12
    KLUNK = 13
    CLANK_70S = 14
    COP_CLANK = 15
    BLENDER = 16
    ZONI = 17
    DEFAULT = 0


@dataclass(frozen=True)
class RatchetSkinOptions:
    IN_GAME = 0
    PRISON_SCRUBS = 1
    TOWEL = 2
    SUPER_INCOGNITO = 3
    TROPICAL_VACATION = 4
    PLUNDERING_PIRATE_CAPTAIN = 5
    RATCHETZILLA = 6
    KUNG_FU_RATCHET = 8
    ZOMBIE_RATCHET = 9
    DAN = 10
    ROBO_RATCHET = 27
    DEFAULT = 0


@dataclass(frozen=True)
class QwarkSkinOptions:
    IN_GAME = 0
    REGULAR = 18
    COWBOY = 19
    MAID_QWARK = 20
    LUCHA_LIBRE_QWARK = 21
    DEFAULT = 0

@dataclass(frozen=True)
class MissionsOptions:
    LEVEL_COMPLETION = 0
    ALL = 1
    DEFAULT = 0


@dataclass(frozen=True)
class SkillPointsOptions:
    OFF = 0
    EASY = 1
    NORMAL = 2
    HARD = 3
    PICK_AND_MIX = 4
    DEFAULT = OFF

@dataclass(frozen=True)
class RandomSkillPointsOptions:
    RANGE_START = 0
    RANGE_END = 30
    DEFAULT = 0


@dataclass(frozen=True)
class InfobotsOptions:
    CASES = 1
    PROGRESSIVE_PLANET = 2
    DEFAULT = CASES



@dataclass(frozen=True)
class GoalOptions:
    DEFEAT_KLUNK = 0
    QWARK_OPERA = 1
    ALL_GADGETBOTS = 2
    RATCHET_PRISON_ESCAPE = 3
    THESE_ARE_THE_REAL_ADVENTURES_OF_CAPTAIN_QWARK = 4
    ALIEN_CODES = 5
    CHALICE_OF_POWER = 6
    ANY = 7
    PICK_AND_MIX = 8
    DEFAULT = DEFEAT_KLUNK


@dataclass(frozen=True)
class ProgressiveWeaponsOptions:
    OFF = 0
    MANUAL = 1
    AUTOMATIC = 2
    DEFAULT = OFF


@dataclass(frozen=True)
class WeaponLevelChecksOptions:
    OFF = 0
    LEVEL_4 = 1
    LEVEL_8 = 2
    LEVEL_4_AND_8 = 3
    ALL = 4
    DEFAULT = OFF

@dataclass(frozen=True)
class ProgressiveWrenchOptions:
    OFF = 0
    ALL_PROGRESSIVE = 1
    START_WITH_WRENCH = 2
    WRENCH_AS_ITEM = 3
    DEFAULT = OFF

@dataclass(frozen=True)
class OmnikeyOptions:
    OFF = 0
    LOCATION = 1
    SKIP = 2
    DEFAULT = OFF

@dataclass(frozen=True)
class SendScoutedLocationsOptions:
    ALL = 0
    VENDOR = 1
    CHALLENGE = 2
    OFF = 3
    DEFAULT = ALL

@dataclass(frozen=True)
class WeaponExpMultiplierOptions:
    RANGE_START = 1
    RANGE_END = 16
    DEFAULT = 5

@dataclass(frozen=True)
class NanotechMultiplierOptions:
    RANGE_START = 1
    RANGE_END = 16
    DEFAULT = 5

@dataclass(frozen=True)
class BoltMultiplierOptions:
    RANGE_START = 1
    RANGE_END = 16
    DEFAULT = 5

@dataclass(frozen=True)
class TrapChanceOptions:
    RANGE_START = 0
    RANGE_END = 100
    DEFAULT = 0

@dataclass(frozen=True)
class TrapWeightOptions:
    MIN = 0
    MAX = 100
    VALID_KEYS = tuple(trap.name for trap in TRAPS)
    DEFAULT = dict.fromkeys(VALID_KEYS, 1)


@dataclass(frozen=True)
class TrapDurationOptions:
    MIN = 1
    MAX = 300
    VALID_KEYS = tuple(trap.name for trap in TRAPS if trap.timed)
    DEFAULT = dict.fromkeys(VALID_KEYS, DEFAULT_TRAP_DURATION)

@dataclass(frozen=True)
class StealthTakedownChecksOptions:
    RANGE_START = 0
    RANGE_END = STEALTH_MAX_PER_CASE
    DEFAULT = 0

@dataclass(frozen=True)
class ClankNanotechChecksOptions:
    DEFAULT = False

@dataclass(frozen=True)
class RatchetNanotechChecksOptions:
    DEFAULT = False

@dataclass(frozen=True)
class NGPlusOptions:
    RANGE_START = 0
    RANGE_END = 2
    DEFAULT = 0

@dataclass(frozen=True)
class DeathLinkAmnestyOptions:
    RANGE_START = 0
    RANGE_END = 10
    DEFAULT = 0

@dataclass(frozen=True)
class RingLinkOptions:
    ON = 0
    ITEMS = 1
    ITEMS_AND_TRAPS = 2
    OFF = 3
    DEFAULT = OFF

@dataclass(frozen=True)
class RingLinkBaseMultiplierOptions:
    RANGE_START = 100
    RANGE_END = 10000
    DEFAULT = 1000

class StartingWeaponsOptions:
    RANGE_START = 0
    RANGE_END = 4
    DEFAULT = 1

class StartingGadgetsOptions:
    RANGE_START = 0
    RANGE_END = 3
    DEFAULT = 1

class StartingBoltsOptions:
    RANGE_START = 0
    RANGE_END = 100_000
    DEFAULT = 25_000
