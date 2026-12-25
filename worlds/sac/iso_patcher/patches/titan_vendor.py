"""Titan upgrade purchases record a check in a flag table instead of raising the weapon's level."""
from worlds.sac.constants import WEAPONS, NativeFunctions
from worlds.sac.iso_patcher.toolchain import mips as m
from worlds.sac.iso_patcher.toolchain.asm import Patch, check, jump, packed, words
from worlds.sac.iso_patcher.toolchain.symbols import require

from .level_plan import LevelPlan

TITAN_LOCATIONS = {weapon.slot: weapon.titan_location for weapon in WEAPONS if weapon.titan_location}
# Flag table values: 3 unchecked, 2 checked.
UNCHECKED = 3
TABLE_SIZE = 20


def build_titan_vendor(plan: LevelPlan) -> None:
    image = plan.image
    buy, set_power, get_def = require(plan.symbols, NativeFunctions.SCRNVENDOR_PROCESS_PURCHASE,
                                      NativeFunctions.GADGET_SET_POWER_LEVEL, NativeFunctions.GADGET_GET_DEF_AT_LEVEL)
    original = image.read(buy + 0x164, 0x70)
    code = words(original)
    check((code[1], code[5], code[8], code[9]) == (0x8E440010, 0x8E05005C, jump(set_power, True), 0x24A50001),
          "Titan purchase layout changed")
    check(image.word(buy + 0x160) == 0, "Titan purchase guard changed")
    builder_call = image.word(buy + 0x338)
    check(builder_call >> 26 == 3, "Vendor builder call changed")
    builder = (builder_call & 0x3FFFFFF) << 2
    arena = buy + 0x164
    table, reader, recorder = arena + 8, arena + 28, arena + 80
    flags = bytearray(TABLE_SIZE)
    for slot in TITAN_LOCATIONS:
        flags[slot] = UNCHECKED
    # s2=weapon, s4=3. Return past the caller's original branch and icon
    # load when unchecked; otherwise jump to its loop increment (+0x50).
    read = packed([*m.li32(m.V1, table), 0x00721821, 0x90620000,
                   0x10540004, 0, 0x27FF0048, 0x03E00008, 0, 0x8E25002C, 0x27FF0008, 0x03E00008, 0])
    record = packed([*m.li32(m.V1, table), 0x00641821, 0x24020002,
                     0xA0620000, jump(buy + 0x338), 0, 0])
    payload = packed([jump(recorder), 0]) + bytes(flags) + read + record
    edits = [Patch(arena, original, payload), Patch(buy + 0x160, packed([0]), packed([0x8E440010]))]
    for site in (builder + 0x63C, builder + 0x6D8):
        block = image.read(site - 16, 28)
        gate = words(block)
        check(gate[4:] == [0x8E02005C, 0x54540013, 0x26520001]
              and gate[0] == 0x0040802D  # move s0, v0
              and gate[2] == 0x0240202D  # move a0, s2
              and gate[3] == 0x0040882D,  # move s1, v0
              "Native Titan offer gate changed")
        edits += [Patch(site, block[16:24], packed([jump(reader, True), 0])),
                  Patch(site - 16, block[:8], packed([0x24050003, jump(get_def, True)]))]
    plan.tables["titan"] = table
    plan.locations["titan"] = dict(TITAN_LOCATIONS)
    # Only the offer builder calls this reader, and the AP catalog replaces
    # those calls, so the catalog can reuse its space.
    plan.catalog_only_ranges.append((reader, recorder))
    plan.patches.extend(edits)


def build_titan_price(plan: LevelPlan) -> None:
    """Price Titan rows by the check's tier, not the weapon level AP has given."""
    browse, current, fixed = require(plan.symbols, NativeFunctions.SCRNVENDOR_UPDATE_BROWSE_STATE,
                                     NativeFunctions.GADGET_GET_DATA_DEF, NativeFunctions.GADGET_GET_DEF_AT_LEVEL)
    site = browse + 0x178
    block = plan.image.read(site, 12)
    call, load, read = words(block)
    check(call == jump(current, True) and load & 0xFFFF0000 == 0x3C100000 and read == 0x8C430030,
          "Vendor browse price lookup changed")
    # Only base (0) and Titan/Proto (4) rows reach this call. Base checks
    # are priced at V1 and upgrades at V4.
    address = plan.arena.allocate(packed([0x8E03000C, 0x24050000, 0x10600002, load, 0x24050003, jump(fixed), 0]))
    plan.patches.append(Patch(site, block[:8], packed([jump(address, True), 0])))
