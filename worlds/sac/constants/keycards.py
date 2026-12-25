from dataclasses import dataclass

from .types import GlobalFlag


@dataclass(frozen=True)
class SACKeycardLocations:
    RED_KEYCARD = "Asyanica (Clank) - Asyanica Rooftops: Red Keycard at the Second Set of Police Cars"
    BLUE_KEYCARD = "Fort Sprocket (Gadgetbots) - Inside the A-Eye: Blue Keycard during Vaultbreakers"
    YELLOW_KEYCARD = "Spaceship Graveyard (Qwark) - Saint Qwark: Yellow Keycard before Cannon Save"


@dataclass(frozen=True)
class SACKeycards:
    RED = "Red Keycard"
    BLUE = "Blue Keycard"
    YELLOW = "Yellow Keycard"


KEYCARD_FLAGS: dict[str, GlobalFlag] = {
    SACKeycardLocations.RED_KEYCARD: GlobalFlag(0xAA, 1 << 0),
    SACKeycardLocations.BLUE_KEYCARD: GlobalFlag(0xAA, 1 << 1),
    SACKeycardLocations.YELLOW_KEYCARD: GlobalFlag(0xAA, 1 << 2),
}


KEYCARD_ITEMS: dict[str, int] = {
    SACKeycards.RED: 0,
    SACKeycards.BLUE: 1,
    SACKeycards.YELLOW: 2,
}
