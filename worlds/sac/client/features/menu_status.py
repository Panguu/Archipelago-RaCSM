from worlds.sac.client.common import tracker_loaded

from .base import ClientFeature


class MenuStatusMixin(ClientFeature):
    """Tells the game which locations are hinted, and which Universal Tracker has in logic."""

    def __init__(self, *args, **kwargs) -> None:
        super().__init__(*args, **kwargs)
        self._in_logic: frozenset[str] | None = None
        self._menu_version = 0
        self._menu_sent = -1
        self._menu_sending = 0
        if tracker_loaded:
            self.update_callback = self._on_tracker_update

    def _hints_key(self) -> str:
        return f"_read_hints_{self.team}_{self.slot}"

    def _on_slot_connected(self, new_slot):
        super()._on_slot_connected(new_slot)
        if new_slot:
            self._in_logic = None
        self._menu_version += 1

    async def _on_game_configured(self):
        await super()._on_game_configured()
        self._menu_sent = -1

    def _on_packet(self, cmd, args):
        super()._on_packet(cmd, args)
        if cmd in ("ReceivedItems", "RoomUpdate") or (
                cmd in ("Retrieved", "SetReply") and self._hints_key() in (args.get("keys") or {args.get("key")})):
            self._menu_version += 1

    def _on_tracker_update(self, locations: list[str]) -> bool:
        self._in_logic = frozenset(locations)
        self._menu_version += 1
        return True

    def _build_tick(self, request):
        super()._build_tick(request)
        self._menu_sending = self._menu_version
        if self._menu_sent == self._menu_version:
            return
        hints = self.stored_data.get(self._hints_key()) or []
        hinted = frozenset(self.location_id_to_name[hint["location"]] for hint in hints
                           if hint["finding_player"] == self.slot and not hint["found"]
                           and hint["location"] in self.location_id_to_name)
        request.menu_status = (hinted, self._in_logic)

    def _on_tick(self, request, result):
        super()._on_tick(request, result)
        if request.menu_status is not None:
            self._menu_sent = self._menu_sending
