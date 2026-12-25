from typing import ClassVar

from worlds.sac.constants import EventFlag, GlobalFlag
from worlds.sac.pypine import Pine

from .global_flags import GlobalFlags


class FlagInventory:
    """Reports each location once its flag reads set, until AP confirms it.

    With `rearm`, sync() takes the current flags as already reported and a report is
    forgotten once its flag clears, so it is sent again if the flag is set again.
    Without it, saved completions stay pending until AP accepts them.
    """

    rearm: ClassVar[bool] = False

    def __init__(self, pine: Pine, names) -> None:
        self.pine = pine
        self.names: tuple[str, ...] = tuple(names)
        self.reported: set[str] = set()
        self.found: set[str] = set()
        self.allowed_locations: set[str] | None = None

    def read(self) -> set[str] | None:
        """Names whose flag is set, or None when the flags can't be read right now."""
        raise NotImplementedError

    def sync(self) -> None:
        if self.rearm and (found := self.read()) is not None:
            self.reported = found

    def sync_from_ap(self, checked: set[str]) -> None:
        self.reported.update(name for name in self.names if name in checked)

    def check(self) -> list[str]:
        found = self.read()
        if found is None:
            return []
        self.found = found
        if self.rearm:
            self.reported &= found
        return [name for name in self.names
                if name in found and name not in self.reported
                and (self.allowed_locations is None or name in self.allowed_locations)]

    def confirm(self, name: str) -> None:
        """Stop reporting `name`; call only once AP has accepted the check."""
        self.reported.add(name)

    def __repr__(self) -> str:
        return f"{type(self).__name__}(reported={len(self.reported)}/{len(self.names)})"


class EventFlagInventory(FlagInventory):
    """Locations whose flag is a mask over one fixed byte of EE memory."""

    rearm = True
    flags: ClassVar[dict[str, EventFlag]]

    def __init__(self, pine: Pine) -> None:
        super().__init__(pine, self.flags)

    def read(self) -> set[str]:
        return {name for name, flag in self.flags.items() if flag.is_set(self.pine.read_int8(flag.address))}


class GlobalFlagInventory(FlagInventory):
    """Locations whose flag lives in the save's global flag array."""

    flags: dict[str, GlobalFlag]

    def __init__(self, pine: Pine, names=None) -> None:
        super().__init__(pine, self.flags if names is None else names)
        self.global_flags = GlobalFlags(pine)
        self.valid = False

    def bind(self, pointer_address: int | None) -> None:
        """The level's global flag pointer; None while no level is bound."""
        self.global_flags.pointer_address = pointer_address
        self.valid = pointer_address is not None

    def invalidate(self) -> None:
        self.bind(None)

    def read(self) -> set[str] | None:
        if not self.valid or not self.flags:
            return None
        first = min(flag.index for flag in self.flags.values())
        last = max(flag.index for flag in self.flags.values())
        data = self.global_flags.read(first, last - first + 1)
        if data is None:
            return None
        return {name for name, flag in self.flags.items() if flag.is_set(data[flag.index - first])}
