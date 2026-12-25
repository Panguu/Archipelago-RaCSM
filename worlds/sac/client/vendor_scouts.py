from dataclasses import dataclass

from worlds.sac.constants import CASE_MODULES, CHALLENGE_BONUS_LOCATIONS, VENDOR_ITEMS, WEAPON_MODS, WEAPONS
from worlds.sac.core.patches.menu_rewards import CHALLENGE_CASES, CHALLENGES, case_challenges


@dataclass(frozen=True)
class VendorReward:
    location_id: int
    item_id: int
    recipient_slot: int
    item_name: str
    recipient_name: str
    flags: int

    @property
    def description(self):
        return f"{self.item_name}\nFor {self.recipient_name}"


class VendorScouts:
    """Which location each vendor row sells, and what scouting found there."""

    def __init__(self, location_ids: dict[str, int]):
        rows = {
            **{(0, item.slot): item.location for item in VENDOR_ITEMS},
            **{(3, mod.mod_id): mod.location for mod in WEAPON_MODS if mod.location},
            **{(4, weapon.slot): weapon.titan_location for weapon in WEAPONS if weapon.can_titan},
        }
        self.locations = {row: location_ids[name] for row, name in rows.items() if name in location_ids}
        self.location_ids = location_ids
        self.challenges = {location_ids[name] for name in CHALLENGES.values() if name in location_ids}
        self.bonuses = {location_ids[name] for name in CHALLENGE_BONUS_LOCATIONS.values() if name in location_ids}
        self.challenges_by_module: dict[int, set[int]] = {}
        for case in CHALLENGE_CASES:
            self.challenges_by_module.setdefault(CASE_MODULES[case], set()).update(
                location_ids[name] for name in case_challenges(case) if name in location_ids)
        self.rewards: dict[int, VendorReward] = {}

    def challenge_request(self, server_locations):
        """Every reward the challenge menus show, without hinting any of them."""
        return {"cmd": "LocationScouts", "create_as_hint": 0,
                "locations": sorted((self.challenges | self.bonuses).intersection(server_locations))}

    def level_hint_request(self, module, server_locations):
        """Hints for the challenges on the loaded level's challenge screen."""
        return {"cmd": "LocationScouts", "create_as_hint": 2,
                "locations": sorted(self.challenges_by_module.get(module, set()).intersection(server_locations))}

    def request(self, server_locations, vendor_locations, hint: bool):
        locations = sorted({self.location_ids[name] for name in vendor_locations if name in self.location_ids}
                           & set(server_locations))
        return {"cmd": "LocationScouts", "locations": locations, "create_as_hint": 2 if hint else 0}

    def update(self, items, item_name, player_name):
        allowed = set(self.locations.values()) | self.challenges | self.bonuses
        for item in items:
            if item.location in allowed:
                self.rewards[item.location] = VendorReward(
                    item.location, item.item, item.player,
                    item_name(item.item, item.player), player_name(item.player), item.flags)

    def for_row(self, row):
        key = row.mod_id if row.node_type == 3 else row.weapon_id
        return self.rewards.get(self.locations.get((row.node_type, key)))
