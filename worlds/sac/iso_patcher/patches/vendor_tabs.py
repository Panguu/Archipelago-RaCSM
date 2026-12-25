"""Two vendor tabs: the retail ammo list and the AP catalog. Up and Down switch between them."""
from worlds.sac.iso_patcher.toolchain import mips as m
from worlds.sac.iso_patcher.toolchain.asm import Patch, jump, packed, words
from worlds.sac.iso_patcher.toolchain.symbols import require

from .level_plan import LevelPlan
from .patch_helpers import Storage, masked_digest

# Debug draw routines that only build geometry on their own stack and never
# draw it. They return straight away and their bodies become free space.
STORAGE = (
    ("DEBUGDRAW_DrawArrowFlat__FPC4VEC3T0fUiT0", 336,
     "25ca36ae2bf19eeaa01db26cd51632c721b84f2142764080363216d98399886c"),
    ("DEBUGDRAW_DrawTrigger__FPC7TriggerUi", 336,
     "82052e02601e8c1f0e5f248d6e99c648b9650570887839035fb4d8116f5f1ffe"),
    ("DEBUGDRAW_DrawCapsule__FPC4VEC3T0ffUi", 208,
     "569e75adbcc924d4026e983c89acaca56abb35aba277d6d1561316b56f0f2ea9"),
)
STORAGE_CALLS = (
    ((0xFC, "__aml__5AVec3f"), (0x130, "SetARGB__7ApeRGBAUi")),
    ((0x24, "TRIGGER_GetAABB__FPC7TriggerP4VEC3T1"),
     (0x88, "TRIGGER_GetCenterPoint__FPC7TriggerP4VEC4"),
     (0xFC, "SetCenter__9ApeSphereRC5AVec3"), (0x108, "SetRadius__9ApeSpheref"),
     (0x114, "SetARGB__7ApeRGBAUi"), (0x128, "SetARGB__7ApeRGBAUi")),
    ((0x4C, "SetCenter__9ApeSphereRC5AVec3"), (0x58, "SetRadius__9ApeSpheref"),
     (0x64, "SetARGB__7ApeRGBAUi"), (0x90, "SetCenter__9ApeSphereRC5AVec3"),
     (0x9C, "SetRadius__9ApeSpheref"), (0xA8, "SetARGB__7ApeRGBAUi")),
)
AMMO_CALLS = (
    (0x8C, "GADGET_IsGadgetOfChar__F8PLR_TYPE7eGADGET"), (0x9C, "GADGET_PlayerHasGadget__FUi"),
    (0xAC, "GADGET_PlayerHasButItIsHidden__FUi"), (0xC4, "GADGET_GetData__FUi"),
    (0xD0, "GADGET_GetDataDef__FUi"), (0x144, "PAUSEMODE_GetCurrentPauseScreen__Fv"),
    (0x220, "ICONMENU_AddItem__FP9tICONMENUUiUiUiUiUiUi"), (0x264, "ICONMENU_AddItem__FP9tICONMENUUiUiUiUiUiUi"),
)
AMMO_START, AMMO_END, AMMO_TAIL = 0x70, 0x284, 0x738
AMMO_RELOCATIONS = (0x7C, 0x84, 0x154, 0x168, 0x210, 0x23C, 0x248, 0x24C, 0x26C, 0x270, 0x280)
AMMO_DIGEST = "65b3f0cbbcbf7c13089236225da7c825b9397a2e46cf48975cb1ede63b2afb0f"
# The ammo builder is split in two here, never between a branch and its delay slot.
AMMO_PIECES = ((AMMO_START, 0x178), (0x178, AMMO_END))
# The initial-tab routine is split after this many instructions (after an ADDIU, not in a delay slot).
INITIAL_TAB_SPLIT = 11


