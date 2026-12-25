"""The vendor's purchases tab lists the seed's AP offers, from a descriptor table the client shows or hides."""
import struct

from worlds.sac.constants import CHALLENGE_VENDOR_LOCATIONS, MOD_WEAPON, VENDOR_CASES, WEAPON_MODS, NativeFunctions
from worlds.sac.iso_patcher.layouts import Address, VendorCatalogLayout, VendorDescriptor
from worlds.sac.iso_patcher.toolchain import mips as m
from worlds.sac.iso_patcher.toolchain.asm import Patch, branch, jump, packed, words
from worlds.sac.iso_patcher.toolchain.symbols import require

from .level_plan import LevelPlan
from .vendor_tabs import build_vendor_tabs

START = 0x70
END = 0x738
ROW_SIZE = 0x1C
ICON = 73
# Kind, ICONMENU node type, and the descriptor byte for an unchecked offer.
KINDS = (("vendor", 0, 1), ("mods", 3, 1), ("titan", 4, 3))
# The retail ammo tab needs up to 41 rows (40 gadgets plus "buy all").
AMMO_ROWS = 41
GUARDS = {0: 0x27BDFF70, 0x54: 0x27A20010, 0x70: 0x24020011}


def entries(plan: LevelPlan):
    mods = {mod.mod_id: MOD_WEAPON[mod.name].slot for mod in WEAPON_MODS}
    result = []
    for kind, node_type, unchecked in KINDS:
        for slot in plan.locations.get(kind, {}):
            weapon, mod = (mods[slot], slot) if kind == "mods" else (slot, 0)
            result.append((plan.tables[kind] + slot, weapon | mod << 8 | node_type << 16 | unchecked << 24))
    return result


def routine(descriptors, count, header_low, add_item, has_items, affordable, address, tail):
    asm = m.Assembler(*m.li32(m.S1, descriptors), *m.li32(m.S2, descriptors + count * 8),
                      m.addiu(m.S3, m.S7, header_low))
    if count:
        asm.label("loop")
        asm.emit(m.lw(m.T0, 0, m.S1), m.lbu(m.V0, 0, m.T0), m.lw(m.S0, 4, m.S1), m.srl(m.T3, m.S0, 24))
        # Skip offers whose table byte isn't the descriptor's unchecked value.
        asm.branch(m.bne(m.V0, m.T3, 0), "next")
        asm.emit(m.addu(m.A0, m.S3, m.ZERO), m.addiu(m.A1, m.ZERO, ICON),
                 m.addu(m.A2, m.ZERO, m.ZERO), m.srl(m.A3, m.S0, 16), m.andi(m.A3, m.A3, 255),
                 m.andi(m.T0, m.S0, 255), m.srl(m.T1, m.S0, 8), m.andi(m.T1, m.T1, 255),
                 jump(add_item, True), m.addu(m.T2, m.ZERO, m.ZERO))
        asm.label("next")
        asm.emit(m.addiu(m.S1, m.S1, 8))
        asm.branch(m.bne(m.S1, m.S2, 0), "loop")
    # Count the rows actually added, not the descriptors, to spot an empty shop.
    asm.emit(m.lw(m.V1, 0x54, m.S3), m.sltu(m.V1, m.ZERO, m.V1))
    for flag in (has_items, affordable):
        asm.emit(*m.li32(m.T0, flag), m.sb(m.V1, 0, m.T0))
    asm.emit(branch(address + len(asm) * 4, tail), 0)
    return asm.code()


