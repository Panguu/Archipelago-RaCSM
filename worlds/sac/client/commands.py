from collections.abc import Awaitable, Callable
from typing import TYPE_CHECKING

from CommonClient import logger
from Utils import async_start

from .common import ClientCommandProcessor
from .worker import Command

if TYPE_CHECKING:
    from .context import SACContext

TOGGLE_MODES = ("toggle", "on", "off", "status")


class SACCommands(ClientCommandProcessor):
    """Base for every feature's /commands; SACCommandProcessor combines them."""

    ctx: "SACContext"

    def _toggle(self, label: str, usage: str, mode: str, enabled: bool,
                apply: Callable[[bool], Awaitable[None]]) -> bool:
        mode = mode.lower()
        if mode not in TOGGLE_MODES:
            logger.warning(f"[SAC] Usage: {usage} [{'|'.join(TOGGLE_MODES)}]")
            return False
        if mode == "status":
            logger.info(f"[SAC] {label} is {'enabled' if enabled else 'disabled'}.")
            return True
        async_start(apply(not enabled if mode == "toggle" else mode == "on"))
        return True


class BaseCommands(SACCommands):
    def _cmd_debug(self, mode: str = "") -> bool:
        """Show diagnostic messages such as hook loads and case changes. /debug [on|off] (toggles by default)."""
        if mode.lower() not in ("", "on", "off"):
            logger.warning("[SAC] Usage: /debug [on|off]")
            return False
        self.ctx.debug_logging = not self.ctx.debug_logging if not mode else mode.lower() == "on"
        logger.info(f"[SAC] Debug messages {'on' if self.ctx.debug_logging else 'off'}.")
        return True

    def _cmd_reconnect(self) -> bool:
        """Try connecting to PCSX2 again after the client gave up."""
        if self.ctx.is_connected_to_game:
            logger.info("[SAC] Already connected to the game.")
            return False
        logger.info("[SAC] Reconnecting to the game...")
        self.ctx.request_game_reconnect()
        return True

    def _cmd_sac_info(self) -> bool:
        """Print slot options and a snapshot from the game worker."""
        logger.info(f"[SAC] Options: {self.ctx.slot_data}")
        async_start(self._print_sac_info())
        return True

    async def _print_sac_info(self) -> None:
        try:
            info = await self.ctx._worker.request(Command.SAC_INFO)
        except Exception as exc:
            logger.warning(f"[SAC] sac_info: {exc}")
            return
        for key, value in info.items():
            logger.info(f"[SAC] {key}: {value}")

    def _cmd_reset_trap(self) -> bool:
        """Turn off every active trap and clear its remaining time."""
        async_start(self._reset_traps())
        return True

    async def _reset_traps(self) -> None:
        try:
            reset = await self.ctx._worker.request(Command.RESET_TRAPS)
        except Exception as exc:
            logger.warning(f"[SAC] reset_trap: {exc}")
            return
        if reset:
            logger.info("[SAC] Traps reset.")
        else:
            logger.warning("[SAC] Could not reset traps; load into a case first.")
