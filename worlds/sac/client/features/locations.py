from CommonClient import logger
from NetUtils import ClientStatus
from Utils import async_start
from worlds.sac.client.worker import Event
from worlds.sac.locations import LOCATION_NAME_TO_ID

from .base import ClientFeature


class LocationsMixin(ClientFeature):
    def __init__(self, *args, **kwargs) -> None:
        super().__init__(*args, **kwargs)
        self.location_name_to_id = dict(LOCATION_NAME_TO_ID)
        self.location_id_to_name = {location_id: name for name, location_id in LOCATION_NAME_TO_ID.items()}
        self._locally_checked: set[int] = set()
        self._checked_sent: set[int] = set()
        self._checking: set[int] = set()
        self._warned_locations: set[str] = set()

    def _on_slot_connected(self, new_slot):
        super()._on_slot_connected(new_slot)
        if new_slot:
            self._locally_checked.clear()

    async def _on_game_configured(self):
        await super()._on_game_configured()
        self._checked_sent.clear()

    def allowed_location_names(self) -> set[str]:
        return {name for name, location_id in self.location_name_to_id.items() if location_id in self.server_locations}

    def _on_worker_event(self, kind, value):
        super()._on_worker_event(kind, value)
        if kind == Event.LOCATION:
            self.check_location(value)
        elif kind == Event.GOAL:
            self.finished_game = True
            async_start(self.send_msgs([{"cmd": "StatusUpdate", "status": ClientStatus.CLIENT_GOAL}]))

    def _warn_location(self, name: str, message: str) -> None:
        if name not in self._warned_locations:
            self._warned_locations.add(name)
            logger.warning(message)

    def check_location(self, name: str) -> bool:
        """Send a location check; False if `name` isn't a location in this seed."""
        location_id = self.location_name_to_id.get(name)
        if location_id is None:
            self._warn_location(name, f"[SAC] Unknown location {name!r}")
            return False
        if location_id in self._locally_checked or location_id in self.checked_locations:
            return True
        if location_id not in self.server_locations:
            self._warn_location(name, f"[SAC] {name!r} isn't a location in this seed. "
                                      "Was it generated with these options?")
            return False
        self._locally_checked.add(location_id)
        async_start(self.check_locations({location_id}))
        return True

    def _build_tick(self, request):
        super()._build_tick(request)
        self._checking = ((self.checked_locations | self._locally_checked) - self._checked_sent) & set(
            self.location_id_to_name)
        request.checked = tuple(self.location_id_to_name[location_id] for location_id in self._checking)

    def _on_tick(self, request, result):
        super()._on_tick(request, result)
        self._checked_sent |= self._checking
