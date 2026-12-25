import asyncio
from traceback import format_exc

from CommonClient import logger
from worlds.sac.constants import CASE_ID_TO_CASE

from .constants import (
    DEFAULT_PINE_PORT,
    GAME_CONNECT_ATTEMPTS,
    GAME_CONNECT_RETRY_S,
    GAME_NAME,
    PINE_CONNECT_SETTLE_DELAY_S,
    POLL_INTERVAL,
)
from .features import ClientFeature
from .worker import Command, Event, GameConnectionLost, GameWorker, TickRequest

try:
    from worlds.dynamicpine import get_pending_auth, get_pine_port, launched_via_hub
    dynamicpine_loaded = True
except ImportError:
    dynamicpine_loaded = False


class PineMixin(ClientFeature):
    """The client side of the game connection. The worker process owns PINE itself."""

    is_connected_to_game: bool = False
    game_initialized: bool = False
    game_configured: bool = False
    last_server_message: str | None = None

    def __init__(self, *args, **kwargs) -> None:
        super().__init__(*args, **kwargs)
        self._worker = GameWorker(self._receive_worker_event)
        self._pine_port = DEFAULT_PINE_PORT
        self._settle_pending = False
        self._connect_attempts = 0
        self._connect_reason: str | None = None
        self._reconnect_requested = asyncio.Event()

    def _receive_worker_event(self, kind, value, identity=None) -> None:
        if identity is not None and identity != self.slot_identity:
            return
        if kind == Event.LOG:
            logger.info(value)
        elif kind == Event.DEBUG:
            if self.debug_logging:
                logger.info(value)
        else:
            self._on_worker_event(kind, value)

    async def disconnect_from_game(self) -> None:
        self.is_connected_to_game = False
        self.game_initialized = False
        try:
            await self._worker.request(Command.DISCONNECT)
        except Exception:
            logger.warning("[SAC] Worker could not restore the loader barrier. "
                           "Restart the game if loading is held.", exc_info=True)

    async def connect_to_game(self) -> tuple[bool, str | None]:
        """Try once to connect to the patched game; on failure, also say why."""
        return await self._worker.request(Command.CONNECT, self._pine_port)

    def request_game_reconnect(self) -> None:
        self._connect_attempts = 0
        self._reconnect_requested.set()

    def _dynamic_pine_auth(self) -> None:
        """Use the slot name the Dynamic Pine hub launched us with."""
        if self.auth or not dynamicpine_loaded or not launched_via_hub():
            return
        pending = get_pending_auth()
        if pending:
            self.auth = pending

    def _dynamic_pine_port(self) -> bool:
        """Switch to the PCSX2 instance the Dynamic Pine hub started for this slot; True if the port changed."""
        if not self.auth or not dynamicpine_loaded or not launched_via_hub():
            return False
        port = get_pine_port(GAME_NAME, self.auth)
        if port is None or port == self._pine_port:
            return False
        self._pine_port = port
        return True

    async def _wait_for(self, event: asyncio.Event, timeout: float | None = None) -> None:
        """Wait for `event`, the client exiting or `timeout`, whichever comes first."""
        waits = [asyncio.create_task(event.wait()), asyncio.create_task(self.exit_event.wait())]
        try:
            await asyncio.wait(waits, timeout=timeout, return_when=asyncio.FIRST_COMPLETED)
        finally:
            for wait in waits:
                wait.cancel()

    async def _retry_game_connection(self) -> None:
        """Retry, saying why only when the reason changes, then wait for /reconnect."""
        ready, reason = await self.connect_to_game()
        if ready:
            self._connect_attempts = 0
            self._connect_reason = None
            return
        if reason != self._connect_reason:
            self._connect_reason = reason
            logger.warning(f"Could not connect to {GAME_NAME}: {reason}")
        self._connect_attempts += 1
        self._reconnect_requested.clear()
        if self._connect_attempts < GAME_CONNECT_ATTEMPTS:
            await self._wait_for(self._reconnect_requested, GAME_CONNECT_RETRY_S)
            return
        logger.warning(f"Unable to connect to {GAME_NAME}. Type /reconnect to try again.")
        self._connect_reason = None
        await self._wait_for(self._reconnect_requested)

    async def _lose_game_connection(self) -> None:
        was_connected = self.is_connected_to_game
        await self.disconnect_from_game()
        if was_connected:
            logger.info(f"Lost connection to {GAME_NAME}. Reconnecting...")

    def _report_server_wait(self) -> None:
        if self.slot is not None:
            self.last_server_message = None
        elif self.last_server_message is None:
            self.last_server_message = "Waiting for player to connect to server"
            logger.info(self.last_server_message)

    async def game_watcher(self) -> None:
        """Keep PCSX2 connected and tick the game until the client exits."""
        logger.info(f"Starting {GAME_NAME} Connector")
        while not self.exit_event.is_set():
            if not self._worker.available:
                logger.error("[SAC] Game worker stopped; restart the client (and the game if loading is held).")
                return
            try:
                self._report_server_wait()
                ticking = self.slot is not None and self.game_configured
                # A tick fails when the game is lost, so only check the connection when not ticking.
                if not (ticking and self.is_connected_to_game) and not await self._worker.request(
                        Command.CONNECTION_STATE):
                    if self.is_connected_to_game:
                        await self._lose_game_connection()
                    await self._retry_game_connection()
                    continue
                if not self.is_connected_to_game:
                    logger.info(f"Connected to {GAME_NAME}")
                    self.is_connected_to_game = True
                    self._settle_pending = True
                    if not ticking:
                        logger.info("Waiting for server connection...")
                if ticking:
                    await self._tick_game()
            except GameConnectionLost:
                await self._lose_game_connection()
            except Exception:
                logger.error(format_exc())
                await self.disconnect_from_game()
            await asyncio.sleep(POLL_INTERVAL)
        logger.info(f"{GAME_NAME} Client Shutdown")

    async def _tick_game(self) -> None:
        if self._settle_pending:
            await asyncio.sleep(PINE_CONNECT_SETTLE_DELAY_S)
            self._settle_pending = False
        request = TickRequest()
        self._build_tick(request)
        result = await self._worker.request(Command.TICK, request)
        self._on_tick(request, result)
        self.game_initialized = True

    def _on_tick(self, request, result):
        super()._on_tick(request, result)
        case = CASE_ID_TO_CASE.get(result.case_id)
        if case is not None:
            self.current_planet = case.planet
