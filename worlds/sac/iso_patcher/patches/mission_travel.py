"""Finishing a mission returns to Case Files instead of travelling on to the next level."""
from functools import partial

from worlds.sac.constants import CASE_MODULES, NATIVE_FINISH_CASES, GameState, SACCases
from worlds.sac.constants import NativeFunctions as Functions
from worlds.sac.iso_patcher.layouts import Address, MissionTravelLayout
from worlds.sac.iso_patcher.toolchain import mips as m
from worlds.sac.iso_patcher.toolchain.asm import Patch, branch, jump, packed
from worlds.sac.iso_patcher.toolchain.symbols import require

from . import patch_helpers
from .level_plan import LevelPlan

HELPER_PROLOGUE = (0x27BDFFF0, 0xFFB00000, 0xFFBF0008)
HELPER_DECISION_OFFSET = 0x14
HELPER_DECISION = (0x0050102B, 0x14400010, 0x0200202D)
OPEN_MAP_CALL = 0x20
MAP_SCREEN_ARGUMENT = 0x34
MAP_SCREEN_INSTRUCTION = 0x2404000E

CONTINUE = 0x188
CONTINUE_END = 0x228
CONTINUE_END_INSTRUCTION = 0x1240000B
CALLBACK = 0x38
CALLBACK_HIGH = 0x158
CALLBACK_LOW = 0x160
CALLBACK_TRAVEL_CALL = 0x20
CALLBACK_RETURN = 0x28
CALLBACK_EPILOGUE = (0xDFBF0000, 0x03E00008, 0x27BD0010)
# Klunk's Lair and the credits own the transition to the ending.
ENDING_MODULES = frozenset((CASE_MODULES[SACCases.KLUNKS_LAIR], 32))


def _story_routes(plan, expect, helper, change):
    """Result-screen Continue paths bypass the shared completion helper."""
    symbols, edits = plan.symbols, []
    highest = symbols.get("GLOBALVARS_GetHighestLevelCanGoTo__Fv")
    for name, offset in (("SCRNGADGETBOTARENA_Update__Fv", 0x124), ("SCRNVEHICLECHALLENGES_Update__Fv", 0x20C)):
        address = symbols.get(name)
        if address is None:
            continue
        if highest is None:
            raise ValueError("Missing story destination export")
        site = address + offset
        expect(site, (jump(highest, True), 0, 0x0040202D, jump(change, True), 0x24050001), "Story Continue travel")
        edits.append(Patch(site + 12, packed([jump(change, True)]), packed([jump(helper, True)])))
    vehicle = symbols.get("SCRNVEHICLECHALLENGES_Exit__Fv")
    update = symbols.get("SCRNVEHICLECHALLENGES_Update__Fv")
    if vehicle is not None and update is not None:
        callback = vehicle + 0x90
        expect(update + 0x1E4, (m.lui(m.A2, m.hi(callback)), 0x0200202D,
                                m.addiu(m.A2, m.A2, m.lo(callback))), "Vehicle movie callback registration")
        if highest is None:
            raise ValueError("Missing story destination export")
        expect(callback, (0x27BDFFF0, 0xFFBF0000, jump(highest, True), 0, 0x0040202D, jump(change, True),
                          0x24050001, 0xDFBF0000, 0x03E00008, 0x27BD0010), "Vehicle movie completion travel")
        edits.append(Patch(callback + 0x14, packed([jump(change, True)]), packed([jump(helper, True)])))
    # The map's level 14 -> 15 movie callback is an explicit player
    # selection. Leave it alone or it will reopen Case Files in a loop.
    return edits


