"""Builds the patched level modules for the ISO. Anything that depends on the
seed is a table the client fills in at runtime.
"""
from dataclasses import replace

from worlds.sac.iso_patcher.layouts import Address, HooksLayout, LevelLayout
from worlds.sac.iso_patcher.toolchain.image import ModuleImage
from worlds.sac.iso_patcher.toolchain.layout_compiler import LayoutCompiler
from worlds.sac.iso_patcher.toolchain.module_arena import ModuleArena, reserve_arena
from worlds.sac.iso_patcher.toolchain.plan_compiler import compile_native_plan
from worlds.sac.iso_patcher.toolchain.snr2 import SNR2Module

from .connection_warning import build_connection_warning
from .credits import prepare_credits
from .helpdesk import lock_helpdesk
from .hooks import build_hooks
from .keycard_hunt import build_keycard_hunt
from .level_plan import LevelPlan
from .menu_presentation import build_menus
from .mirrored_levels import build_mirrored_levels
from .mission_travel import build_mission_travel
from .native_layouts import native, one_liner
from .omni_key import build_omni_key
from .progression import build_progression
from .skins import build_skins
from .text_box import build_hud_effects
from .titan_vendor import build_titan_vendor
from .vendor_catalog import build_vendor_catalog
from .vendor_icon import build_vendor_icon
from .vendor_presentation import build_vendor_presentation
from .weapon_mods import build_weapon_mods
from .wrench import build_wrench

CREDITS_MODULE = 32
LAYOUT_BASE = 0x400000


def prepare_level(base, loaded, symbols, module, vendor, arena_start, *, identity=b""):
    plan = LevelPlan(image=ModuleImage(base, loaded), symbols=symbols, module=module, vendor=vendor,
                     arena=ModuleArena(base, loaded, arena_start))
    identity_address = plan.arena.allocate(identity) if identity else base + arena_start
    plan.patches.extend(lock_helpdesk(symbols))
    build_hooks(plan)
    build_mirrored_levels(plan)
    wrench = build_wrench(plan)
    travel = build_mission_travel(plan)
    skins = build_skins(plan)
    mods = build_weapon_mods(plan)
    catalog = presentation = None
    if vendor:
        build_vendor_icon(plan)
        build_titan_vendor(plan)
        catalog = build_vendor_catalog(plan)
        presentation = build_vendor_presentation(plan)
    warning = build_connection_warning(plan)
    hud = build_hud_effects(plan, one_liner(plan.image, symbols))
    hunt = build_keycard_hunt(plan)
    progression, stealth, failure = build_progression(plan)
    menus = build_menus(plan)
    build_omni_key(plan)
    if module == CREDITS_MODULE:
        plan.patches.extend(prepare_credits(base, loaded, symbols, plan.arena))
    hooks = HooksLayout(
        marker_address=Address(plan.marker_address),
        tables={name: Address(address) for name, address in plan.tables.items()},
        locations=plan.locations, entitlement_table=Address(plan.entitlement_table),
        gadget_base=Address(plan.gadget_base),
        omni_address=None if plan.omni_address is None else Address(plan.omni_address))
    layout = LevelLayout(
        size=0, identity=identity, identity_address=Address(identity_address), hooks=hooks, wrench=wrench,
        mission_travel=travel, skins=skins, weapon_mods=mods, progression=progression, menus=menus,
        connection_warning=warning, keycard_hunt=hunt, mission_failure=failure, stealth=stealth,
        vendor_catalog=catalog, presentation=presentation, native=native(plan.image, symbols), hud=hud)
    return [*plan.patches, *plan.arena.patches], layout


def compile_level(data, imports, module, vendor, *, identity=b"", with_layout=False):
    expanded, start = reserve_arena(data)

    def builder(base, loaded, symbols):
        return prepare_level(base, loaded, symbols, module, vendor, start, identity=identity)[0]

    compiled = compile_native_plan(expanded, imports, builder, arena_start=start)
    if not with_layout:
        return compiled
    loaded, symbols = SNR2Module(expanded).relocate(LAYOUT_BASE, imports)
    _, layout = prepare_level(LAYOUT_BASE, loaded, symbols, module, vendor, start, identity=identity)
    layout = LayoutCompiler(compiled, imports, LAYOUT_BASE).finish(layout)
    return compiled, replace(layout, size=len(compiled))
