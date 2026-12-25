from Utils import async_start
from worlds.sac.client.vendor_scouts import VendorScouts
from worlds.sac.constants.options import SendScoutedLocationsOptions
from worlds.sac.locations import LOCATION_NAME_TO_ID

from .base import ClientFeature


class VendorScoutMixin(ClientFeature):
    """Scouts what open vendors and challenge rewards hold, and passes the results to the game."""

    def __init__(self, *args, **kwargs) -> None:
        super().__init__(*args, **kwargs)
        self.vendor_scouts = VendorScouts(LOCATION_NAME_TO_ID)
        self._scouted: set[int] = set()
        self._hinted_modules: set[int] = set()
        self._rewards_version = 0
        self._rewards_sent = -1
        self._rewards_sending = 0

    def _on_slot_connected(self, new_slot):
        super()._on_slot_connected(new_slot)
        self.vendor_scouts.rewards.clear()
        self._scouted.clear()
        self._hinted_modules.clear()
        self._rewards_version += 1

    async def _on_game_configured(self):
        await super()._on_game_configured()
        self._rewards_sent = -1
        request = self.vendor_scouts.challenge_request(self.server_locations)
        if request["locations"]:
            async_start(self.send_msgs([request]))

    def _hints_for(self, kind: int) -> bool:
        return self.slot_data["send_scouted_locations"] in (SendScoutedLocationsOptions.ALL, kind)

    def _on_packet(self, cmd, args):
        super()._on_packet(cmd, args)
        if cmd in ("LocationInfo", "DataPackage", "RoomUpdate"):
            self.vendor_scouts.update(
                self.locations_info.values(), self.item_names.lookup_in_slot,
                lambda slot: self.player_names.get(slot, f"Player {slot}"))
            self._rewards_version += 1

    def _build_tick(self, request):
        super()._build_tick(request)
        self._rewards_sending = self._rewards_version
        if self._rewards_sent != self._rewards_version:
            request.scouts = dict(self.vendor_scouts.rewards)

    def _on_tick(self, request, result):
        super()._on_tick(request, result)
        if request.scouts is not None:
            self._rewards_sent = self._rewards_sending
        if self.slot is None:
            return
        self._hint_level_challenges(result.case_id)
        if not result.vendor_active:
            return
        scout = self.vendor_scouts.request(self.server_locations, result.vendor_locations,
                                           hint=self._hints_for(SendScoutedLocationsOptions.VENDOR))
        new_ids = [location_id for location_id in scout["locations"] if location_id not in self._scouted]
        if new_ids:
            self._scouted.update(new_ids)
            async_start(self.send_msgs([{**scout, "locations": new_ids}]))

    def _hint_level_challenges(self, module) -> None:
        """Hint a level's challenges once a session, when it first loads."""
        if (module is None or module in self._hinted_modules
                or not self._hints_for(SendScoutedLocationsOptions.CHALLENGE)):
            return
        self._hinted_modules.add(module)
        request = self.vendor_scouts.level_hint_request(module, self.server_locations)
        if request["locations"]:
            async_start(self.send_msgs([request]))
