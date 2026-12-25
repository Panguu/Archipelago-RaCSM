from typing import Any

from CommonClient import logger
from Utils import async_start
from worlds.sac.world import SecretAgentClankWorld

from .commands import BaseCommands
from .common import UT_VERSION, CommonContext, tracker_loaded
from .constants import GAME_NAME
from .features import (
    BoltRewardsMixin,
    DeathLinkCommands,
    DeathLinkMixin,
    LocationsMixin,
    MenuStatusMixin,
    ReceivedItemsMixin,
    RingLinkCommands,
    RingLinkMixin,
    TrapLinkCommands,
    TrapLinkMixin,
    VendorScoutMixin,
)
from .pine_mixin import PineMixin, dynamicpine_loaded
from .storage import DataStorage
from .worker import Command

try:
    from worlds.dynamicpine import DYNAMIC_PINE_VERSION
except ImportError:
    DYNAMIC_PINE_VERSION = None


class SACCommandProcessor(DeathLinkCommands, RingLinkCommands, TrapLinkCommands, BaseCommands):
    pass


class SACContext(
    PineMixin,
    LocationsMixin,
    ReceivedItemsMixin,
    DeathLinkMixin,
    RingLinkMixin,
    TrapLinkMixin,
    VendorScoutMixin,
    MenuStatusMixin,
    BoltRewardsMixin,
    CommonContext,
):
    game = GAME_NAME
    command_processor = SACCommandProcessor
    items_handling = 0b111
    current_planet: str = ""
    tags = CommonContext.tags - {"Tracker"}

    def __init__(self, server_address: str | None, password: str | None) -> None:
        super().__init__(server_address, password)
        self.slot_data: dict[str, Any] = {}
        self.slot_identity: tuple | None = None
        self.storage = DataStorage(self)
        self.debug_logging = False

    async def server_auth(self, password_requested: bool = False) -> None:
        if password_requested and not self.password:
            await super().server_auth(password_requested)
        self._dynamic_pine_auth()
        await self.get_username()
        await self.send_connect(game=self.game)

    async def _send_tags(self, old_tags: set[str]) -> None:
        if self.server and self.server.socket and self.tags != old_tags:
            await self.send_msgs([{"cmd": "ConnectUpdate", "tags": list(self.tags)}])

    def on_package(self, cmd: str, args: dict[str, Any]) -> None:
        super().on_package(cmd, args)
        if cmd == "RoomInfo":
            self.seed_name = args["seed_name"]
        elif cmd == "Connected":
            self._on_connected(args)
        self._on_packet(cmd, args)

    def _on_connected(self, args: dict[str, Any]) -> None:
        self.game_configured = False
        self.game_initialized = False
        identity = (self.seed_name, self.team, self.slot)
        new_slot = identity != self.slot_identity
        self.slot_identity = identity
        self.slot_data = args.get("slot_data", {})
        old_tags = set(self.tags)
        self._on_slot_connected(new_slot)
        async_start(self._send_tags(old_tags))
        async_start(self._configure_game(identity, dict(self.slot_data), self.allowed_location_names()))

    async def _configure_game(self, identity, data, allowed) -> None:
        try:
            await self._worker.request(Command.CONFIGURE, (identity, data, allowed))
            if identity != self.slot_identity:
                return
            await self._on_game_configured()
            if identity != self.slot_identity or self.slot is None or self.exit_event.is_set():
                return
            if self._dynamic_pine_port():
                self.is_connected_to_game = False
                self.game_initialized = False
                await self.connect_to_game()
            self.game_configured = True
        except Exception:
            logger.exception("[SAC] Game worker configuration failed")
            await self.disconnect_from_game()

    async def connection_closed(self) -> None:
        self.game_configured = False
        self.game_initialized = False
        self._on_server_closed()
        async_start(self._tell_worker_offline())
        await super().connection_closed()

    async def _tell_worker_offline(self) -> None:
        try:
            await self._worker.request(Command.AP_DISCONNECTED)
        except Exception:
            logger.debug("[SAC] Worker unavailable while disconnecting", exc_info=True)

    def make_gui(self):
        ui = super().make_gui()
        version = SecretAgentClankWorld.world_version.as_simple_string()
        base_name = "SAC" if tracker_loaded and dynamicpine_loaded else "Secret Agent Clank"
        ui.base_title = f"{base_name} v{version}"
        if dynamicpine_loaded:
            ui.base_title += f" | Dynamic Pine v{DYNAMIC_PINE_VERSION}"
        if tracker_loaded:
            ui.base_title += f" | Universal Tracker {UT_VERSION}"
        ui.base_title += " | Archipelago"
        return ui
