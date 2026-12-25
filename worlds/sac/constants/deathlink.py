import random
from enum import StrEnum

UNKNOWN_OPERATIVE = "their agent"


class DeathCause(StrEnum):
    """Why the player died, as the game reader reports it and the client words it."""
    DIED = "died"
    FELL = "fell"
    DROWNED = "drowned"
    MISSION_FAILURE = "mission_failure"

    def message(self, player: str, planet: str, operative: str = UNKNOWN_OPERATIVE) -> str:
        return random.choice(DEATH_MESSAGES[self]).format(player=player, planet=planet, operative=operative)


# Sent to the other DeathLink players; one is picked at random. {player}, {planet} and {operative} are filled in.
DEATH_MESSAGES: dict[DeathCause, tuple[str, ...]] = {
    DeathCause.DIED: (
        "{player} died on {planet}.",
        "{player} stopped {operative} living.",
        "{player} really didnt like {operative}.",
        "{player} pressed F to pay respects."
    ),
    DeathCause.FELL: (
        "{player} fell to their death on {planet}.",
        "{player} took a tumble on {planet}.",
        "{player} couldnt find the ground {planet}.",
    ),
    DeathCause.DROWNED: (
        "{player} drowned on {planet}.",
        "{player} you can drown in this game?",
    ),
    DeathCause.MISSION_FAILURE: (
        "{player} failed a mission on {planet}.",
        "{player} objective failed you'll do better next time.",
        "better luck next time {player}.",
    ),
}

# Clank's State vtables that mean he is dying, and the cause each reports.
CLANK_DEATHS: dict[str, DeathCause] = {
    "_vt$5Death": DeathCause.DIED,
    "_vt$11FallToDeath": DeathCause.FELL,
    "_vt$10ClankDrown": DeathCause.DROWNED,
    "_vt$11MissionFail": DeathCause.MISSION_FAILURE,
    "_vt$15MissionFailFall": DeathCause.MISSION_FAILURE,
}
