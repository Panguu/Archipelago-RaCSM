"""AP text for the selected Case File or challenge, shared by every level."""
from worlds.sac.constants import (
    CASE_LABELS,
    CHALLENGE_BONUS_LOCATIONS,
    EE_END,
    EE_START,
    RATCHET_CHALLENGES_BY_CASE,
    STEALTH_CASES,
    STEALTH_MAX_PER_CASE,
    PauseScreen,
    SACCases,
    SacColours,
    item_colour,
    stealth_location_name,
)
from worlds.sac.iso_patcher.layouts import MenusLayout
from worlds.sac.iso_patcher.patches.menu_presentation import CAPACITY
from worlds.sac.locations import CASE_REGIONS, LOCATION_NAME_TO_ID, TREEHOUSE_LOCATIONS, SACLocationType

from .mailbox import publish, unpublish

# The renderers request consecutive description IDs for each arena's rows.
_DESCRIPTION_BASES = {
    SACCases.MAX_SECURITY_CELLS: 0x3FD,
    SACCases.THE_MESS_HALL: 0x407,
    SACCases.THE_EXERCISE_YARD: 0x411,
    SACCases.THE_SHOWERS: 0x41B,
    SACCases.PRISON_BREAKOUT: 0x425,
    SACCases.ROOFTOP_DEATHTRAP: 0x11FF,
    SACCases.INSIDE_THE_A_EYE: 0x1205,
    SACCases.BULKHEAD_LOCK: 0x120A,
    SACCases.GLACIARA_SKI_SLOPES: 0x120F,
    SACCases.VENANTONIO_CANALS: 0x1215,
    SACCases.DAMS_EDGE_HYDRANO: 0x121B,
}


def case_challenges(case):
    if case in RATCHET_CHALLENGES_BY_CASE:
        return RATCHET_CHALLENGES_BY_CASE[case]
    return tuple(loc.name for loc in CASE_REGIONS[case].locations
                 if loc.type in (SACLocationType.GADGETBOT_CHALLENGE, SACLocationType.SPECIAL_CHALLENGE))


CHALLENGE_CASES = tuple(_DESCRIPTION_BASES)
CHALLENGES = {base + index: name for case, base in _DESCRIPTION_BASES.items()
              for index, name in enumerate(case_challenges(case))}


T = SACLocationType
_GROUPS = (
    ("Missions", (T.MISSION, T.CASE_COMPLETE)),
    ("Pickups", (T.RATCHET_WEAPON, T.CLANK_WEAPON, T.CLANK_GADGET, T.GADGET_PICKUP)),
    ("Vendors", (T.VENDOR, T.MOD_VENDOR, T.TITAN_VENDOR)),
    ("Titanium Bolts", (T.TITANIUM_BOLT,)),
    ("Skill Points", (T.SKILL_POINT,)),
    ("Alien Codes", (T.ALIEN_CODE,)),
    ("Keycards", (T.KEYCARD,)),
    ("Challenges", (T.GADGETBOT_CHALLENGE, T.SPECIAL_CHALLENGE, T.RATCHET_CHALLENGE, T.TREEHOUSE_CHALLENGE)),
    ("Omni-Key Puzzles", (T.OMNI_KEY,)),
    ("Stealth Takedowns", (T.STEALTH_TAKEDOWN,)),
    ("Cutscenes", (T.CUTSCENE,)),
)
_GROUP_BY_TYPE = {kind: label for label, kinds in _GROUPS for kind in kinds}
_LINE_WIDTH = 68


def _ascii(text):
    return bytes(ord(c) if 32 <= ord(c) < 127 else 63 for c in text)


def _group_colour(group, reachable):
    if group["done"] == group["total"]:
        return SacColours.GREEN
    if reachable is not None and not group["reachable"]:
        return SacColours.RED
    if group["hinted"]:
        return SacColours.BLUE
    return None


