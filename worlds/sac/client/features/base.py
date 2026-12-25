from typing import Any

from worlds.sac.client.worker import Event, TickRequest, TickResult


class ClientFeature:
    """Hooks SACContext calls on every feature mixin. An override calls super() first, so every mixin runs."""

    def _on_slot_connected(self, new_slot: bool) -> None:
        """A slot connected; slot_data is set. new_slot is False when the same slot reconnects."""

    async def _on_game_configured(self) -> None:
        """The worker has this slot's settings."""

    def _on_packet(self, cmd: str, args: dict[str, Any]) -> None:
        pass

    def _on_worker_event(self, kind: Event, value: Any) -> None:
        pass

    def _build_tick(self, request: TickRequest) -> None:
        """Add what this feature sends with the next tick."""

    def _on_tick(self, request: TickRequest, result: TickResult) -> None:
        """The worker ran `request`."""

    def _on_effect_applied(self, name: str) -> None:
        """A received trap or XP filler took effect in game."""

    def _on_server_closed(self) -> None:
        pass
