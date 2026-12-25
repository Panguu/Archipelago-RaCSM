from dataclasses import dataclass


@dataclass(frozen=True)
class SACOperatives:
    RATCHET = "Ratchet"
    CLANK = "Clank"
    GADGETBOTS = "Gadgetbots"
    QWARK = "Qwark"
    SPECIAL_MISSIONS = "Special Missions"


OPTIONAL_OPERATIVES: tuple[str, ...] = (
    SACOperatives.RATCHET,
    SACOperatives.QWARK,
    SACOperatives.GADGETBOTS,
    SACOperatives.SPECIAL_MISSIONS,
)
