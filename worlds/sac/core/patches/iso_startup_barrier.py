"""Holds each level load until the client has armed it, through the ISO's loader routine.

While armed, the routine (iso_patcher/patches/iso_startup_barrier.py) keeps the resident loader
waiting until GameState.REQUESTED_MODULE is -1. Arming is a lease the loader counts down on each
check and the client renews every poll, so a crashed client only holds a load until it runs out.
"""
from worlds.sac.constants import GameState, ResidentLoader
from worlds.sac.core.patches.identity import WrongPatchedGame
from worlds.sac.iso_patcher.patches.iso_startup_barrier import ROUTINE_SIZE, routine_code, site_code

_LOADER = (ResidentLoader.STATE, ResidentLoader.STATUS, ResidentLoader.TARGET, ResidentLoader.HANDLE)
_RELOCATED = (4, 1)  # loader state 4 with relocation finished; by state 5 the level is running
_MODULES = 33


class StartupBarrierLost(WrongPatchedGame):
    """The loader no longer holds the module the client was arming."""


class StartupBarrier:
    def __init__(self, pine, routine: int):
        self.pine = pine
        self.routine = routine
        self.lease_address = routine + ROUTINE_SIZE - 4
        self.site = site_code(routine)
        # Without the lease word, which changes. PatchedGameGuard checks both are in RAM.
        self.code = routine_code(routine)[:-4]
        self.attached = False
        self._candidate = None

    def attach(self) -> None:
        """Renew the lease. Call every poll, which also re-arms after a game reset."""
        self.pine.write_int32(self.lease_address, ResidentLoader.LEASE)
        if not self.attached:
            self.attached = True
            self._candidate = None

    def held_module(self, *, settled: bool = False) -> int | None:
        """The level the loader is holding, or None.

        With `settled`, only once the loader has looked the same for two polls. Without it,
        None if the loader changed since the last settled poll.
        """
        if not self.attached:
            self._candidate = None
            return None
        *snapshot, requested = self.pine.batch_read_int32([*_LOADER, GameState.REQUESTED_MODULE])
        state, status, target, handle = snapshot = tuple(snapshot)
        if (state, status) != _RELOCATED or not 0 <= target < _MODULES or not handle:
            self._candidate = None
            return None
        if settled:
            previous, self._candidate = self._candidate, snapshot
            if previous != snapshot:
                return None
        elif self._candidate not in (None, snapshot):
            self._candidate = None
            return None
        # Held only while the loader waits on this module's request.
        if requested != target:
            self._candidate = None
            return None
        return target

    def release(self) -> None:
        if not self.attached:
            return
        if self.held_module() is None:
            raise StartupBarrierLost("Cannot release a loader without a stable relocated module")
        self.pine.write_int32(GameState.REQUESTED_MODULE, GameState.NO_PENDING_LOAD)
        self._candidate = None

    def detach(self, *, disarm: bool = True) -> None:
        """Pass disarm=False when memory failed verification, so nothing is written."""
        was_attached, self.attached = self.attached, False
        self._candidate = None
        if disarm and was_attached:
            self.pine.write_int32(self.lease_address, 0)