def case_summary(case, allowed, checked, hinted=frozenset(), reachable=None):
    """Done/total per location group for the Case File detail window, or b"" if the case has no checks.

    `reachable` is None when logic isn't known, which leaves every unfinished group white or blue.
    """
    definitions = TREEHOUSE_LOCATIONS if case == SACCases.HIGH_TREEHOUSE else CASE_REGIONS[case].locations
    locations = [(loc.name, loc.type) for loc in definitions]
    if case in STEALTH_CASES:
        locations.extend((stealth_location_name(case, n), T.STEALTH_TAKEDOWN)
                         for n in range(1, STEALTH_MAX_PER_CASE + 1))
    groups = {}
    for name, kind in locations:
        if name not in allowed:
            continue
        group = groups.setdefault(_GROUP_BY_TYPE.get(kind, "Other"),
                                  {"done": 0, "total": 0, "hinted": False, "reachable": False})
        group["total"] += 1
        if name in checked:
            group["done"] += 1
        else:
            group["hinted"] |= name in hinted
            group["reachable"] |= reachable is not None and name in reachable
    if not groups:
        return b""
    done = sum(group["done"] for group in groups.values())
    total = sum(group["total"] for group in groups.values())
    lines = [b"All checks complete!" if done == total else f"{done}/{total} checks".encode()]
    row, width = b"", 0
    for label in (*(label for label, _ in _GROUPS), "Other"):
        if label not in groups:
            continue
        group = groups[label]
        count = f"{group['done']}/{group['total']}".encode()
        visible = len(label) + 1 + len(count)
        colour = _group_colour(group, reachable)
        if colour is not None:
            count = colour.wrap(count)
        entry = label.encode() + b" " + count
        if row and width + 2 + visible > _LINE_WIDTH:
            lines.append(row)
            row, width = entry, visible
        elif row:
            row, width = row + b", " + entry, width + 2 + visible
        else:
            row, width = entry, visible
    lines.append(row)
    return b"\n".join(lines)


# Mailbox: selected text ID, original text pointer, published ID, then the text.
_POINTER = 4
_PUBLISHED = 8
_TEXT = 12


def _reward_text(label, reward):
    return (label + item_colour(reward.flags).wrap(_ascii(reward.item_name)) + b"\n"
            + SacColours.WHITE.code + b"For " + SacColours.ORANGE.code + _ascii(reward.recipient_name)
            + SacColours.WHITE.code)


def challenge_text(name, reward, checked, bonus=None, bonus_reward=None) -> bytes:
    lines = []
    if reward is not None:
        lines.append(SacColours.GREEN.wrap(b"All Rewards Collected!") if name in checked
                     else _reward_text(b"Reward: ", reward))
    if bonus_reward is not None:
        lines.append(SacColours.GREEN.wrap(b"T-Bolt Collected!") if bonus in checked
                     else _reward_text(b"T-Bolt: ", bonus_reward))
    return b"\n".join(lines)


class MenuRewards:
    """AP text for the Case File or challenge the menu has selected, through the ISO's menu mailbox."""

    def __init__(self, pine):
        self.pine = pine
        self.mailbox: int | None = None
        self.selection = self.last = None
        self.hinted = frozenset()
        self.reachable = None

    def bind(self, layout: MenusLayout | None) -> None:
        self.mailbox = None if layout is None else layout.mailbox
        self.selection = self.last = None

    def _text(self, screen, selected, allowed, checked, scouts) -> tuple[bytes, bool]:
        """The text for `selected`, and whether it goes above the native description."""
        if screen == PauseScreen.CASE_FILES:
            if selected in CASE_LABELS:
                return case_summary(CASE_LABELS[selected], allowed, checked, self.hinted, self.reachable), False
            return b"", False
        if selected not in CHALLENGES or scouts is None:
            return b"", False
        name = CHALLENGES[selected]
        reward = scouts.rewards.get(LOCATION_NAME_TO_ID[name]) if name in allowed else None
        bonus = CHALLENGE_BONUS_LOCATIONS.get(name)
        bonus_reward = scouts.rewards.get(LOCATION_NAME_TO_ID[bonus]) if bonus in allowed else None
        if reward is None and bonus_reward is None:
            return b"", False
        return challenge_text(name, reward, checked, bonus, bonus_reward), True

    def tick(self, screen, allowed, checked, scouts):
        mailbox = self.mailbox
        if mailbox is None or not screen or allowed is None:
            self.selection = self.last = None
            return
        selected, pointer, published = self.pine.batch_read_int32([mailbox, mailbox + _POINTER, mailbox + _PUBLISHED])
        selection = (screen, selected)
        if selection != self.selection:
            self.selection, self.last = selection, None
        data, description = self._text(screen, selected, allowed, checked, scouts)
        if not data:
            if published:
                unpublish(self.pine, mailbox + _PUBLISHED)
            return
        key = (data, pointer)
        if published == selected and key == self.last:
            return
        if description and EE_START <= pointer <= EE_END - CAPACITY:
            original, end, _ = self.pine.read_bytes(pointer, CAPACITY).partition(b"\0")
            if end and len(data) + len(original) + 2 < CAPACITY:
                data += b"\n\n" + original
        if self.pine.read_int32(mailbox) != selected:
            return
        publish(self.pine, mailbox + _PUBLISHED, selected, [(mailbox + _TEXT, data[:CAPACITY - 1] + b"\0")])
        self.last = key
