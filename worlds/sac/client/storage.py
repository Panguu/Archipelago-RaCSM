import asyncio
from typing import TYPE_CHECKING, Any

from Utils import async_start

if TYPE_CHECKING:
    from .context import SACContext


class DataStorage:
    """This slot's keys in the server's DataStorage."""

    def __init__(self, ctx: "SACContext") -> None:
        self.ctx = ctx

    def key(self, name: str) -> str:
        return f"secret_agent_clank_{name}_{self.ctx.team}_{self.ctx.slot}"

    async def load(self, defaults: dict[str, Any]) -> dict[str, Any] | None:
        """Read each key, creating it with its default if missing; None if the slot changed while waiting."""
        identity = self.ctx.slot_identity
        keys = {name: self.key(name) for name in defaults}
        for key in keys.values():
            self.ctx.stored_data.pop(key, None)
        await self.ctx.send_msgs([
            {"cmd": "Set", "key": keys[name], "default": default, "want_reply": True,
             "operations": [{"operation": "default", "value": default}]}
            for name, default in defaults.items()
        ])
        while not all(key in self.ctx.stored_data for key in keys.values()):
            if identity != self.ctx.slot_identity or self.ctx.exit_event.is_set():
                return None
            await asyncio.sleep(0.1)
        if identity != self.ctx.slot_identity:
            return None
        return {name: self.ctx.stored_data[key] for name, key in keys.items()}

    def save(self, values: dict[str, Any], operation: str = "replace") -> None:
        async_start(self.ctx.send_msgs([
            {"cmd": "Set", "key": self.key(name), "operations": [{"operation": operation, "value": value}]}
            for name, value in values.items()
        ]))