def _case_files(plan, expect, helper, map_ender, update, change):
    expect(helper, HELPER_PROLOGUE, "Mission-end travel")
    expect(helper + HELPER_DECISION_OFFSET, HELPER_DECISION, "Mission-end travel")
    expect(helper + OPEN_MAP_CALL, (jump(map_ender, True),), "Mission-end map")
    expect(helper + MAP_SCREEN_ARGUMENT, (MAP_SCREEN_INSTRUCTION,), "Case Files")
    expect(update + 0x314, (jump(change, True), 0x24050001), "Case Files travel")
    # Keep the native level-ender flag, pause-mode handling and same-case
    # replay. Fall through to the map even on the first clear.
    edits = [Patch(helper + 0x18, packed([HELPER_DECISION[1]]), packed([m.NOP]))]
    mailbox = None
    if plan.module in NATIVE_FINISH_CASES:
        # Quasar and Bunker used to rely on seeing the next intro. Use
        # the unreachable direct-travel delay slot as a completion latch.
        mailbox = helper + 0x60
        expect(helper + 0x5C, (jump(change, True), 0x24050001), "Completion latch")
        code = packed([*m.li32(m.T0, mailbox), m.addiu(m.T1, m.ZERO, 1), m.sw(m.T1, 0, m.T0), m.NOP])
        edits = [Patch(helper + 0x0C, plan.image.read(helper + 0x0C, len(code)), code),
                 Patch(mailbox, packed([0x24050001]), packed([0]))]
        # Both map paths return success. The replacement above never changes s0.
        for offset in (0x44, 0x58):
            expect(helper + offset, (0xDFB00000,), "Completion return")
            edits.append(Patch(helper + offset, packed([0xDFB00000]), packed([m.addiu(m.V0, m.ZERO, 1)])))
    # Back in the child list still returns to the parent. At the root,
    # ordinary pause menus keep their previous-screen path. A level end
    # instead passes the *current* module to the map's own travel call.
    # The LUI in the delay slot is relocated with the HUD data.
    hud_high = plan.image.word(update + 0x178)
    if hud_high >> 16 != 0x3C04:
        raise RuntimeError("Case Files HUD address changed")
    current = GameState.CURRENT_MODULE
    for offset, original, replacement in (
        (0xE0, (m.bne(m.V1, m.ZERO, 6),), (m.bne(m.V1, m.ZERO, (0x140 - 0xE4) // 4),)),
        (0x13C, (m.bne(m.V1, m.ZERO, (0x3E0 - 0x140) // 4), hud_high, branch(0x144, 0x1CC), m.NOP),
         (m.beq(m.V1, m.ZERO, (0x1CC - 0x140) // 4), m.lui(m.A0, current >> 16),
          branch(0x144, 0x314), m.lw(m.A0, m.lo(current), m.A0))),
    ):
        expect(update + offset, original, "Case Files cancel")
        edits.append(Patch(update + offset, packed(original), packed(replacement)))
    return edits, mailbox


def _arena_routes(plan, expect, helper):
    update, exit_screen, next_level, set_next, change = require(
        plan.symbols, Functions.SCRNRATCHETARENA_UPDATE, Functions.SCRNRATCHETARENA_EXIT,
        Functions.ARENA_GET_LEVEL_TO_LOAD, Functions.SET_NEXT_LEVEL, Functions.UPDATE_CHANGE_TO_LEVEL)
    direct = update + CONTINUE
    callback = exit_screen + CALLBACK
    original_direct = (jump(next_level, True), 0, 0x10000014, 0x0040202D)
    for address, expected in (
        (direct, original_direct),
        (update + CONTINUE_END, (CONTINUE_END_INSTRUCTION,)),
        (callback, (0x27BDFFF0, 0xFFBF0000, jump(next_level, True), 0, jump(set_next, True), 0x0040202D)),
        (callback + CALLBACK_TRAVEL_CALL, (jump(change, True),)),
        (callback + CALLBACK_RETURN, CALLBACK_EPILOGUE),
        # The LUI/ADDIU pair registering the movie callback.
        (update + CALLBACK_HIGH, (m.lui(m.A2, m.hi(callback)),)),
        (update + CALLBACK_LOW, (m.addiu(m.A2, m.A2, m.lo(callback)),)),
    ):
        expect(address, expected, "Ratchet completion travel")
    return [
        Patch(direct, packed(original_direct),
              packed([jump(helper, True), 0, branch(direct + 8, update + CONTINUE_END), 0])),
        Patch(callback + CALLBACK_TRAVEL_CALL, packed([jump(change, True)]), packed([jump(helper, True)])),
    ]


def build_mission_travel(plan: LevelPlan) -> MissionTravelLayout | None:
    if plan.module in ENDING_MODULES:
        return None
    helper, map_ender, change, update = require(
        plan.symbols, Functions.UPDATE_CHANGE_TO_LEVEL_OR_MAP_IF_ALREADY_COMPLETED,
        Functions.SCRNGALACTICMAP_SET_LEVEL_ENDER, Functions.UPDATE_CHANGE_TO_LEVEL, "SCRNGALACTICMAP_Update__Fv")
    expect = partial(patch_helpers.expect, plan.image)
    case_files, mailbox = _case_files(plan, expect, helper, map_ender, update, change)
    plan.patches.extend([*case_files, *_arena_routes(plan, expect, helper),
                         *_story_routes(plan, expect, helper, change)])
    return None if mailbox is None else MissionTravelLayout(completion_mailbox=Address(mailbox))