def initial_tab_routine(mode, descriptors, count, builder):
    # Open on the purchases tab only if some row is actually showing.
    asm = m.Assembler(*m.li32(m.T0, descriptors), *m.li32(m.T1, descriptors + count * 8), m.addiu(m.T2, m.ZERO, 1))
    if count:
        asm.label("loop")
        asm.emit(m.lw(m.T3, 0, m.T0), m.lbu(m.T3, 0, m.T3), m.lbu(m.V0, 7, m.T0))
        asm.branch(m.beq(m.T3, m.V0, 0), "found")
        asm.emit(m.addiu(m.T0, m.T0, 8))
        asm.branch(m.bne(m.T0, m.T1, 0), "loop")
        asm.branch(m.beq(m.ZERO, m.ZERO, 0), "done")
        asm.label("found")
        asm.emit(m.addiu(m.T2, m.ZERO, 0))
        asm.label("done")
    asm.emit(*m.li32(m.T0, mode), m.sb(m.T2, 0, m.T0), jump(builder), 0)
    return asm.code()


def split_initial_tab(code, first, second):
    instructions = words(code)

    def address(index):
        return first + index * 4 if index < INITIAL_TAB_SPLIT else second + (index - INITIAL_TAB_SPLIT) * 4

    for index, word in enumerate(instructions):
        if m.is_branch(word):
            target = m.branch_target(word, index * 4) // 4
            instructions[index] = m.retarget(word, address(index), address(target))
    return (packed([*instructions[:INITIAL_TAB_SPLIT], jump(second), 0]),
            packed(instructions[INITIAL_TAB_SPLIT:]))


def input_routine(mode, pressed, original, builder, dirty):
    # Uses button presses, not held buttons or the analog stick. Switching
    # tabs swallows that frame's confirm, so pressing Down and X together
    # can't buy the first row of the new tab.
    asm = m.Assembler(m.addiu(m.SP, m.SP, -16), m.sd(m.RA, 0, m.SP),
                      m.sw(m.A0, 8, m.SP), jump(pressed, True), 0,
                      m.andi(m.V0, m.V0, 12), m.addiu(m.T1, m.ZERO, 4))
    asm.branch(m.beq(m.V0, m.T1, 0), "check", delay=m.addiu(m.T2, m.ZERO, 0))
    asm.emit(m.addiu(m.T1, m.ZERO, 8))
    asm.branch(m.bne(m.V0, m.T1, 0), "normal", delay=m.addiu(m.T2, m.ZERO, 1))
    asm.label("check")
    asm.emit(*m.li32(m.T0, mode), m.lbu(m.T1, 0, m.T0))
    asm.branch(m.beq(m.T1, m.T2, 0), "normal", delay=0)
    asm.emit(m.sb(m.T2, 0, m.T0), jump(builder, True), 0,
             *m.li32(m.T0, dirty), m.addiu(m.T1, m.ZERO, 1),
             m.sb(m.T1, 0, m.T0), m.ld(m.RA, 0, m.SP),
             m.addiu(m.SP, m.SP, 16), m.jr(m.RA), m.addu(m.V0, m.ZERO, m.ZERO))
    asm.label("normal")
    asm.emit(m.lw(m.A0, 8, m.SP), m.ld(m.RA, 0, m.SP), jump(original), m.addiu(m.SP, m.SP, 16))
    return asm.code()


def relocate_ammo(original, builder, destinations, tail):
    """The two ammo builder pieces at `destinations`. JALs keep their targets; relative branches are recalculated."""
    low_halves = tuple(offset - AMMO_START for offset in AMMO_RELOCATIONS)
    if masked_digest(original[AMMO_START:AMMO_END], low_halves) != AMMO_DIGEST:
        raise RuntimeError("Native vendor ammo builder changed")

    def locate(address):
        offset = address - builder
        if offset == AMMO_END:
            return destinations[1] + AMMO_END - AMMO_PIECES[1][0]
        for (start, end), destination in zip(AMMO_PIECES, destinations, strict=True):
            if start <= offset < end:
                return destination + offset - start
        raise RuntimeError("Ammo branch leaves the verified builder")

    return [m.relocate(original[start:end], builder + start, destination, locate)
            + packed([jump(tail if end == AMMO_END else locate(builder + end)), 0])
            for (start, end), destination in zip(AMMO_PIECES, destinations, strict=True)]


