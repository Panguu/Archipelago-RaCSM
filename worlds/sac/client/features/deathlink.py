import time
from typing import Any

from CommonClient import logger
from Utils import async_start
from worlds.sac.client.commands import SACCommands
from worlds.sac.client.worker import Command, Event
from worlds.sac.constants.deathlink import UNKNOWN_OPERATIVE, DeathCause

from .base import ClientFeature

DEATH_LINK_TAG = "DeathLink"


class DeathLinkMixin(ClientFeature):
    def __init__(self, *args, **kwargs) -> None:
        super().__init__(*args, **kwargs)
        self.death_link_enabled = False
        self._deaths_in: list[tuple[str, str]] = []
        self._death_notices: list[str] = []

    def _on_slot_connected(self, new_slot):
        super()._on_slot_connected(new_slot)
        self.death_link_enabled = bool(self.slot_data["death_link"])
        self._deaths_in.clear()
        if self.death_link_enabled:
            self.tags.add(DEATH_LINK_TAG)
        else:
            self.tags.discard(DEATH_LINK_TAG)

    async def set_death_link(self, enabled: bool) -> None:
        self.death_link_enabled = enabled
        await self._worker.request(Command.UPDATE_SETTINGS, {"death_link": enabled})
        await self.update_death_link(enabled)
        logger.info(f"[SAC] DeathLink {'enabled' if enabled else 'disabled'}.")

    def _on_worker_event(self, kind, value):
        super()._on_worker_event(kind, value)
        if kind == Event.DEATH:
            self._send_death_link(value)

    def _send_death_link(self, death: dict[str, str | None]) -> None:
        if death["planet"]:
            self.current_planet = death["planet"]
        if not self.death_link_enabled:
            return
        # The tracker reports each failed attempt once. A quick retry is a
        # distinct failure even if it happens inside the normal death cooldown.
        cause = DeathCause(death["cause"])
        if cause != DeathCause.MISSION_FAILURE and time.time() - self.last_death_link < 1:
            return
        planet = self.current_planet or "an unknown planet"
        message = cause.message(self.auth or "Ratchet", planet, death.get("operative") or UNKNOWN_OPERATIVE)
        async_start(self.send_death(message))
        self._death_notices.append(message)

    def on_deathlink(self, data: dict[str, Any]) -> None:
        # Old, or one we sent.
        if data.get("time", 0) <= self.last_death_link:
            return
        super().on_deathlink(data)
        if self.death_link_enabled and self.game_initialized:
            source = data.get("source", "Unknown")
            self._deaths_in.append((source, data.get("cause") or f"{source} died"))

    def _build_tick(self, request):
        super()._build_tick(request)
        request.deaths_in = tuple(self._deaths_in)
        request.death_notices = tuple(self._death_notices)

    def _on_tick(self, request, result):
        super()._on_tick(request, result)
        del self._deaths_in[:len(request.deaths_in)]
        del self._death_notices[:len(request.death_notices)]


class DeathLinkCommands(SACCommands):
    def _cmd_deathlink(self, mode: str = "toggle") -> bool:
        """Turn DeathLink on or off for this session. /deathlink [toggle|on|off|status]"""
        return self._toggle("DeathLink", "/deathlink", mode, self.ctx.death_link_enabled,
                            self.ctx.set_death_link)
