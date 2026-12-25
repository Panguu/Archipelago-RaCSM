"""Location hooks: gadget pickups and vendor purchases record a check in a flag table instead of granting the
gadget, and an ownership table the client fills decides what Ratchet and Clank own when the level loads.
"""
from worlds.sac.constants import EQUIPMENT, VENDOR_ITEMS, Gadget, NativeFunctions, NativeGlobals, WeaponSlot
from worlds.sac.constants.equipment import Source
from worlds.sac.iso_patcher.toolchain import mips as m
from worlds.sac.iso_patcher.toolchain.asm import MARKER, Patch, branch, check, jump, packed, words
from worlds.sac.iso_patcher.toolchain.symbols import forbid, require

from .level_plan import LevelPlan, entitlement_routine, flag_routine
from .native_layouts import triangle_storage

PICKUP_LOCATIONS = {item.slot: item.location for item in EQUIPMENT if item.source == Source.PICKUP}
VENDOR_LOCATIONS = {item.slot: item.location for item in VENDOR_ITEMS}
# Flag table values: 1 unchecked, 2 checked, 4 hidden (a vendor weapon with no check).
UNCHECKED, HIDDEN = 1, 4
# 40 slots, the init routine's invocation byte, then alignment padding.
OWNERSHIP_SIZE = 44
# The connection warning uses the end of the debug triangle routine.
EQUIPMENT_ONLY_LIMIT = 152


def _flags(locations, default=0):
    flags = bytearray([default] * Gadget.COUNT)
    for slot in locations:
        if not 0 <= slot < Gadget.COUNT:
            raise ValueError("Gadget ids must be between 0 and 39")
        flags[slot] = UNCHECKED
    return flags


def _ownership(plan: LevelPlan, data: bytearray, start: int) -> list[tuple[int, bytes]]:
    """Append the ownership table and its init routine to `data` at `start`; return the init call edits."""
    base, init, load, restart = require(
        plan.symbols, NativeGlobals.GADGET_LIST, NativeFunctions.MOBY_INIT_MOBYS,
        NativeFunctions.LEVEL_LOAD_LEVEL, NativeFunctions.LEVEL_RESTART)
    sites = (load + 0x2F0, restart + 0x12C)
    if any(plan.image.read(site, 8) != packed([jump(init, True), 0]) for site in sites):
        raise RuntimeError("Object init call changed")
    plan.entitlement_table, plan.gadget_base = start + len(data), base
    data.extend(bytes(OWNERSHIP_SIZE))
    routine = start + len(data)
    data.extend(entitlement_routine(table=plan.entitlement_table, gadget_base=base, fallback=init))
    return [(site, packed([jump(routine, True)])) for site in sites]


def _offer_gates(plan: LevelPlan, getter: int, sellable: int, buy: int) -> list[int]:
    """The vendor builder's base-offer ownership calls: those right after IsSellable. Ammo and mod ownership
    calls keep their gameplay meaning."""
    call = plan.image.word(buy + 0x338)
    check(call >> 26 == 3, "Vendor rebuild call changed")
    builder = (call & 0x3FFFFFF) << 2
    body = words(plan.image.read(builder, 0x800))
    check(body[0] == 0x27BDFF70, "Vendor builder changed")
    sites = [builder + i * 4 for i, w in enumerate(body) if w == jump(getter, True)
             and next((body[j] for j in range(i - 1, max(-1, i - 7), -1) if body[j] >> 26 == 3), None)
             == jump(sellable, True)]
    check(len(sites) == 4, f"Unexpected base-offer gates: {len(sites)}")
    return sites


def _vendor_purchase(plan: LevelPlan, getter: int, setter: int) -> tuple[int, int]:
    sellable, buy = require(plan.symbols, NativeFunctions.GADGET_IS_SELLABLE,
                            NativeFunctions.SCRNVENDOR_PROCESS_PURCHASE)
    check(plan.image.word(sellable + 12) == jump(getter, True), "Sellable gate changed")
    check(plan.image.word(buy + 0x1EC) == jump(setter, True), "Purchase grant changed")
    check(words(plan.image.read(buy + 0x1F4, 8)) == [0x8E430010, 0x24020026], "Purchase tail changed")
    return sellable, buy