def build_vendor_tabs(plan: LevelPlan, builder, original, catalog, descriptors, count):
    """Return the tab patches and the dispatch code that starts the replaced builder."""
    symbols, image = plan.symbols, plan.image
    for offset, name in AMMO_CALLS:
        if words(original[offset:offset + 4]) != [jump(require(symbols, name), True)]:
            raise RuntimeError("Native vendor ammo call changed")
    if original[0x1B0:0x1B4] != original[0x1F8:0x1FC]:
        raise RuntimeError("Native vendor ammo conversion changed")
    storage = Storage()
    for (name, size, digest), calls in zip(STORAGE, STORAGE_CALLS, strict=True):
        address = require(symbols, name)
        native = image.read(address, size)
        if masked_digest(native) != digest:
            raise RuntimeError(f"Vendor tab storage changed: {name}")
        if any(words(native[offset:offset + 4]) != [jump(require(symbols, target), True)]
               for offset, target in calls):
            raise RuntimeError(f"Vendor tab storage calls changed: {name}")
        if plan.overlaps(address, size):
            raise RuntimeError("Vendor tab storage is occupied")
        storage.patches.append(Patch(address, native[:8], packed([m.jr(m.RA), 0])))
        storage.claim(address, native, free_from=address + 8)

    ammo = (storage.free[0][0], storage.free[1][0])
    for address, code in zip(ammo, relocate_ammo(original, builder, ammo, builder + AMMO_TAIL), strict=True):
        storage.reserve(address, code)
    mode = storage.allocate(bytes(4))
    dispatch = storage.allocate(packed([*m.li32(m.T0, mode), m.lbu(m.T0, 0, m.T0), m.beq(m.T0, m.ZERO, 3), 0,
                                        jump(ammo[0]), 0, jump(catalog), 0]))
    browse, init, pressed, analog = require(
        symbols, "SCRNVENDOR_UpdateBrowseState__Fv", "SCRNVENDOR_Init__Fv",
        "CONTROLLER_GetButtonsPressed__FUi", "CONTROLLER_GetButtonsPressedWithAnalog__FUi")
    browse_call, init_call = image.read(browse + 0x18, 8), image.read(init + 0x5C, 8)
    if browse_call != packed([jump(analog, True), 0x240416C4]) or init_call != packed([jump(builder, True), 0]):
        raise RuntimeError("Vendor tab input/init call changed")
    storage.claim(browse + 0x18, browse_call)
    storage.claim(init + 0x5C, init_call)
    upper, lower = image.word(init + 0x2C), image.word(init + 0x38)
    if upper & 0xFFFF0000 != m.lui(m.V1, 0) or lower & 0xFFFF0000 != m.sb(m.V0, 0, m.V1):
        raise RuntimeError("Vendor selection refresh flag changed")
    dirty = m.signed_address(upper, lower)
    input_address = storage.allocate(input_routine(mode, pressed, analog, builder, dirty))
    initial = initial_tab_routine(mode, descriptors, count, builder)
    if count:
        # Too big for one free block, so split it across two.
        reset = storage.allocate(bytes(52))
        continuation = storage.allocate(bytes(len(initial) - 44))
        first, second = split_initial_tab(initial, reset, continuation)
        storage.replace(reset, first)
        storage.replace(continuation, second)
    else:
        reset = storage.allocate(initial)
    storage.reserve(browse + 0x18, packed([jump(input_address, True)]))
    storage.reserve(init + 0x5C, packed([jump(reset, True)]))
    return storage.patches, packed([jump(dispatch), 0])
