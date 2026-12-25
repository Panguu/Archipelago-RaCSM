"""Combine ISO failure events and player states into one death per attempt."""
from collections.abc import Callable

from worlds.sac.constants.deathlink import DeathCause
from worlds.sac.core.patches.mission_failure import MissionFailure
from worlds.sac.iso_patcher.layouts import MissionFailureLayout


class DeathTracker:
    def __init__(self, pine, player):
        self.player = player
        self.failure = MissionFailure(pine)
        self.on_death: Callable[[DeathCause], None] = lambda cause: None
        self.on_respawn: Callable[[], None] = lambda: None
        self.dead = False
        self.armed = False
        self.remote = False

    def bind(self, layout: MissionFailureLayout | None) -> None:
        self.failure.bind(layout)
        self.armed = False
        self.remote = False

    def received(self) -> None:
        """A successful remote kill must not bounce back through either detector."""
        self.dead = self.armed = self.remote = True

    def _report(self, cause: DeathCause) -> bool:
        self.remote = False
        if self.dead:
            return False
        self.dead = True
        self.on_death(cause)
        return True

    def check_failure(self) -> bool:
        """Read before unloading a level, even when gameplay has already stopped."""
        cause = self.failure.cause()
        if cause is None:
            return False
        return self._latched(cause)

    def _latched(self, cause: DeathCause) -> bool:
        if cause != DeathCause.MISSION_FAILURE and not self.dead:
            sample = self.player.death_state_sample()
            if sample and sample[1]:
                cause = sample[1]
        return self._report(cause)

    def poll(self) -> bool:
        cause = self.failure.cause()
        if cause is not None:
            return self._latched(cause)
        sample = self.player.death_state_sample()
        if sample is None:
            # Operatives without a readable death animation rely on the latch.
            if self.player.state_offset is not None or self.remote:
                return False
        elif sample[1] is not None:
            if self.armed or sample[1] == DeathCause.MISSION_FAILURE:
                return self._report(sample[1])
            return False
        elif self.remote:
            return False
        self.armed = True
        if self.dead:
            self.dead = False
            self.on_respawn()
        return False
