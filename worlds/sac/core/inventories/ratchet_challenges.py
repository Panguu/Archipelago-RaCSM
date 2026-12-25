from typing import ClassVar

from worlds.sac.constants import RATCHET_CHALLENGE_FLAGS, RATCHET_CHALLENGES_BY_CASE, GlobalFlag

from .base import GlobalFlagInventory


class RatchetChallengeInventory(GlobalFlagInventory):
    flags: ClassVar[dict[str, GlobalFlag]] = RATCHET_CHALLENGE_FLAGS
    prison_names: ClassVar[tuple[str, ...]] = tuple(
        name for names in RATCHET_CHALLENGES_BY_CASE.values() for name in names)
