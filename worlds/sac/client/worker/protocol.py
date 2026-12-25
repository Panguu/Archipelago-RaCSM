from dataclasses import dataclass
from enum import StrEnum


class Command(StrEnum):
    CONNECT = "connect"
    CONNECTION_STATE = "connection_state"
    DISCONNECT = "disconnect"
    SHUTDOWN = "shutdown"
    CONFIGURE = "configure"
    TICK = "tick"
    UPDATE_SETTINGS = "update_settings"
    AP_DISCONNECTED = "ap_disconnected"
    LOAD_BOLTS = "load_bolts"
    RESET_TRAPS = "reset_traps"
    SAC_INFO = "sac_info"


CONNECTION_COMMANDS = frozenset({
    Command.CONNECT,
    Command.CONNECTION_STATE,
    Command.DISCONNECT,
    Command.SHUTDOWN,
})


class GameConnectionLost(Exception):
    """PCSX2 stopped answering, or stopped running the patched game. The worker itself is fine."""


class Event(StrEnum):
    LOG = "log"
    DEBUG = "debug"
    LOCATION = "location"
    GOAL = "goal"
    DEATH = "death"
    BOLTS = "bolts"


@dataclass(frozen=True)
class ReceivedItem:
    name: str
    sender: str
    flags: int
    notify: bool


@dataclass
class TickRequest:
    checked: tuple[str, ...] = ()
    items_from: int = 0
    items: tuple[ReceivedItem, ...] = ()
    effects: tuple[str, ...] = ()
    linked_traps: tuple[str, ...] = ()
    rings_in: int = 0
    deaths_in: tuple[tuple[str, str], ...] = ()
    death_notices: tuple[str, ...] = ()
    sent_notices: tuple[tuple[str, str, int], ...] = ()
    hint_notices: tuple[tuple[str, str, str, int], ...] = ()
    scouts: dict | None = None
    menu_status: tuple[frozenset[str], frozenset[str] | None] | None = None


@dataclass
class TickResult:
    case_id: int | None = None
    vendor_active: bool = False
    vendor_locations: tuple[str, ...] = ()
    rings_out: int = 0
    rings_in_applied: bool = False
    effects_applied: int = 0
    linked_traps_applied: int = 0
    settled: bool = False