def _max_security_rewards(plan: LevelPlan, getter: int, recorder: int):
    # The intro arena re-offers each reward until Ratchet owns it. Call the
    # recorder instead: it returns 2, so the game takes the "already owned" path.
    controller = require(plan.symbols, "Arena1Controller_Update__FP4Mobyf")
    edits = []
    for offset, slot in ((0x4F0, WeaponSlot.SHARDGUN), (0x594, WeaponSlot.WALLOPER)):
        site = controller + offset
        check(plan.image.read(site, 12)
              == packed([jump(getter, True), m.addiu(m.A0, m.ZERO, slot), m.bne(m.V0, m.ZERO, 38)]),
              "Max-Security Cells reward gate changed")
        edits.append((site, packed([jump(recorder, True)])))
    return edits


def casino_delivery(wait, getter, flag, table):
    # If Clank already owns the Holo-Monocle, record the AP check and skip
    # the delivery the same way a collected pickup does. Otherwise run the
    # game's own flag query.
    slot = WeaponSlot.HOLOMONOCLE
    return packed([
        m.lw(m.T0, 0, m.S3), m.addiu(m.T1, m.ZERO, slot),
        m.bne(m.T0, m.T1, 10), 0,
        jump(getter, True), m.move(m.A0, m.T0),
        m.beq(m.V0, m.ZERO, 6), 0,
        *m.li32(m.T0, table + slot), m.addiu(m.T1, m.ZERO, 2),
        m.sb(m.T1, 0, m.T0), jump(wait + 0x60), m.move(m.A0, m.S2),
        m.addiu(m.A0, m.ZERO, 0xC6), m.move(m.A1, m.ZERO),
        jump(flag, True), 0, jump(wait + 0xD0), 0,
    ])


def _casino(plan: LevelPlan, wait, getter, table):
    flag = require(plan.symbols, "GLOBAL_GetFlagBit__FUiUc")
    check(plan.image.read(wait + 0xC4, 12) == packed([m.addiu(m.A0, m.ZERO, 0xC6), jump(flag, True), 0x0000282D]),
          "Casino delivery trigger changed")
    wrapper = plan.arena.allocate(casino_delivery(wait, getter, flag, table))
    return [(wait + 0xC8, packed([jump(wrapper, True)]))]


def _weapon_pickup(plan: LevelPlan, give: int) -> None:
    image, symbols = plan.image, plan.symbols
    wait, wait_pickup, getter, setter = require(
        symbols, NativeFunctions.WEAPON_PICKUP_UPDATE_WAIT, NativeFunctions.WEAPON_PICKUP_UPDATE_WAIT_FOR_PICKUP,
        NativeFunctions.GADGET_PLAYER_HAS_GADGET, NativeFunctions.GADGET_SET_GADGET_OWNERSHIP_STATUS)
    check(image.word(give) == 0x27BDFF90, "Pickup prologue changed")
    check(image.word(give + 0x50) == jump(setter, True), "Pickup grant call changed")
    check(image.word(give + 0x54) == 0x2CC60002, "Pickup grant arguments changed")
    check(image.word(give + 0x58) == 0x8E450000, "Pickup tail changed")
    check(words(image.read(give + 0x278, 0x1C)) == [0xDFB00040, 0xDFB10048, 0xDFB20050, 0xDFB30058,
                                                    0xDFBF0060, 0x03E00008, 0x27BD0070], "Pickup epilogue changed")
    check(image.word(wait + 0x50) == jump(getter, True), "Pickup ownership gate changed")
    check(image.word(wait + 0x54) == 0x8E640000, "Pickup gate arguments changed")
    check(image.word(wait_pickup + 0x48) == jump(getter, True), "Collection ownership gate changed")
    check(image.word(wait_pickup + 0x4C) == 0x8E040000, "Collection gate arguments changed")
    if plan.vendor:
        sellable, buy = _vendor_purchase(plan, getter, setter)
        sites = _offer_gates(plan, getter, sellable, buy)
    locations = {"pickup": dict(PICKUP_LOCATIONS)}
    if plan.vendor:
        locations["vendor"] = dict(VENDOR_LOCATIONS)
    arena = give + 0x60
    data = bytearray(MARKER)
    for kind, slots in locations.items():
        plan.tables[kind] = arena + len(data)
        # AP ownership can leave pickup-only weapons unowned. Do not let
        # those become native, zero-cost offers with no vendor check.
        data.extend(_flags(slots, HIDDEN if kind == "vendor" else 0))
    routines = {}
    for kind in locations:
        for record in (False, True):
            routines[kind, record] = arena + len(data)
            data.extend(flag_routine(table=plan.tables[kind], fallback=setter if record else getter, record=record))
    init_edits = _ownership(plan, data, arena)
    check(arena + len(data) <= give + 0x278, "Replacement exceeds intercepted tail")
    edits = [
        (give + 0x58, packed([branch(give + 0x58, give + 0x278), 0])),
        (arena, bytes(data)),
        (give + 0x50, packed([jump(routines["pickup", True], True)])),
        (wait + 0x50, packed([jump(routines["pickup", False], True)])),
        (wait_pickup + 0x48, packed([jump(routines["pickup", False], True)])),
    ]
    if plan.vendor:
        edits += [
            (sellable + 12, packed([jump(routines["vendor", False], True)])),
            (buy + 0x1EC, packed([jump(routines["vendor", True], True)])),
            (buy + 0x1F4, packed([branch(buy + 0x1F4, buy + 0x338), 0])),
            *((site, packed([jump(routines["vendor", False], True)])) for site in sites),
        ]
    if plan.module == 3:
        edits += _max_security_rewards(plan, getter, routines["pickup", True])
    if plan.module == 13:
        edits += _casino(plan, wait, getter, plan.tables["pickup"])
    edits += init_edits
    plan.locations, plan.marker_address = locations, arena
    plan.patches.extend(plan.capture(edits))


