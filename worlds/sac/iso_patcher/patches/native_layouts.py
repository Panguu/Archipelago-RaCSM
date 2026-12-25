"""Retail routines several patches read addresses from, or reuse as free space."""
import itertools
import struct
from collections import Counter

from worlds.sac.constants import (
    ARENA_FLAG_BASES,
    CASE_LABELS,
    CLANK_START_NANOTECH,
    RATCHET_START_NANOTECH,
    Cheats,
    NativeFunctions,
    NativeGlobals,
    Player,
    SACOperatives,
    ee_pointer,
)
from worlds.sac.constants.deathlink import CLANK_DEATHS
from worlds.sac.iso_patcher.layouts import DeathStatesLayout, HudLayout, NativeLayout
from worlds.sac.iso_patcher.toolchain import mips as m
from worlds.sac.iso_patcher.toolchain.image import ModuleImage
from worlds.sac.iso_patcher.toolchain.symbols import require
from worlds.sac.locations import ALIEN_CODE_FLAGS, TITANIUM_BOLT_FLAGS

from .patch_helpers import masked_digest

TRIANGLE = "DEBUGDRAW_DrawTriangle__FPC4VEC3N20UiPC7MATRIX4"
TRIANGLE_SIZE = 352
TRIANGLE_DIGEST = "572b00ad8dd163d5fb2c33d751223e56928bf4186bf2960640ae82a88e1bc37f"


def one_liner(image: ModuleImage, symbols) -> HudLayout:
    show, render = require(symbols, "HUD_ShowOneLiner__FPCcbi", "HUD_RenderOneLiner__Fv")
    pause, palette = require(symbols, NativeGlobals.PAUSE_MODE_DATA, "HUD_gFontColorEntry")
    first, _ = struct.unpack("<2I", image.read(render, 8))
    if image.word(show) != 0x27BDFFE0 or first != 0x27BDFFE0:
        raise RuntimeError("HUD one-liner layout changed")

    def address(base, high, low, high_opcode, low_opcode):
        hi, lo = image.word(base + high), image.word(base + low)
        if hi & 0xFFFF0000 != high_opcode or lo & 0xFFFF0000 != low_opcode:
            raise RuntimeError("Unrecognized native one-liner layout")
        result = m.signed_address(hi, lo)
        if not 0x100000 <= result < 0x2000000 - 256:
            raise RuntimeError("Invalid HUD address")
        return result

    buffer = address(show, 0x30, 0x38, 0x3C040000, 0x24840000)
    timer = address(show, 0x44, 0x4C, 0x3C030000, 0xAC710000)
    cooldown = address(show, 0x1C, 0x20, 0x3C020000, 0x8C430000)
    blink = address(show, 0x2C, 0x34, 0x3C020000, 0xA0450000)
    window = address(render, 0x28, 0x4C, 0x3C040000, 0x24840000)
    left = address(render, 0x68, 0x84, 0x3C030000, 0x8C640000)
    right = address(render, 0xAC, 0xC4, 0x3C030000, 0x8C640000)
    call = image.word(render + 0x98)
    if call >> 26 != 3 or image.word(render + 0xD8) != call:
        raise RuntimeError("HUD one-liner draw call changed")
    draw = (call & 0x03FFFFFF) << 2
    words = struct.unpack("<3I", image.read(draw + 0x6C, 12))
    if words[:2] != (0x3C02FFFF, 0x3442FFFF) or words[2] & 0xFFFF0000 != 0x10A20000 or window - buffer != 256:
        raise RuntimeError("HUD one-liner draw layout changed")
    return HudLayout(buffer=buffer, timer=timer, cooldown=cooldown, blink=blink, window=window,
                     left=left, right=right, screen=pause + 12, palette=palette)


def global_flags_pointer(image: ModuleImage, symbols) -> int:
    """The address of the save pointer GLOBAL_GetFlag reads flags through."""
    address = require(symbols, NativeFunctions.GLOBAL_GET_FLAG)
    w = struct.unpack("<7I", image.read(address, 28))
    if (w[0] & 0xFFFF0000 != 0x3C020000 or w[1] != 0x30A500FF
            or w[2] & 0xFFFF0000 != 0x8C430000
            or w[3:] != (0x00641821, 0x906204E0, 0x03E00008, 0x00451024)):
        raise RuntimeError("Global flag getter layout changed")
    return m.signed_address(w[0], w[2])


