import time

from CommonClient import logger
from Utils import async_start
from worlds.sac.client.commands import SACCommands
from worlds.sac.client.worker import Command
from worlds.sac.constants.options import RingLinkBaseMultiplierOptions, RingLinkOptions

from .base import ClientFeature

RING_LINK_TAG = "RingLink"
SEND_INTERVAL = 0.5


class RingLinkMixin(ClientFeature):
    def __init__(self, *args, **kwargs) -> None:
        super().__init__(*args, **kwargs)
        self.ring_link_mode = RingLinkOptions.OFF
        self.ring_link_base = RingLinkBaseMultiplierOptions.DEFAULT
        self._ring_link_source = time.time()
        self._ring_link_outgoing = 0
        self._ring_link_pending = 0
        self._ring_link_sent_at = 0.0

    @property
    def ring_link_enabled(self) -> bool:
        return self.ring_link_mode != RingLinkOptions.OFF

    def _on_slot_connected(self, new_slot):
        super()._on_slot_connected(new_slot)
        self.ring_link_base = self.slot_data["ring_link_base_multiplier"]
        self._set_ring_link_mode(self.slot_data["ring_link"])

    def _set_ring_link_mode(self, mode: int) -> None:
        self.ring_link_mode = mode
        self._ring_link_outgoing = 0
        self._ring_link_pending = 0
        if self.ring_link_enabled:
            self.tags.add(RING_LINK_TAG)
        else:
            self.tags.discard(RING_LINK_TAG)

    async def set_ring_link(self, enabled: bool) -> None:
        chosen = self.slot_data.get("ring_link", RingLinkOptions.OFF)
        mode = (chosen if chosen != RingLinkOptions.OFF else RingLinkOptions.ON) if enabled else RingLinkOptions.OFF
        old_tags = set(self.tags)
        self._set_ring_link_mode(mode)
        await self._worker.request(Command.UPDATE_SETTINGS, {"ring_link": mode})
        await self._send_tags(old_tags)
        logger.info(f"[SAC] Ring Link {'enabled' if self.ring_link_enabled else 'disabled'}.")

    async def set_ring_link_base(self, base: int) -> None:
        self.ring_link_base = await self._worker.request(Command.UPDATE_SETTINGS, {"ring_link_base_multiplier": base})
        logger.info(f"[SAC] Ring Link base set to {self.ring_link_base} bolts per ring.")

    def _on_packet(self, cmd, args):
        super()._on_packet(cmd, args)
        if cmd != "Bounced" or not self.ring_link_enabled or RING_LINK_TAG not in args.get("tags", ()):
            return
        data = args.get("data", {})
        amount = data.get("amount")
        if data.get("source") != self._ring_link_source and isinstance(amount, int):
            self._ring_link_pending += amount

    def _build_tick(self, request):
        super()._build_tick(request)
        if self.ring_link_enabled:
            request.rings_in = self._ring_link_pending

    def _on_tick(self, request, result):
        super()._on_tick(request, result)
        if not self.ring_link_enabled or self.slot is None:
            return
        if result.rings_in_applied:
            self._ring_link_pending -= request.rings_in
        self._ring_link_outgoing += result.rings_out
        now = time.monotonic()
        if self._ring_link_outgoing and now - self._ring_link_sent_at >= SEND_INTERVAL:
            self._ring_link_sent_at = now
            amount, self._ring_link_outgoing = self._ring_link_outgoing, 0
            async_start(self.send_msgs([{"cmd": "Bounce", "tags": [RING_LINK_TAG], "data": {
                "time": time.time(), "source": self._ring_link_source, "amount": amount}}]))


class RingLinkCommands(SACCommands):
    def _cmd_ringlink(self, mode: str = "toggle") -> bool:
        """Turn Ring Link on or off for this session. /ringlink [toggle|on|off|status]"""
        return self._toggle("Ring Link", "/ringlink", mode, self.ctx.ring_link_enabled, self.ctx.set_ring_link)

    def _cmd_ringlink_base_multiplier(self, value: str = "") -> bool:
        """Set how many bolts one ring is worth for this session. /ringlink_base_multiplier [100-10000]"""
        if not value:
            logger.info(f"[SAC] Ring Link base is {self.ctx.ring_link_base} bolts per ring.")
            return True
        low, high = RingLinkBaseMultiplierOptions.RANGE_START, RingLinkBaseMultiplierOptions.RANGE_END
        if not value.isdigit() or not low <= int(value) <= high:
            logger.warning(f"[SAC] Usage: /ringlink_base_multiplier <{low}-{high}>")
            return False
        async_start(self.ctx.set_ring_link_base(int(value)))
        return True