def _vendor_only(plan: LevelPlan) -> None:
    symbols = plan.symbols
    forbid(symbols, NativeFunctions.WEAPON_PICKUP_UPDATE_WAIT, NativeFunctions.WEAPON_PICKUP_UPDATE_WAIT_FOR_PICKUP)
    getter, setter = require(symbols, NativeFunctions.GADGET_PLAYER_HAS_GADGET,
                             NativeFunctions.GADGET_SET_GADGET_OWNERSHIP_STATUS)
    sellable, buy = _vendor_purchase(plan, getter, setter)
    sites = _offer_gates(plan, getter, sellable, buy)
    arena = buy + 0x1FC
    plan.locations = {"vendor": dict(VENDOR_LOCATIONS)}
    plan.tables = {"vendor": arena + 16}
    # Hide weapons without a vendor check, regardless of AP ownership.
    data = bytearray(MARKER) + _flags(VENDOR_LOCATIONS, HIDDEN)
    reader = arena + len(data)
    data.extend(flag_routine(table=arena + 16, fallback=getter, record=False))
    recorder = arena + len(data)
    data.extend(flag_routine(table=arena + 16, fallback=setter, record=True))
    init_edits = _ownership(plan, data, arena)
    check(arena + len(data) <= buy + 0x338, "Vendor hooks exceed the purchase tail")
    edits = [(buy + 0x1F4, packed([branch(buy + 0x1F4, buy + 0x338), 0])), (arena, bytes(data)),
             (buy + 0x1EC, packed([jump(recorder, True)])), (sellable + 12, packed([jump(reader, True)])),
             *((site, packed([jump(reader, True)])) for site in sites), *init_edits]
    plan.marker_address = arena
    plan.patches.extend(plan.capture(edits))


def _equipment_only(plan: LevelPlan) -> None:
    storage, original = triangle_storage(plan.image, plan.symbols)
    data = bytearray(packed([m.jr(m.RA), m.NOP]) + MARKER)
    init_edits = _ownership(plan, data, storage)
    if len(data) > EQUIPMENT_ONLY_LIMIT:
        raise RuntimeError("Equipment initialization overlaps connection warning storage")
    plan.marker_address = storage + 8
    plan.patches.append(Patch(storage, original[:len(data)], bytes(data)))
    plan.patches.extend(plan.capture(init_edits))


def build_hooks(plan: LevelPlan) -> None:
    give = plan.symbols.get(NativeFunctions.WEAPON_PICKUP_GIVE_WEAPON)
    if give is not None:
        _weapon_pickup(plan, give)
    elif plan.vendor:
        _vendor_only(plan)
    else:
        _equipment_only(plan)