def build_vendor_catalog(plan: LevelPlan) -> VendorCatalogLayout:
    image = plan.image
    buy, begin, add, end = require(plan.symbols, NativeFunctions.SCRNVENDOR_PROCESS_PURCHASE,
                                   "ICONMENU_BeginAddingMenuItems__FP9tICONMENUPvUi",
                                   "ICONMENU_AddItem__FP9tICONMENUUiUiUiUiUiUi",
                                   "ICONMENU_EndAddingMenuItems__FP9tICONMENU")
    call = image.word(buy + 0x338)
    if call >> 26 != 3:
        raise RuntimeError("Vendor rebuild call changed")
    builder = (call & 0x3FFFFFF) << 2
    original = image.read(builder, END)
    w = words(original)
    guards = {**GUARDS, 0x4C: jump(begin, True), **dict.fromkeys((0x300, 0x43C, 0x4DC, 0x660, 0x6FC), jump(add, True))}
    if (any(w[offset // 4] != value for offset, value in guards.items())
            or image.read(builder + 0x740, 4) != packed([jump(end, True)])
            or w[0x24 // 4] & 0xFFFF0000 != 0x24840000
            or w[0x58 // 4] & 0xFFFF0000 != 0x3C030000
            or w[0x60 // 4] & 0xFFFF0000 != 0x3C020000
            or w[0x64 // 4] & 0xFFFF0000 != 0xA0600000
            or w[0x68 // 4] & 0xFFFF0000 != 0xA0400000):
        raise RuntimeError("Vendor catalog layout changed")
    rows = entries(plan)
    catalog_start = builder + START + 8
    args = (len(rows), w[0x24 // 4] & 65535, add, m.signed_address(w[0x58 // 4], w[0x64 // 4]),
            m.signed_address(w[0x60 // 4], w[0x68 // 4]), catalog_start, builder + END)
    descriptors = catalog_start + len(routine(0, *args))
    code = routine(descriptors, *args)
    case_descriptors, location_descriptors, challenge_descriptors = [], [], set()
    index = 0
    for kind, _, unchecked in KINDS:
        for name in plan.locations.get(kind, {}).values():
            address = Address(descriptors + index * 8 + 7)
            location_descriptors.append(VendorDescriptor(address=address, name=name, unchecked=unchecked))
            case_descriptors.append(VendorDescriptor(address=address, name=VENDOR_CASES[name], unchecked=unchecked))
            if name in CHALLENGE_VENDOR_LOCATIONS:
                challenge_descriptors.add(address)
            index += 1
    buffer = descriptors + len(rows) * 8
    tab_patches, dispatch = build_vendor_tabs(plan, builder, original, catalog_start, descriptors, len(rows))
    payload = bytearray(original[:START]) + dispatch + code
    for row in rows:
        payload.extend(struct.pack("<2I", *row))
    # A row buffer for ICONMENU inside the replaced builder, big enough for
    # the full NG+ catalog. Both tabs share it.
    payload.extend(bytes(max(AMMO_ROWS, len(rows)) * ROW_SIZE))
    if len(payload) > END:
        raise RuntimeError("AP vendor catalog exceeds verified storage")
    struct.pack_into("<I", payload, 0x0C, m.lui(m.A1, m.hi(buffer)))
    struct.pack_into("<I", payload, 0x1C, m.addiu(m.A1, m.A1, m.lo(buffer)))
    # The per-offer gate patches inside the builder aren't needed any more.
    # The purchase recorders and flag tables live elsewhere and stay.
    plan.patches[:] = [patch for patch in plan.patches if not builder <= patch.address < builder + END]
    for start, stop in plan.catalog_only_ranges:
        patch = next(patch for patch in plan.patches
                     if patch.address <= start and stop <= patch.address + len(patch.replacement))
        plan.patches.remove(patch)
        for low, high in ((patch.address, start), (stop, patch.address + len(patch.replacement))):
            if low < high:
                a, b = low - patch.address, high - patch.address
                plan.patches.append(Patch(low, patch.original[a:b], patch.replacement[a:b]))
    plan.patches.extend([*tab_patches, Patch(builder, original[:len(payload)], bytes(payload))])
    return VendorCatalogLayout(case_descriptors=tuple(case_descriptors),
                               location_descriptors=tuple(location_descriptors),
                               challenge_descriptors=frozenset(challenge_descriptors))
