from Utils import async_start
from worlds.sac.client.worker import Command, Event

from .base import ClientFeature

DELIVERED_DEFAULT = {"count": 0, "starting_delivered": False}


class BoltRewardsMixin(ClientFeature):
    """Keeps bolt rewards in DataStorage so a reconnect never grants them twice."""

    async def _on_game_configured(self):
        await super()._on_game_configured()
        async_start(self._load_bolt_state())

    async def _load_bolt_state(self) -> None:
        values = await self.storage.load({"delivered_bolts": DELIVERED_DEFAULT, "pending_bolts": None})
        if values is None:
            return
        delivered = values["delivered_bolts"]
        await self._worker.request(Command.LOAD_BOLTS, {
            "starting_bolts": self.slot_data["starting_bolts"],
            "delivered": delivered["count"],
            "starting_delivered": delivered["starting_delivered"],
            "pending": values["pending_bolts"],
        })

    def _on_worker_event(self, kind, value):
        super()._on_worker_event(kind, value)
        if kind == Event.BOLTS:
            delivered, pending = value
            self.storage.save({"delivered_bolts": delivered, "pending_bolts": pending})