def triangle_storage(image: ModuleImage, symbols) -> tuple[int, bytes]:
    """The debug triangle routine only builds vertices on its own stack and never draws them, so its body is free.

    Hash the whole body before using it.
    """
    storage = require(symbols, TRIANGLE)
    original = image.read(storage, TRIANGLE_SIZE)
    words = struct.unpack("<88I", original)
    if masked_digest(original) != TRIANGLE_DIGEST:
        raise RuntimeError("Vendor debug storage layout changed")
    if not (words[14] == words[18] == words[22] and words[49] == words[78]):
        raise RuntimeError("Vendor debug storage calls changed")
    return storage, original


def _address(hi: int, lo: int, size: int = 4, *, aligned=True) -> int:
    result = m.signed_address(hi, lo)
    if not ee_pointer(result - result % 4 if not aligned else result, size):
        raise RuntimeError(f"Invalid native address {result:#x}")
    return result


def _words(image: ModuleImage, address: int, count: int) -> tuple[int, ...]:
    return struct.unpack(f"<{count}I", image.read(address, count * 4))


def _jal(target: int) -> int:
    return 0x0C000000 | (target >> 2)


def case_menu_headers(image: ModuleImage, symbols) -> tuple[int, int]:
    """(child, parent) menu headers: the two arguments SCRNGALACTICMAP_Update passes PAUSEMENU_GetCurrentItemNode."""
    update, render, getter = require(
        symbols, NativeFunctions.SCRNGALACTICMAP_UPDATE, NativeFunctions.SCRNGALACTICMAP_RENDER,
        NativeFunctions.PAUSEMENU_GET_CURRENT_ITEM_NODE)
    if not 0 < render - update <= 0x1000:
        raise RuntimeError("Case menu update routine changed")
    words = _words(image, update, (render - update) // 4)
    targets = []
    for i in range(1, len(words) - 1):
        if words[i] != _jal(getter) or words[i + 1] & 0xFFFF0000 != 0x24840000:
            continue
        high = next((words[j] for j in range(i - 1, max(-1, i - 3), -1)
                     if words[j] & 0xFFFF0000 == 0x3C040000), None)
        if high is not None and (address := _address(high, words[i + 1], 12)) not in targets:
            targets.append(address)
    if len(targets) != 2:
        raise RuntimeError("Case menu headers not found")
    return targets[0], targets[1]


def vendor_header(image: ModuleImage, symbols) -> int:
    """The open vendor's row list header (pointer, count, columns, selected) SCRNVENDOR_ProcessPurchase reads."""
    words = _words(image, require(symbols, NativeFunctions.SCRNVENDOR_PROCESS_PURCHASE), 7)
    if words[2] & 0xFFFF0000 != 0x3C100000 or words[6] & 0xFFFF0000 != 0x26100000:
        raise RuntimeError("Vendor purchase routine changed")
    return _address(words[2], words[6], 16)


def check_current_weapon(image: ModuleImage, symbols) -> None:
    """WEAPON_GetCurrWeap(player) must be GADGET_GetData(player->PLAYER_WEAPON), which the client reads directly."""
    getter, get_data = require(symbols, NativeFunctions.WEAPON_GET_CURRENT_WEAPON, NativeFunctions.GADGET_GET_DATA)
    if _words(image, getter, 4) != (0x27BDFFF0, 0xFFBF0000, _jal(get_data), 0x8C840000 | Player.WEAPON):
        raise RuntimeError("Native current-weapon getter changed")


def player_pointer(image: ModuleImage, symbols) -> int:
    """The global PLAYER_GetHitPoints reads the active operative through."""
    getter, setter = require(symbols, NativeFunctions.PLAYER_GET_HIT_POINTS, NativeFunctions.PLAYER_SET_HIT_POINTS)
    hi, stack, low = _words(image, getter, 3)
    if (hi & 0xFFFF0000 != 0x3C020000 or stack != 0x27BDFFE0 or low & 0xFFFF0000 != 0x8C440000
            or _words(image, setter, 2) != (0x03E00008, 0xE48C0000 | Player.HEALTH)):
        raise RuntimeError("Native player health accessor changed")
    return _address(hi, low)


def death_states(image: ModuleImage, symbols) -> DeathStatesLayout | None:
    """How the module's operative tells it is dying, or None when neither retail predicate is real here."""
    ratchet = require(symbols, NativeFunctions.RATCHET_IS_DYING)
    if _words(image, ratchet, 4) == (0x94820000 | Player.RATCHET_STATE, 0x2442FFDE, 0x03E00008, 0x2C42000B):
        # The retail predicate reads a halfword and accepts 0x22..0x2C.
        return DeathStatesLayout(kind="Ratchet", offset=Player.RATCHET_STATE, deaths={}, states=frozenset())
    clank = symbols.get(NativeFunctions.CLANK_IS_DYING)
    if clank is None:
        return None
    # Clank compares the active State pointer with five embedded states.
    words = _words(image, clank, 16)
    if words[0] == 0x03E00008:  # Unused-operative stub.
        return None
    if (words[0] != 0x8C830000 | Player.CLANK_STATE or [words[i] for i in (1, 4, 6, 8, 10)]
            != [0x24820C3C, 0x24820BA8, 0x24820C48, 0x24820C54, 0x24820D00]):
        raise RuntimeError("Native Clank death-state predicate changed")
    deaths = dict(zip(CLANK_DEATHS, require(symbols, *CLANK_DEATHS), strict=True))
    states = frozenset(address for name, address in symbols.items() if name.startswith("_vt$"))
    return DeathStatesLayout(kind="Clank", offset=Player.CLANK_STATE, deaths=deaths, states=states)


def cheat_root_pointer(image: ModuleImage, symbols) -> int:
    """The global CHEAT_IsActive reads the cheat root through; the cheat bits are at root + 0x8E0."""
    w = _words(image, require(symbols, NativeFunctions.CHEAT_IS_ACTIVE), 8)
    if (w[0] & 0xFFFF0000 != 0x3C020000 or w[1] != 0x24030001 or w[2] & 0xFFFF0000 != 0x8C450000
            or w[3:] != (0x00831804, 0x8CA20000 | Cheats.BITS, 0x00431024, 0x03E00008, 0x0002102B)):
        raise RuntimeError("Native cheat reader layout changed")
    return _address(w[0], w[2])


def switching_timer(image: ModuleImage, symbols) -> int:
    """The timer the weapon-switching cheat's callback arms, found through CHEAT_Activate's table."""
    w = _words(image, require(symbols, NativeFunctions.CHEAT_ACTIVATE), 7)
    if (w[:3] != (0x27BDFFF0, 0x24030014, 0xFFB00000) or w[3] & 0xFFFF0000 != 0x3C020000
            or w[4] != 0x0080802D or w[5] & 0xFFFF0000 != 0x24420000):
        raise RuntimeError("Native cheat activation layout changed")
    table = _address(w[3], w[5], 7 * 20)
    callback = image.word(table + 6 * 20 + 16)
    if not ee_pointer(callback, 24):
        raise RuntimeError("Invalid weapon switching callback")
    w = _words(image, callback, 6)
    if (w[0] != 0x10800003 or w[1] & 0xFFFF0000 != 0x3C030000 or w[2] != 0x24020168
            or w[3] & 0xFFFF0000 != 0xAC620000 or w[4:] != (0x03E00008, 0)):
        raise RuntimeError("Weapon switching callback changed")
    return _address(w[1], w[3])


NANOTECH = {
    SACOperatives.RATCHET: (NativeGlobals.RATCHET_PROGRESSION, RATCHET_START_NANOTECH,
                            (0x44, 0x3C040000), (0x48, 0x24840000), 0x58),
    SACOperatives.CLANK: (NativeGlobals.CLANK_PROGRESSION, CLANK_START_NANOTECH,
                          (0x5C, 0x3C020000), (0x64, 0x24420000), 0x70),
}
NANOTECH_ROWS = 71


def nanotech(image: ModuleImage, symbols) -> tuple[dict[str, int], dict[str, int]]:
    """Each operative's XP-to-nanotech table, checked row by row, and the cap table GetPlayerMaxLevel indexes."""
    getter = require(symbols, NativeFunctions.GLOBALVARS_GET_PLAYER_MAX_LEVEL)
    tables, caps = {}, {}
    for operative, (name, start, upper, lower, load) in NANOTECH.items():
        high, low = image.word(getter + upper[0]), image.word(getter + lower[0])
        if high & 0xFFFF0000 != upper[1] or low & 0xFFFF0000 != lower[1] or image.word(getter + load) != 0x8C620000:
            raise RuntimeError(f"{operative} cap getter layout changed")
        cap = _address(high, low, 8)
        if not all(1 <= count <= NANOTECH_ROWS for count in _words(image, cap, 2)):
            raise RuntimeError(f"{operative} cap counts are outside the verified table")
        table = require(symbols, name)
        rows = list(struct.iter_unpack("<3I", image.read(table, NANOTECH_ROWS * 12)))
        if (any(index != i or hp != start + i for i, (index, _xp, hp) in enumerate(rows))
                or rows[0][1] != 0 or any(a[1] >= b[1] for a, b in itertools.pairwise(rows))):
            raise RuntimeError(f"{operative} progression table changed")
        tables[operative], caps[operative] = table, cap
    return tables, caps


def module_counts(image: ModuleImage, function: int) -> dict[int, int]:
    """{module: count} from a GLOBALVARS_GetTotal*Count routine's per-module table."""
    w = _words(image, function, 7)
    if (w[0] != 0x2484FFFF or w[1] & 0xFFFF0000 != 0x3C020000 or w[2] & 0xFFFF0000 != 0x24420000
            or w[3:] != (0x00042080, 0x00822021, 0x03E00008, 0x8C820000)):
        raise RuntimeError("Native per-module count routine changed")
    counts = _words(image, _address(w[1], w[2], 120), 30)
    return {i + 1: n for i, n in enumerate(counts) if n}


def check_flag_tables(image: ModuleImage, symbols) -> None:
    """The alien code and titanium bolt flags the client reads must match the module's own per-module counts."""
    alien, titanium, found = require(symbols, NativeFunctions.GLOBALVARS_GET_TOTAL_ALIEN_CODE_COUNT,
                                     NativeFunctions.GLOBALVARS_GET_TOTAL_TITANIUM_BOLT_COUNT,
                                     NativeFunctions.GLOBALVARS_HAS_TITANIUM_BOLT_BEEN_FOUND)
    for function, flags in ((alien, ALIEN_CODE_FLAGS), (titanium, TITANIUM_BOLT_FLAGS)):
        if module_counts(image, function) != dict(Counter(module for module, _ in flags.values())):
            raise RuntimeError("Native flag counts differ from the location tables")
    # The nibble/one-based ID calculation; the JAL's target varies between modules.
    expected = (0x2484FFFF, 0x27BDFFF0, 0x30820001, 0xFFB00000, 0x00021080, 0x00042042, 0x00A28021, 0xFFBF0008,
                0x2610FFFF, 0x24840028, None, 0x320500FF, 0x02021006, 0xDFBF0008, 0xDFB00000, 0x30420001,
                0x03E00008, 0x27BD0010)
    code = _words(image, found, 18)
    if code[10] >> 26 != 3 or any(e is not None and a != e for a, e in zip(code, expected, strict=True)):
        raise RuntimeError("Native titanium bolt flag routine changed")


def check_arena_flags(image: ModuleImage, symbols) -> None:
    """The arena table Arena_GetWinCount reads must start each case's challenge flags where ARENA_FLAG_BASES says."""
    wins, getter = require(symbols, NativeFunctions.ARENA_GET_WIN_COUNT, NativeFunctions.GLOBAL_GET_FLAG)
    w = _words(image, wins, 10)
    if (w[:2] != (0x27BDFFF0, 0xFFBF0000) or w[2] >> 26 != 3 or w[3:5] != (0, 0x0040202D)
            or w[5:] != (_jal(getter), 0x240500FF, 0xDFBF0000, 0x03E00008, 0x27BD0010)):
        raise RuntimeError("Arena win count routine changed")
    w = _words(image, (w[2] & 0x03FFFFFF) << 2, 15)
    if (w[:3] != (0x27BDFFF0, 0xFFB00000, 0xFFBF0008) or w[3] >> 26 != 3 or w[4] != 0x00A0802D
            or w[5] & 0xFFFF0000 != 0x3C030000 or w[6] != 0x00021140 or w[7] & 0xFFFF0000 != 0x24630000
            or w[8:] != (0xDFBF0008, 0x00431021, 0x8C420010, 0x00501021, 0xDFB00000, 0x03E00008, 0x27BD0010)):
        raise RuntimeError("Arena flag index routine changed")
    table = _address(w[5], w[7], 160)
    bases = {CASE_LABELS.get(record[0]): record[4]
             for record in (_words(image, table + row * 32, 8) for row in range(len(ARENA_FLAG_BASES)))}
    if bases != ARENA_FLAG_BASES:
        raise RuntimeError("Arena challenge table changed")


def native(image: ModuleImage, symbols) -> NativeLayout:
    child, parent = case_menu_headers(image, symbols)
    tables, caps = nanotech(image, symbols)
    check_flag_tables(image, symbols)
    check_arena_flags(image, symbols)
    check_current_weapon(image, symbols)
    mission_list, pause, max_health = require(
        symbols, NativeGlobals.MISSION_LEVEL_LIST, NativeGlobals.PAUSE_MODE_DATA, NativeGlobals.MAX_HEALTH)
    return NativeLayout(
        global_flags_pointer=global_flags_pointer(image, symbols), mission_list=mission_list,
        pause_screen=pause + 12, case_menu_child=child, case_menu_parent=parent,
        vendor_header=vendor_header(image, symbols),
        player_pointer=player_pointer(image, symbols), death_states=death_states(image, symbols),
        cheat_root_pointer=cheat_root_pointer(image, symbols), switching_timer=switching_timer(image, symbols),
        nanotech_tables=tables, nanotech_caps=caps, max_health=max_health)
