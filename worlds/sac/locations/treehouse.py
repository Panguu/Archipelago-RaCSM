from rule_builder.rules import HasAll
from worlds.sac.constants import TREEHOUSE_CHALLENGES, SACCases, SACRatchetWeapons, SACWeaponMods

from .model import SACLocation, SACLocationType

TREEHOUSE_CHALLENGE = SACLocationType.TREEHOUSE_CHALLENGE

TREEHOUSE_LOCATIONS: tuple[SACLocation, ...] = (
    SACLocation(
        name=TREEHOUSE_CHALLENGES[SACCases.MAX_SECURITY_CELLS],
        index=665,
        type=TREEHOUSE_CHALLENGE,
    ),
    SACLocation(
        name=TREEHOUSE_CHALLENGES[SACCases.THE_MESS_HALL],
        index=666,
        type=TREEHOUSE_CHALLENGE,
        rule=HasAll(SACRatchetWeapons.PORKBOMB, SACWeaponMods.PORK_BOMB_GUN_TASTY_PIGS),
    ),
    SACLocation(
        name=TREEHOUSE_CHALLENGES[SACCases.THE_EXERCISE_YARD],
        index=667,
        type=TREEHOUSE_CHALLENGE,
    ),
    SACLocation(
        name=TREEHOUSE_CHALLENGES[SACCases.THE_SHOWERS],
        index=668,
        type=TREEHOUSE_CHALLENGE,
    ),
    SACLocation(
        name=TREEHOUSE_CHALLENGES[SACCases.PRISON_BREAKOUT],
        index=669,
        type=TREEHOUSE_CHALLENGE,
    ),
)
