from Utils import async_start
from worlds.sac.client.worker import ReceivedItem
from worlds.sac.constants import TRAPS_BY_NAME, SACFiller

from .base import ClientFeature

EFFECT_ITEMS = frozenset({*TRAPS_BY_NAME, SACFiller.NANOTECH_XP, SACFiller.WEAPON_XP})


class ReceivedItemsMixin(ClientFeature):
    """Received items, their in-game notifications, and traps and XP filler applied once each."""

    def __init__(self, *args, **kwargs) -> None:
        super().__init__(*args, **kwargs)
        self._items_sent = 0
        self._notify_from: int | None = None
        self._notified = 0
        self._processed_effects: int | None = None
        self._tick_names: list[str] = []
        self._sent_notices: list[tuple[str, str, int]] = []
        self._hint_notices: list[tuple[str, str, str, int]] = []

    def _on_slot_connected(self, new_slot):
        super()._on_slot_connected(new_slot)
        self._processed_effects = None
        if new_slot:
            self._notify_from = None
            self._notified = 0
            self._sent_notices.clear()
            self._hint_notices.clear()

    async def _on_game_configured(self):
        await super()._on_game_configured()
        self._items_sent = 0
        async_start(self._load_processed_effects())

    async def _load_processed_effects(self) -> None:
        values = await self.storage.load({"processed_traps": 0})
        if values is not None:
            self._processed_effects = values["processed_traps"]

    def _on_packet(self, cmd, args):
        super()._on_packet(cmd, args)
        if cmd == "ReceivedItems" and self._notify_from is None:
            self._notify_from = len(self.items_received)
        elif cmd == "PrintJSON" and args.get("type") == "ItemSend":
            self._queue_sent_notice(args)
        elif cmd == "PrintJSON" and args.get("type") == "Hint":
            self._queue_hint_notice(args)

    def _queue_sent_notice(self, args) -> None:
        item, receiver = args["item"], args["receiving"]
        # Self-finds already show as received.
        if item.player != self.slot or receiver == self.slot:
            return
        self._sent_notices.append((self.item_names.lookup_in_slot(item.item, receiver),
                                   self.player_names.get(receiver, f"Player {receiver}"), item.flags))

    def _queue_hint_notice(self, args) -> None:
        item, receiver = args["item"], args["receiving"]
        if args.get("found") or self.slot not in (item.player, receiver):
            return
        self._hint_notices.append((self.item_names.lookup_in_slot(item.item, receiver),
                                   self.player_names.get(receiver, f"Player {receiver}"),
                                   self.location_names.lookup_in_slot(item.location, item.player), item.flags))

    def _build_tick(self, request):
        super()._build_tick(request)
        names = [self.item_names[self.game].get(item.item, "") for item in self.items_received]
        notify_from = len(names) if self._notify_from is None else max(self._notify_from, self._notified)
        request.items_from = self._items_sent
        request.items = tuple(
            ReceivedItem(names[index], self.player_names.get(item.player, f"Player {item.player}"), item.flags,
                         index >= notify_from)
            for index, item in enumerate(self.items_received[self._items_sent:], self._items_sent)
        )
        request.sent_notices = tuple(self._sent_notices)
        request.hint_notices = tuple(self._hint_notices)
        if self._processed_effects is not None:
            request.effects = tuple(name for name in names[self._processed_effects:] if name in EFFECT_ITEMS)
        self._tick_names = names

    def _on_tick(self, request, result):
        super()._on_tick(request, result)
        self._items_sent = request.items_from + len(request.items)
        self._notified = max(self._notified, self._items_sent)
        del self._sent_notices[:len(request.sent_notices)]
        del self._hint_notices[:len(request.hint_notices)]
        if self._processed_effects is not None:
            self._advance_effects(result.effects_applied)

    def _advance_effects(self, applied: int) -> None:
        """Move past every item handled this tick, stopping at the first effect that didn't apply."""
        start = index = self._processed_effects
        while index < len(self._tick_names):
            name = self._tick_names[index]
            if name in EFFECT_ITEMS:
                if not applied:
                    break
                applied -= 1
                self._on_effect_applied(name)
            index += 1
        if index != start:
            self._processed_effects = index
            self.storage.save({"processed_traps": index})
