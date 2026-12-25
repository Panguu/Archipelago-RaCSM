import time

from CommonClient import logger
from Utils import async_start
from worlds.sac.client.commands import SACCommands
from worlds.sac.constants import TRAPS_BY_LINK_NAME, TRAPS_BY_NAME

from .base import ClientFeature

TRAP_LINK_TAG = "TrapLink"


class TrapLinkMixin(ClientFeature):
    def __init__(self, *args, **kwargs) -> None:
        super().__init__(*args, **kwargs)
        self.trap_link_enabled = False
        self._linked_traps: list[str] = []

    def _on_slot_connected(self, new_slot):
        super()._on_slot_connected(new_slot)
        self._enable_trap_link(bool(self.slot_data["trap_link"]))

    def _enable_trap_link(self, enabled: bool) -> None:
        self.trap_link_enabled = enabled
        self._linked_traps.clear()
        if enabled:
            self.tags.add(TRAP_LINK_TAG)
        else:
            self.tags.discard(TRAP_LINK_TAG)

    async def set_trap_link(self, enabled: bool) -> None:
        old_tags = set(self.tags)
        self._enable_trap_link(enabled)
        await self._send_tags(old_tags)
        logger.info(f"[SAC] Trap Link {'enabled' if enabled else 'disabled'}.")

    def _trap_link_source(self) -> str:
        return self.player_names.get(self.slot, self.username or "")

    def _on_packet(self, cmd, args):
        super()._on_packet(cmd, args)
        if cmd != "Bounced" or not self.trap_link_enabled or TRAP_LINK_TAG not in args.get("tags", ()):
            return
        data = args.get("data", {})
        trap = TRAPS_BY_LINK_NAME.get(data.get("trap_name"))
        if trap is not None and data.get("source") != self._trap_link_source():
            self._linked_traps.append(trap.name)
            logger.info(f"[SAC] Trap Link: {data.get('source', 'someone')} sent a {trap.name}.")

    def _on_effect_applied(self, name):
        """Share a trap received as an item. Linked traps aren't sent back out."""
        super()._on_effect_applied(name)
        trap = TRAPS_BY_NAME.get(name)
        if trap is None or not self.trap_link_enabled or self.slot is None:
            return
        async_start(self.send_msgs([{"cmd": "Bounce", "tags": [TRAP_LINK_TAG], "data": {
            "time": time.time(), "source": self._trap_link_source(), "trap_name": trap.link_name}}]))

    def _build_tick(self, request):
        super()._build_tick(request)
        request.linked_traps = tuple(self._linked_traps)

    def _on_tick(self, request, result):
        super()._on_tick(request, result)
        del self._linked_traps[:result.linked_traps_applied]


class TrapLinkCommands(SACCommands):
    def _cmd_traplink(self, mode: str = "toggle") -> bool:
        """Turn Trap Link on or off for this session. /traplink [toggle|on|off|status]"""
        return self._toggle("Trap Link", "/traplink", mode, self.ctx.trap_link_enabled, self.ctx.set_trap_link)
