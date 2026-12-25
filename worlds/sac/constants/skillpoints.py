from dataclasses import dataclass

from .operatives import SACOperatives
from .options import SkillPointsOptions
from .types import EventFlag


@dataclass(frozen=True)
class SACSkillPointLocations:
    BOLTAIRE_MUSEUM_FURIOUS_FISTS = "Boltaire (Clank) - Boltaire Museum: Skill Point: Furious Fists of Fury"
    BOLTAIRE_MUSEUM_SILENT_NIGHT = "Boltaire (Clank) - Boltaire Museum: Skill Point: Silent Night"
    BOLTAIRE_GEM_WING_PYRRHIC_VICTORY = "Boltaire (Special Missions) - Boltaire Gem Wing: Skill Point: Pyrrhic Victory"
    BOLTAIRE_GEM_WING_TRIPLE_PLATINUM = "Boltaire (Special Missions) - Boltaire Gem Wing: Skill Point: Triple Platinum Record"
    MAX_SECURITY_CELLS_STAINLESS_STEEL = "Prison Planet (Ratchet) - Max-Security Cells: Skill Point: Stainless Steel"
    MAX_SECURITY_CELLS_PLAYING_WITH_FIRE = "Prison Planet (Ratchet) - Max-Security Cells: Skill Point: Playing With Fire"
    ROOFTOP_DEATHTRAP_SPEED_DEMON = "Asyanica (Gadgetbots) - Rooftop Deathtrap: Skill Point: Speed Demon"
    ROOFTOP_DEATHTRAP_PERFECT_CHROME_FINISH = "Asyanica (Gadgetbots) - Rooftop Deathtrap: Skill Point: Perfect Chrome Finish"
    ASYANICA_ROOFTOPS_ROBOT_FINDS_NINJA = "Asyanica (Clank) - Asyanica Rooftops: Skill Point: Robot Finds Ninja"
    ASYANICA_ROOFTOPS_BLACK_TIE_AFFAIR = "Asyanica (Clank) - Asyanica Rooftops: Skill Point: Black Tie Affair"
    ASYANICA_ROOFTOPS_LIKE_THE_WIND = "Asyanica (Clank) - Asyanica Rooftops: Skill Point: Like The Wind"
    LARGER_THAN_LIFE_INVERSE_NINJA_LAW = "Asyanica (Qwark) - Larger Than Life: Skill Point: Inverse Ninja Law"
    LARGER_THAN_LIFE_BLASTER_OVERLOAD = "Asyanica (Qwark) - Larger Than Life: Skill Point: Blaster Overload"
    COUNTESS_VILLA_PERFECT_TANGO = "Glaciara (Special Missions) - Countess's Villa: Skill Point: Perfect Tango"
    GLACIARA_SKI_SLOPES_BLACK_DIAMOND = "Glaciara (Special Missions) - Glaciara, Ski Slopes: Skill Point: Black Diamond"
    GLACIARA_SKI_SLOPES_SMOOTH_MOVES = "Glaciara (Special Missions) - Glaciara, Ski Slopes: Skill Point: Smooth Moves"
    GLACIARA_SKI_SLOPES_RINGLEADER = "Glaciara (Special Missions) - Glaciara, Ski Slopes: Skill Point: Ringleader"
    THE_MESS_HALL_EMPTY_THE_WARRENS = "Prison Planet (Ratchet) - The Mess Hall: Skill Point: Empty The Warrens"
    THE_MESS_HALL_ANTAEUS = "Prison Planet (Ratchet) - The Mess Hall: Skill Point: Antaeus"
    AZCOTAL_ALLEY_MASTER_OF_DISGUISE = "Rionosis (Clank) - Azcotal Alley: Skill Point: Master of Disguise"
    AZCOTAL_ALLEY_TRASH_TALK = "Rionosis (Clank) - Azcotal Alley: Skill Point: Trash Talk"
    AZCOTAL_ALLEY_DEADLY_HANDS = "Rionosis (Clank) - Azcotal Alley: Skill Point: Deadly Hands"
    GONDOLA_ASCENT_STEEL_RAIN = "Rionosis (Clank) - Gondola Ascent: Skill Point: Steel Rain"
    SUCK_AND_JIVE_CARD_PICKUP = "Rionosis (Qwark) - Suck and Jive: Skill Point: 52 Card Pickup"
    SUCK_AND_JIVE_DRESS_FOR_SUCCESS = "Rionosis (Qwark) - Suck and Jive: Skill Point: Dress For Success"
    HIGH_ROLLERS_CASINO_BEAT_THE_HOUSE = "The Paradis Des Tricheurs Casino (Clank) - High-Rollers Casino: Skill Point: Beat The House"
    THE_EXERCISE_YARD_INDIAN_BURN = "Prison Planet (Ratchet) - The Exercise Yard: Skill Point: Indian Burn"
    THE_EXERCISE_YARD_LAW_CANT_TOUCH_ME = "Prison Planet (Ratchet) - The Exercise Yard: Skill Point: The Law Can't Touch Me"
    HIGH_STAKES_ROOM_LUCKY_SEVENS = "The Paradis Des Tricheurs Casino (Special Missions) - High Stakes Room: Skill Point: Lucky Sevens"
    HIGH_STAKES_ROOM_GADGEBOT_STANDS_ALONE = "The Paradis Des Tricheurs Casino (Special Missions) - High Stakes Room: Skill Point: A Gadgebot Stands Alone"
    VENANTONIO_LABS_ALL_SLIME_MUST_BURN = "Venantonio (Clank) - Venantonio Labs: Skill Point: All Slime Must Burn"
    VENANTONIO_LABS_RAMMING_SPEED = "Venantonio (Clank) - Venantonio Labs: Skill Point: Ramming Speed!"
    VENANTONIO_CANALS_EVASIVE_MANEUVERS = "Venantonio (Special Missions) - Venantonio Canals: Skill Point: Evasive Maneuvers"
    VENANTONIO_CANALS_DEEP_SIX = "Venantonio (Special Missions) - Venantonio Canals: Skill Point: Deep Six"
    VENANTONIO_CANALS_WAKE_OF_DESTRUCTION = "Venantonio (Special Missions) - Venantonio Canals: Skill Point: Wake Of Destruction"
    VENANTONIO_CANALS_RINGMASTER = "Venantonio (Special Missions) - Venantonio Canals: Skill Point: Ringmaster"
    MADAM_BUTTERQWARK_TWINKLE_TOES = "Venantonio (Qwark) - Madam Butterqwark: Skill Point: Twinkle Toes"
    MADAM_BUTTERQWARK_MAGNUM_OPUS = "Venantonio (Qwark) - Madam Butterqwark: Skill Point: Magnum Opus"
    MADAM_BUTTERQWARK_SOLD_OUT = "Venantonio (Qwark) - Madam Butterqwark: Skill Point: Sold Out"
    GALACTIC_BOLT_RESERVE_WITH_INTEREST = "Fort Sprocket (Clank) - Galactic Bolt Reserve: Skill Point: With Interest"
    GALACTIC_BOLT_RESERVE_ANDROIDS_IN_DISGUISE = "Fort Sprocket (Clank) - Galactic Bolt Reserve: Skill Point: Androids In Disguise"
    GALACTIC_BOLT_RESERVE_VAULT_VAULT = "Fort Sprocket (Gadgetbots) - Inside the A-Eye: Skill Point: Vault Vault"
    INSIDE_THE_A_EYE_DIA_DE_LOS_MUERTOS = "Fort Sprocket (Gadgetbots) - Inside the A-Eye: Skill Point: El Día de los Muertos"
    THE_SHOWERS_RUBA_DUB_CLUB = "Prison Planet (Ratchet) - The Showers: Skill Point: Ruba-Dub Club"
    THE_SHOWERS_MODESTY = "Prison Planet (Ratchet) - The Showers: Skill Point: Modesty"
    SPACESHIP_GRAVEYARD_DELICACY_SOMEWHERE = "Spaceship Graveyard (Clank) - Spaceship Graveyard: Skill Point: It's A Delicacy Somewhere"
    SPACESHIP_GRAVEYARD_REVENANT = "Spaceship Graveyard (Clank) - Spaceship Graveyard: Skill Point: Revenant"
    SAINT_QWARK_PUNCHY = "Spaceship Graveyard (Qwark) - Saint Qwark: Skill Point: Punchy"
    SAINT_QWARK_SOUR_VICTORY = "Spaceship Graveyard (Qwark) - Saint Qwark: Skill Point: Sour Victory"
    THE_QUASAR_FIELDS_MIN_MAXING = "Spaceship Graveyard (Special Missions) - The Quasar Fields: Skill Point: Min Maxing"
    THE_QUASAR_FIELDS_KILL_THE_ROCK = "Spaceship Graveyard (Special Missions) - The Quasar Fields: Skill Point: I Kill the Rock"
    PRISON_BREAKOUT_WHIP_IT_GOOD = "Prison Planet (Ratchet) - Prison Breakout!: Skill Point: Whip It Good"
    PRISON_BREAKOUT_HANGING_JUDGE = "Prison Planet (Ratchet) - Prison Breakout!: Skill Point: Hanging Judge"
    DAMS_EDGE_HYDRANO_YEEE_HAAAAAW = "Hydrano (Special Missions) - Dam's Edge, Hydrano: Skill Point: Yeeee Haaaaaw!"
    DAMS_EDGE_HYDRANO_OFFENSIVE_DRIVER = "Hydrano (Special Missions) - Dam's Edge, Hydrano: Skill Point: Offensive Driver"
    DAMS_EDGE_HYDRANO_SLIPPERY_SLOPE = "Hydrano (Special Missions) - Dam's Edge, Hydrano: Skill Point: Slippery Slope"
    DAMS_EDGE_HYDRANO_RING_AROUND_THE_ROSIE = "Hydrano (Special Missions) - Dam's Edge, Hydrano: Skill Point: Ring Around the Rosie"
    A_FICTION_FULL_OF_DOLLARS_CLEANS_POOLS_TOO = "Hydrano (Qwark) - A Fictionful of Dollars!: Skill Point: He Cleans Pools, Too!"
    A_FICTION_FULL_OF_DOLLARS_PERFECT_MIRROR = "Hydrano (Qwark) - A Fictionful of Dollars!: Skill Point: Perfect Mirror"
    BULKHEAD_LOCK_CEREAL_DECODER_RING = "Hydrano (Gadgetbots) - Bulkhead Lock: Skill Point: Cereal Decoder Ring"
    UNDERWATER_BUNKER_LEET_HAXXOR = "Hydrano (Clank) - Underwater Bunker: Skill Point: l33t h4XX0r"
    UNDERWATER_BUNKER_RUST_PROOF = "Hydrano (Clank) - Underwater Bunker: Skill Point: Rust Proof"
    UNDERWATER_BUNKER_IM_NOT_THERE = "Hydrano (Clank) - Underwater Bunker: Skill Point: I'm Not There"
    KLUNKS_LAIR_TURN_THE_TABLES = "Hydrano (Clank) - Klunk's Lair: Skill Point: Turn The Tables"
    KLUNKS_LAIR_PRETTY_GOOD_LIKENESS = "Hydrano (Clank) - Klunk's Lair: Skill Point: A Pretty Good Likeness"


