"""Vendor mod purchases record a check in a table instead of installing the mod, and the vendor reads
that table to decide which offers are already bought. The client installs mods that AP sends.
"""
from worlds.sac.constants import WEAPON_MODS, NativeFunctions, NativeGlobals
from worlds.sac.iso_patcher.layouts import Address, WeaponModsLayout
from worlds.sac.iso_patcher.toolchain import mips as m
from worlds.sac.iso_patcher.toolchain.asm import Patch, jump, packed
from worlds.sac.iso_patcher.toolchain.symbols import require

from .debug_stubs import free_debug_stubs
from .level_plan import LevelPlan

# Mods the vendor sells; challenge rewards are installed by the game.
VENDOR_MODS = tuple(mod for mod in WEAPON_MODS if not mod.challenge_reward)
# One purchase flag per mod id: 1 unchecked, 2 checked or not an AP location.
TABLE_SIZE = 32


def mod_locations() -> dict[int, str]:
    return {mod.mod_id: mod.location for mod in VENDOR_MODS}


def build_weapon_mods(plan: LevelPlan) -> WeaponModsLayout:
    image, symbols = plan.image, plan.symbols
    gadgets, mod_list = require(symbols, NativeGlobals.GADGET_LIST, NativeGlobals.MOD_LIST)
    if not plan.vendor:
        return WeaponModsLayout(base=Address(gadgets), mod_list=Address(mod_list), table=None)
    buy, install, installed, alternate, browse = require(
        symbols,
        NativeFunctions.SCRNVENDOR_PROCESS_PURCHASE,
        NativeFunctions.GADGET_INSTALL_MOD,
        NativeFunctions.GADGET_IS_MOD_INSTALLED,
        NativeFunctions.SCRNMODVENDOR_PROCESS_PURCHASE,
        NativeFunctions.SCRNMODVENDOR_UPDATE_BROWSE_STATE,
    )
    if (
        image.read(buy + 0x138, 12) != packed([0x8E450014, jump(install, True), 0x8E440010])
        or image.read(buy + 0x14C, 8) != packed([0x1000007D, 0])
        or image.read(alternate + 0x7C, 8) != packed([jump(install, True), 0x0220282D])
    ):
        raise RuntimeError("Native mod purchase layout changed")
    guards, ranges = free_debug_stubs(image, symbols)
    recorder = ranges[0][0]
    table, reader = buy + 0x11C, buy + 0x13C
    flags = bytearray([2] * TABLE_SIZE)
    for mod_id in mod_locations():
        flags[mod_id] = 1
    record_code = packed(
        [*m.li32(m.V1, table), 0x00651821, 0x24020002, 0x03E00008, 0xA0620000]
    )
    read_code = packed(
        [*m.li32(m.V1, table), 0x00651821, 0x90620000, 0x03E00008, 0x2442FFFF]
    )
    payload = packed([jump(recorder, True), 0x8E450014, jump(buy + 0x338), 0]) + flags + read_code
    call = image.word(buy + 0x338)
    if call >> 26 != 3:
        raise RuntimeError("Native vendor builder changed")
    builder = (call & 0x3FFFFFF) << 2
    edits = [
        *guards,
        Patch(recorder, image.read(recorder, len(record_code)), record_code),
        Patch(buy + 0x10C, image.read(buy + 0x10C, len(payload)), payload),
        Patch(alternate + 0x7C, packed([jump(install, True)]), packed([jump(recorder, True)])),
    ]
    for site in (builder + 0x37C, builder + 0x56C, browse + 0x2C0, browse + 0xC98):
        if image.read(site, 4) != packed([jump(installed, True)]):
            raise RuntimeError("Native mod offer ownership gate changed")
        edits.append(Patch(site, packed([jump(installed, True)]), packed([jump(reader, True)])))
    plan.tables["mods"], plan.locations["mods"] = table, mod_locations()
    plan.patches.extend(edits)
    return WeaponModsLayout(base=Address(gadgets), mod_list=Address(mod_list), table=Address(table))
