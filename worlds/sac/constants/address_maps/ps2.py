"""Fixed EE addresses and native struct layouts of the PS2 release. Anything that moves with a level comes from
the ISO build's runtime layout instead."""
from worlds.sac.constants.types import EventFlag

# Where module and save data can live; used to check native pointers before following them.
EE_START = 0x100000
EE_END = 0x2000000

BOLTS = 0x2075C8


class GameState:
    REQUESTED_MODULE = 0x206324
    CURRENT_MODULE = 0x206328
    STATE = 0x206338
    # REQUESTED_MODULE holds this while no level load is pending.
    NO_PENDING_LOAD = 0xFFFFFFFF
    # STATE during gameplay, the only time RAM syncs write to a level.
    GAMEPLAY = 3
    # CURRENT_MODULE before any level has loaded; it stays stale on the title screen.
    NO_MODULE = 0


class ResidentLoader:
    """The resident ELF's level loader, which the ISO's startup barrier hooks."""
    STATE = 0x1AAE3C
    STATUS = 0x19EF04
    TARGET = 0x1AAE78
    HANDLE = 0x1AAE5C
    # Loader checks the client arms per poll, about once a frame: roughly 10 seconds.
    LEASE = 600
    SIGNATURE_START = 0x103BB8
    SIGNATURE = (0x0C0400A6, 0, 0x2404FFFF, 0x1044006B, 0x3C020020,
                 0x24030005, 0x24426320, 0xAE43AE3C, 0xAC510018,
                 0x0C04107A, 0xAC440004)


# Modules 4 and 11 each host two cases; these story flags say which one is loaded, and so whether it has a vendor.
SHARED_MODULE_VENDORS = {
    4: (EventFlag(0x206C89, 0b1), True),
    11: (EventFlag(0x206CA8, 0b1), False),
}


class Gadget:
    """One entry of the level's gadget list, indexed by WeaponSlot."""
    STRIDE = 0x74
    COUNT = 40
    NAME = 0x00
    LEVEL_DEFINITIONS = 0x10
    MOD_DEFINITIONS = 0x30
    LEVEL = 0x5C
    XP = 0x64
    MOD_OWNED = 0x68
    OWNED = 0x70
    LEVELS = 8
    # Into the GadgetDef a LEVEL_DEFINITIONS entry points at.
    DEFINITION_XP_TO_LEVEL = 0x34


class Player:
    """The active operative the native player pointer points at."""
    HEALTH = 0x274
    MAX_HEALTH = 0x278
    WEAPON = 0x344
    RATCHET_STATE = 0xAB4
    CLANK_STATE = 0xAB8


class PauseScreen:
    """Values of the pause screen word, g_PauseModeData + 12; GAMEPLAY means no menu is open."""
    GAMEPLAY = 0
    VENDORS = (8, 16)
    CASE_FILES = 14


class Cheats:
    """The cheat bits live this far into the root the native cheat pointer points at."""
    BITS = 0x8E0
    MIRRORED_LEVELS = 1 << 3
    OLD_TIMEY = 1 << 4
    KAPOW = 1 << 11


class Save:
    """Offsets into the save data the global save pointer points at."""
    GLOBAL_FLAGS = 0x4E0
    CHALLENGE_LEVEL = 0xED4
    RATCHET_XP = 0x198FC
    CLANK_XP = 0x19930


class MissionList:
    """g_MISSION_LEVEL_LIST: one (task pointer, count) slot per module."""
    SLOTS = 33
    SLOT_SIZE = 8


class MissionTask:
    STRIDE = 0x60
    KIND = 0x00
    STATE = 0x0C
    MODULE = 0x30
    LABEL = 0x3C


class CaseMenuNode:
    """A case menu entry, from the child menu's node list."""
    SELECTABLE = 0xCC
    VISIBLE = 0xCD
    MISSION = 0xD0


class VendorRow:
    STRIDE = 0x1C
    MAX_COUNT = 64
    ACTIVE = 0x00
    ICON = 0x04
    NODE_TYPE = 0x0C
    WEAPON_ID = 0x10
    MOD_ID = 0x14


def ee_pointer(address: int, size: int = 4) -> bool:
    """Whether a word-aligned pointer and the `size` bytes after it are inside EE RAM."""
    return address % 4 == 0 and EE_START <= address <= EE_END - size