@dataclass(frozen=True, kw_only=True)
class SkillPoint:
    location: str
    flag: EventFlag
    difficulty: int
    extra_operatives: frozenset[str] = frozenset()

    @property
    def name(self) -> str:
        return self.location.split("Skill Point: ", 1)[1]


SKILL_POINTS: tuple[SkillPoint, ...] = (
    SkillPoint(
        location=SACSkillPointLocations.BOLTAIRE_MUSEUM_FURIOUS_FISTS,
        flag=EventFlag(0x206BF8, 0b00000001),
        difficulty=SkillPointsOptions.NORMAL,
    ),
    SkillPoint(
        location=SACSkillPointLocations.BOLTAIRE_MUSEUM_SILENT_NIGHT,
        flag=EventFlag(0x206BF8, 0b00000010),
        difficulty=SkillPointsOptions.NORMAL,
    ),
    SkillPoint(
        location=SACSkillPointLocations.BOLTAIRE_GEM_WING_PYRRHIC_VICTORY,
        flag=EventFlag(0x206BF8, 0b00000100),
        difficulty=SkillPointsOptions.NORMAL,
    ),
    SkillPoint(
        location=SACSkillPointLocations.BOLTAIRE_GEM_WING_TRIPLE_PLATINUM,
        flag=EventFlag(0x206BF8, 0b00001000),
        difficulty=SkillPointsOptions.HARD,
    ),
    SkillPoint(
        location=SACSkillPointLocations.MAX_SECURITY_CELLS_STAINLESS_STEEL,
        flag=EventFlag(0x206BF8, 0b00010000),
        difficulty=SkillPointsOptions.HARD,
    ),
    SkillPoint(
        location=SACSkillPointLocations.MAX_SECURITY_CELLS_PLAYING_WITH_FIRE,
        flag=EventFlag(0x206BF8, 0b00100000),
        difficulty=SkillPointsOptions.HARD,
    ),
    SkillPoint(
        location=SACSkillPointLocations.ROOFTOP_DEATHTRAP_SPEED_DEMON,
        flag=EventFlag(0x206BF8, 0b01000000),
        difficulty=SkillPointsOptions.NORMAL,
    ),
    SkillPoint(
        location=SACSkillPointLocations.ROOFTOP_DEATHTRAP_PERFECT_CHROME_FINISH,
        flag=EventFlag(0x206BF8, 0b10000000),
        difficulty=SkillPointsOptions.HARD,
    ),
    SkillPoint(
        location=SACSkillPointLocations.ASYANICA_ROOFTOPS_ROBOT_FINDS_NINJA,
        flag=EventFlag(0x206BF9, 0b00000001),
        difficulty=SkillPointsOptions.NORMAL,
    ),
    SkillPoint(
        location=SACSkillPointLocations.ASYANICA_ROOFTOPS_BLACK_TIE_AFFAIR,
        flag=EventFlag(0x206BF9, 0b00000010),
        difficulty=SkillPointsOptions.NORMAL,
    ),
    SkillPoint(
        location=SACSkillPointLocations.ASYANICA_ROOFTOPS_LIKE_THE_WIND,
        flag=EventFlag(0x206BF9, 0b00000100),
        difficulty=SkillPointsOptions.HARD,
    ),
    SkillPoint(
        location=SACSkillPointLocations.LARGER_THAN_LIFE_INVERSE_NINJA_LAW,
        flag=EventFlag(0x206BF9, 0b00001000),
        difficulty=SkillPointsOptions.NORMAL,
    ),
    SkillPoint(
        location=SACSkillPointLocations.LARGER_THAN_LIFE_BLASTER_OVERLOAD,
        flag=EventFlag(0x206BF9, 0b00010000),
        difficulty=SkillPointsOptions.NORMAL,
    ),
    SkillPoint(
        location=SACSkillPointLocations.COUNTESS_VILLA_PERFECT_TANGO,
        flag=EventFlag(0x206BF9, 0b00100000),
        difficulty=SkillPointsOptions.HARD,
    ),
    SkillPoint(
        location=SACSkillPointLocations.GLACIARA_SKI_SLOPES_BLACK_DIAMOND,
        flag=EventFlag(0x206BF9, 0b01000000),
        difficulty=SkillPointsOptions.NORMAL,
    ),
    SkillPoint(
        location=SACSkillPointLocations.GLACIARA_SKI_SLOPES_SMOOTH_MOVES,
        flag=EventFlag(0x206BF9, 0b10000000),
        difficulty=SkillPointsOptions.NORMAL,
    ),
    SkillPoint(
        location=SACSkillPointLocations.GLACIARA_SKI_SLOPES_RINGLEADER,
        flag=EventFlag(0x206BFA, 0b00000001),
        difficulty=SkillPointsOptions.NORMAL,
    ),
    SkillPoint(
        location=SACSkillPointLocations.THE_MESS_HALL_EMPTY_THE_WARRENS,
        flag=EventFlag(0x206BFA, 0b00000010),
        difficulty=SkillPointsOptions.HARD,
    ),
    SkillPoint(
        location=SACSkillPointLocations.THE_MESS_HALL_ANTAEUS,
        flag=EventFlag(0x206BFA, 0b00000100),
        difficulty=SkillPointsOptions.NORMAL,
    ),
    SkillPoint(
        location=SACSkillPointLocations.AZCOTAL_ALLEY_MASTER_OF_DISGUISE,
        flag=EventFlag(0x206BFA, 0b00001000),
        difficulty=SkillPointsOptions.HARD,
    ),
    SkillPoint(
        location=SACSkillPointLocations.AZCOTAL_ALLEY_TRASH_TALK,
        flag=EventFlag(0x206BFA, 0b00010000),
        difficulty=SkillPointsOptions.NORMAL,
    ),
    SkillPoint(
        location=SACSkillPointLocations.AZCOTAL_ALLEY_DEADLY_HANDS,
        flag=EventFlag(0x206BFA, 0b00100000),
        difficulty=SkillPointsOptions.NORMAL,
    ),
    SkillPoint(
        location=SACSkillPointLocations.GONDOLA_ASCENT_STEEL_RAIN,
        flag=EventFlag(0x206BFA, 0b01000000),
        difficulty=SkillPointsOptions.EASY,
    ),
    SkillPoint(
        location=SACSkillPointLocations.SUCK_AND_JIVE_CARD_PICKUP,
        flag=EventFlag(0x206BFA, 0b10000000),
        difficulty=SkillPointsOptions.NORMAL,
    ),
    SkillPoint(
        location=SACSkillPointLocations.SUCK_AND_JIVE_DRESS_FOR_SUCCESS,
        flag=EventFlag(0x206BFB, 0b00000001),
        difficulty=SkillPointsOptions.EASY,
    ),
    SkillPoint(
        location=SACSkillPointLocations.HIGH_ROLLERS_CASINO_BEAT_THE_HOUSE,
        flag=EventFlag(0x206BFB, 0b00000010),
        difficulty=SkillPointsOptions.HARD,
    ),
    SkillPoint(
        location=SACSkillPointLocations.THE_EXERCISE_YARD_INDIAN_BURN,
        flag=EventFlag(0x206BFB, 0b00000100),
        difficulty=SkillPointsOptions.NORMAL,
    ),
    SkillPoint(
        location=SACSkillPointLocations.THE_EXERCISE_YARD_LAW_CANT_TOUCH_ME,
        flag=EventFlag(0x206BFB, 0b00001000),
        difficulty=SkillPointsOptions.HARD,
    ),
    SkillPoint(
        location=SACSkillPointLocations.HIGH_STAKES_ROOM_LUCKY_SEVENS,
        flag=EventFlag(0x206BFB, 0b00010000),
        difficulty=SkillPointsOptions.HARD,
    ),
    SkillPoint(
        location=SACSkillPointLocations.HIGH_STAKES_ROOM_GADGEBOT_STANDS_ALONE,
        flag=EventFlag(0x206BFB, 0b00100000),
        difficulty=SkillPointsOptions.HARD,
        extra_operatives=frozenset({SACOperatives.GADGETBOTS}),
    ),
    SkillPoint(
        location=SACSkillPointLocations.VENANTONIO_LABS_ALL_SLIME_MUST_BURN,
        flag=EventFlag(0x206BFB, 0b01000000),
        difficulty=SkillPointsOptions.NORMAL,
    ),
    SkillPoint(
        location=SACSkillPointLocations.VENANTONIO_LABS_RAMMING_SPEED,
        flag=EventFlag(0x206BFB, 0b10000000),
        difficulty=SkillPointsOptions.EASY,
    ),
    SkillPoint(
        location=SACSkillPointLocations.VENANTONIO_CANALS_EVASIVE_MANEUVERS,
        flag=EventFlag(0x206BFC, 0b00000001),
        difficulty=SkillPointsOptions.EASY,
    ),
    SkillPoint(
        location=SACSkillPointLocations.VENANTONIO_CANALS_DEEP_SIX,
        flag=EventFlag(0x206BFC, 0b00000010),
        difficulty=SkillPointsOptions.NORMAL,
    ),
    SkillPoint(
        location=SACSkillPointLocations.VENANTONIO_CANALS_WAKE_OF_DESTRUCTION,
        flag=EventFlag(0x206BFC, 0b00000100),
        difficulty=SkillPointsOptions.NORMAL,
    ),
    SkillPoint(
        location=SACSkillPointLocations.VENANTONIO_CANALS_RINGMASTER,
        flag=EventFlag(0x206BFC, 0b00001000),
        difficulty=SkillPointsOptions.NORMAL,
    ),
    SkillPoint(
        location=SACSkillPointLocations.MADAM_BUTTERQWARK_TWINKLE_TOES,
        flag=EventFlag(0x206BFC, 0b00010000),
        difficulty=SkillPointsOptions.NORMAL,
    ),
    SkillPoint(
        location=SACSkillPointLocations.MADAM_BUTTERQWARK_MAGNUM_OPUS,
        flag=EventFlag(0x206BFC, 0b00100000),
        difficulty=SkillPointsOptions.HARD,
    ),
    SkillPoint(
        location=SACSkillPointLocations.MADAM_BUTTERQWARK_SOLD_OUT,
        flag=EventFlag(0x206BFC, 0b01000000),
        difficulty=SkillPointsOptions.HARD,
    ),
    SkillPoint(
        location=SACSkillPointLocations.GALACTIC_BOLT_RESERVE_WITH_INTEREST,
        flag=EventFlag(0x206BFC, 0b10000000),
        difficulty=SkillPointsOptions.NORMAL,
    ),
    SkillPoint(
        location=SACSkillPointLocations.GALACTIC_BOLT_RESERVE_ANDROIDS_IN_DISGUISE,
        flag=EventFlag(0x206BFD, 0b00000001),
        difficulty=SkillPointsOptions.NORMAL,
    ),
    SkillPoint(
        location=SACSkillPointLocations.GALACTIC_BOLT_RESERVE_VAULT_VAULT,
        flag=EventFlag(0x206BFD, 0b00000010),
        difficulty=SkillPointsOptions.NORMAL,
    ),
    SkillPoint(
        location=SACSkillPointLocations.INSIDE_THE_A_EYE_DIA_DE_LOS_MUERTOS,
        flag=EventFlag(0x206BFD, 0b00000100),
        difficulty=SkillPointsOptions.EASY,
    ),
    SkillPoint(
        location=SACSkillPointLocations.THE_SHOWERS_RUBA_DUB_CLUB,
        flag=EventFlag(0x206BFD, 0b00001000),
        difficulty=SkillPointsOptions.HARD,
    ),
    SkillPoint(
        location=SACSkillPointLocations.THE_SHOWERS_MODESTY,
        flag=EventFlag(0x206BFD, 0b00010000),
        difficulty=SkillPointsOptions.NORMAL,
    ),
    SkillPoint(
        location=SACSkillPointLocations.SPACESHIP_GRAVEYARD_DELICACY_SOMEWHERE,
        flag=EventFlag(0x206BFD, 0b00100000),
        difficulty=SkillPointsOptions.NORMAL,
    ),
    SkillPoint(
        location=SACSkillPointLocations.SPACESHIP_GRAVEYARD_REVENANT,
        flag=EventFlag(0x206BFD, 0b01000000),
        difficulty=SkillPointsOptions.HARD,
    ),
    SkillPoint(
        location=SACSkillPointLocations.SAINT_QWARK_PUNCHY,
        flag=EventFlag(0x206BFD, 0b10000000),
        difficulty=SkillPointsOptions.EASY,
    ),
    SkillPoint(
        location=SACSkillPointLocations.SAINT_QWARK_SOUR_VICTORY,
        flag=EventFlag(0x206BFE, 0b00000001),
        difficulty=SkillPointsOptions.EASY,
    ),
    SkillPoint(
        location=SACSkillPointLocations.THE_QUASAR_FIELDS_MIN_MAXING,
        flag=EventFlag(0x206BFE, 0b00000010),
        difficulty=SkillPointsOptions.HARD,
    ),
    SkillPoint(
        location=SACSkillPointLocations.THE_QUASAR_FIELDS_KILL_THE_ROCK,
        flag=EventFlag(0x206BFE, 0b00000100),
        difficulty=SkillPointsOptions.HARD,
    ),
    SkillPoint(
        location=SACSkillPointLocations.PRISON_BREAKOUT_WHIP_IT_GOOD,
        flag=EventFlag(0x206BFE, 0b00001000),
        difficulty=SkillPointsOptions.EASY,
    ),
    SkillPoint(
        location=SACSkillPointLocations.PRISON_BREAKOUT_HANGING_JUDGE,
        flag=EventFlag(0x206BFE, 0b00010000),
        difficulty=SkillPointsOptions.NORMAL,
    ),
    SkillPoint(
        location=SACSkillPointLocations.DAMS_EDGE_HYDRANO_YEEE_HAAAAAW,
        flag=EventFlag(0x206BFE, 0b00100000),
        difficulty=SkillPointsOptions.EASY,
    ),
    SkillPoint(
        location=SACSkillPointLocations.DAMS_EDGE_HYDRANO_OFFENSIVE_DRIVER,
        flag=EventFlag(0x206BFE, 0b01000000),
        difficulty=SkillPointsOptions.NORMAL,
    ),
    SkillPoint(
        location=SACSkillPointLocations.DAMS_EDGE_HYDRANO_SLIPPERY_SLOPE,
        flag=EventFlag(0x206BFE, 0b10000000),
        difficulty=SkillPointsOptions.NORMAL,
    ),
    SkillPoint(
        location=SACSkillPointLocations.DAMS_EDGE_HYDRANO_RING_AROUND_THE_ROSIE,
        flag=EventFlag(0x206BFF, 0b00000001),
        difficulty=SkillPointsOptions.NORMAL,
    ),
    SkillPoint(
        location=SACSkillPointLocations.A_FICTION_FULL_OF_DOLLARS_CLEANS_POOLS_TOO,
        flag=EventFlag(0x206BFF, 0b00000010),
        difficulty=SkillPointsOptions.EASY,
    ),
    SkillPoint(
        location=SACSkillPointLocations.A_FICTION_FULL_OF_DOLLARS_PERFECT_MIRROR,
        flag=EventFlag(0x206BFF, 0b00000100),
        difficulty=SkillPointsOptions.HARD,
    ),
    SkillPoint(
        location=SACSkillPointLocations.BULKHEAD_LOCK_CEREAL_DECODER_RING,
        flag=EventFlag(0x206BFF, 0b00001000),
        difficulty=SkillPointsOptions.NORMAL,
    ),
    SkillPoint(
        location=SACSkillPointLocations.UNDERWATER_BUNKER_LEET_HAXXOR,
        flag=EventFlag(0x206BFF, 0b00010000),
        difficulty=SkillPointsOptions.EASY,
    ),
    SkillPoint(
        location=SACSkillPointLocations.UNDERWATER_BUNKER_RUST_PROOF,
        flag=EventFlag(0x206BFF, 0b00100000),
        difficulty=SkillPointsOptions.EASY,
    ),
    SkillPoint(
        location=SACSkillPointLocations.UNDERWATER_BUNKER_IM_NOT_THERE,
        flag=EventFlag(0x206BFF, 0b01000000),
        difficulty=SkillPointsOptions.NORMAL,
    ),
    SkillPoint(
        location=SACSkillPointLocations.KLUNKS_LAIR_TURN_THE_TABLES,
        flag=EventFlag(0x206BFF, 0b10000000),
        difficulty=SkillPointsOptions.NORMAL,
    ),
    SkillPoint(
        location=SACSkillPointLocations.KLUNKS_LAIR_PRETTY_GOOD_LIKENESS,
        flag=EventFlag(0x206C00, 0b00000001),
        difficulty=SkillPointsOptions.HARD,
    ),
)

SKILL_POINTS_BY_LOCATION: dict[str, SkillPoint] = {point.location: point for point in SKILL_POINTS}
SKILL_POINTS_BY_NAME: dict[str, SkillPoint] = {point.name: point for point in SKILL_POINTS}
SKILL_POINT_FLAGS: dict[str, EventFlag] = {point.location: point.flag for point in SKILL_POINTS}
