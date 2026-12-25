"""Which patched module is loaded, verified against the ISO build, and the barrier holding each new load."""
from worlds.sac.constants import (
    CASE_MODULES,
    EE_END,
    EE_START,
    SHARED_MODULE_VENDORS,
    VENDOR_MODULES,
    ResidentLoader,
    SACCases,
)
from worlds.sac.core.patches.identity import PatchedGameGuard, WrongPatchedGame
from worlds.sac.core.patches.iso_startup_barrier import StartupBarrier
from worlds.sac.iso_patcher.layouts import Address, Code, RuntimeBuild
from worlds.sac.iso_patcher.toolchain.asm import packed

from .starting_case import StartingCase

FRONTEND = 0
_LOADER = (ResidentLoader.STATE, ResidentLoader.STATUS, ResidentLoader.TARGET, ResidentLoader.HANDLE)


class Runtime:
    def __init__(self, pine, build: RuntimeBuild):
        self.pine = pine
        self.build = build
        self.barrier = StartupBarrier(pine, build.loader_routine)
        self.guard = PatchedGameGuard(build.build_id, build.elf_crc, (
            Code(Address(ResidentLoader.SIGNATURE_START), self.barrier.site),
            Code(Address(self.barrier.routine), self.barrier.code)))
        self.starting_case = StartingCase()

    def verify(self) -> tuple[int, int] | None:
        """(module, base) of the relocated module, None mid-load. Raises WrongPatchedGame for anything else.

        Run before any command that could touch native memory.
        """
        self.guard.verify(self.pine)
        state = tuple(self.pine.batch_read_int32(_LOADER))
        loader, status, target, base = state
        if status != 1 or loader not in (4, 5):
            return None
        layout = self.build.frontend if target == FRONTEND else self.build.levels.get(target)
        if layout is None or base % 16 or not EE_START <= base <= EE_END - layout.size:
            raise WrongPatchedGame("Unknown loaded SAC module")
        if self.pine.read_bytes(base + layout.identity_address, len(layout.identity)) != layout.identity:
            raise WrongPatchedGame("Loaded level is not this patched build; incompatible ISO or savestate")
        if tuple(self.pine.batch_read_int32(_LOADER)) != state:
            return None
        return target, base

    def vendor_enabled(self, module: int) -> bool:
        """Whether the level's shop is an Agency vendor; modules shared by two cases check which is loaded."""
        if module not in VENDOR_MODULES:
            return False
        if module not in SHARED_MODULE_VENDORS:
            return True
        flag, vendor_when_set = SHARED_MODULE_VENDORS[module]
        return flag.is_set(self.pine.read_int8(flag.address)) == vendor_when_set

    def configure_frontend(self, base: int) -> None:
        """Tell the title screen which case a new game starts in."""
        name = self.starting_case.case_name
        config = packed([CASE_MODULES[name] if name is not None else 1,
                         int(name == SACCases.ASYANICA_ROOFTOPS), int(name == SACCases.SUCK_AND_JIVE)])
        self.pine.write_bytes(base + self.build.frontend.config_address, config)

    def close(self, *, disarm=True) -> None:
        """Stop holding loads. Pass disarm=False when memory failed verification, so nothing is written."""
        self.barrier.detach(disarm=disarm)
