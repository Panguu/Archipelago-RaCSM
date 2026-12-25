import struct
from bisect import bisect_right

from worlds.sac.constants import EE_END, EE_START, GameState, ResidentLoader, SACOperatives, Save
from worlds.sac.iso_patcher.layouts import NativeLayout
from worlds.sac.iso_patcher.patches.native_layouts import NANOTECH_ROWS

_SAVE_XP = {SACOperatives.RATCHET: Save.RATCHET_XP, SACOperatives.CLANK: Save.CLANK_XP}


def read_nanotech(pine, native: NativeLayout, save_pointer: int, operative):
    """The operative's nanotech progress. The ISO build checked the tables are the retail ones."""
    offset = _SAVE_XP[operative]
    addresses = (GameState.CURRENT_MODULE, GameState.REQUESTED_MODULE, GameState.STATE, ResidentLoader.STATE)
    before = pine.batch_read_int32(addresses)
    if before[1:] != [GameState.NO_PENDING_LOAD, GameState.GAMEPLAY, 5]:
        raise ValueError("Wait until the level has finished loading")
    save = pine.read_int32(save_pointer)
    if save % 4 or not EE_START <= save <= EE_END - offset - 4:
        raise ValueError(f"{operative} save pointer is not initialized")
    # Each operative's two row counts are indexed by min(challenge mode, 1).
    counts = struct.unpack("<2I", pine.read_bytes(native.nanotech_caps[operative], 8))
    rows = list(struct.iter_unpack("<3I", pine.read_bytes(native.nanotech_tables[operative], NANOTECH_ROWS * 12)))
    xp, ng = pine.batch_read_int32([save + offset, save + Save.CHALLENGE_LEVEL])
    if xp > 0x7FFFFFFF or ng > 2:
        raise ValueError("Invalid saved XP or challenge mode")
    count = counts[min(ng, 1)]
    index = min(bisect_right([row[1] for row in rows], xp) - 1, count - 1)
    hud = struct.unpack("<f", pine.read_bytes(native.max_health, 4))[0]
    if pine.batch_read_int32(addresses) != before or pine.read_int32(save_pointer) != save:
        raise ValueError("Level changed during read; try again after loading")
    return {"module": before[0], "saved_xp": xp, "xp_address": save + offset,
            "level_xp": rows[index][1], "challenge_mode": ng, "xp_nanotech": rows[index][2],
            "ng_cap": rows[counts[0] - 1][2], "ng_plus_cap": rows[counts[1] - 1][2],
            "next_xp": rows[index + 1][1] if index + 1 < count else None,
            "hud_max": hud}
