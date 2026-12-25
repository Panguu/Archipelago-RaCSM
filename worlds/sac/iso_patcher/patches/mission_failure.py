"""Mission and player failure set a latch the client reads, for DeathLink."""
from worlds.sac.iso_patcher.layouts import Address, Code, MissionFailureLayout
from worlds.sac.iso_patcher.toolchain import mips as m
from worlds.sac.iso_patcher.toolchain.asm import Patch, jump, packed

from .level_plan import LevelPlan
from .patch_helpers import resume

# Entry instructions, replayed after setting the failure latch. Only
# mission and player failure are hooked, not individual Gadgetbot deaths.
PLAYER_DEATH_ENTRIES = (
    ("PLAYER_PlayerIsDeadRequestLevelRestart__FP6PLAYER", (0x27BDFFF0, 0xFFB00000)),
    ("Begin__10QwarkDeath", (0x27BDFFE0, 0xFFB10008)),
    ("Begin__16QwarkFallToDeath", (0x27BDFFF0, 0x24030004)),
)

MISSION_FAILURE_ENTRIES = (
    # Dispatch includes the stealth takedown path, which can bypass both Begin methods.
    ("CLANK_MissionFailed__FP5CLANKP4Mobyi", (0x27BDFFD0, 0xFFB10008)),
    ("Begin__11MissionFail", (0x27BDFFE0, 0x240300A1)),
    ("Begin__15MissionFailFall", (0x27BDFFF0, 0xFFB00000)),
    ("DamController_UpdateFailScene__FP4Moby", (0x27BDFFF0, 0xFFB00000)),
    ("Arena_FailChallenge__FP4Moby", (0x24020008, 0x03E00008, 0xA0820045)),
)


def _text(plan: LevelPlan, render, flag):
    get_string = plan.symbols.get("GetStr__Fi")
    site = render + 0x14
    if get_string is None or plan.image.read(site, 8) != packed([jump(get_string, True), m.addiu(m.A0, m.ZERO, 934)]):
        raise RuntimeError("Native Mission Failed renderer changed")
    # Store this call's return address as the latch, then jump on to GetStr
    # with the original arguments. Only t0 changes.
    code = packed([m.lui(m.T0, m.hi(flag)), jump(get_string), m.sw(m.RA, m.lo(flag), m.T0)])
    entry = plan.arena.allocate(code)
    replacement = packed([jump(entry, True)])
    plan.patches.append(Patch(site, packed([jump(get_string, True)]), replacement))
    return site, replacement, entry, code


def _latch_call(plan, site, target, flag, token):
    """Record the event then tail-call the game with all arguments and ra intact."""
    original = packed([jump(target, True)])
    if plan.image.read(site, 4) != original:
        raise RuntimeError(f"Native failure call changed at {site:#x}")
    entry = plan.arena.allocate(packed([*m.li32(m.T1, token), m.lui(m.T2, m.hi(flag)),
                                       jump(target), m.sw(m.T1, m.lo(flag), m.T2)]))
    plan.patches.append(Patch(site, original, packed([jump(entry, True)])))


def _challenge_failures(plan, flag, token):
    image, symbols = plan.image, plan.symbols
    # Arena state 8 and High Stakes both request the failure prompt. The
    # quit/retry states skip it, even when they request the same level reset.
    for name, offset in (("Arena_DefaultUpdateState__FP4MobyT0", 0x20C),
                         ("HighStakesGBController_Update__FP4Mobyf", 0x588)):
        if name in symbols:
            site = symbols[name] + offset
            if image.word(site + 4) != m.addiu(m.A0, m.ZERO, 0x3F7):
                raise RuntimeError(f"Native challenge failure prompt changed: {name}")
            _latch_call(plan, site, symbols["GetStr__Fi"], flag, token)

    dance = symbols.get("DanceRoseEvent_Update__FP4Mobyf")
    if dance is not None:
        # The failed rose event fades before requesting a restart. Manual
        # restarts go through Lvl03DanceController_Restart instead.
        if image.word(dance + 0x11AC) != jump(symbols["LEVEL_RequestRestart__Fv"], True):
            raise RuntimeError("Dance failure restart changed")
        _latch_call(plan, dance + 0x1194, symbols["FADEOVERLAY_Refresh__FUiUcUcUcb"], flag, token)

    bots = symbols.get("GadgetBot_UpdateType__FP8MobyType")
    if bots is None:
        return
    fade = symbols["FADEOVERLAY_Refresh__FUiUcUcUcb"]
    # The squad can run out of bots, or GadgetBot_PlayerKill can request a
    # reset of the controlled player. Neither path fires for one lost bot.
    if image.word(bots + 0x168) != 0x1640000E:
        raise RuntimeError("Native Gadgetbot squad failure changed")
    for site in (bots + 0x180, symbols["GadgetBot_Update__FP4Mobyf"] + 0x1B8):
        if image.word(site + 4) != m.dmove(m.T0, m.ZERO):
            raise RuntimeError("Native Gadgetbot failure fade changed")
        _latch_call(plan, site, fade, flag, token)


def _vehicle(plan: LevelPlan, flag, token):
    image, symbols, allocate = plan.image, plan.symbols, plan.arena.allocate
    finish = symbols.get("VehicleChallengeController_ChallengeFinished__FUiUi")
    if finish is None or image.read(finish, 8) == packed([m.jr(m.RA), m.NOP]):
        return  # Non-vehicle modules export an unused-operative stub.
    if image.read(finish, 8) != packed([0x27BDFFE0, 0x24020002]):
        raise RuntimeError("Native vehicle challenge finish changed")
    update = symbols.get("VehicleChallengeController_Update__FP4Mobyf")
    reset = symbols.get("VehicleSectionStarter_Reset__Fv")
    start = symbols.get("VehicleChallengeController_StartChallenge__FUiUi")
    if None in (update, reset, start):
        raise RuntimeError("Native vehicle challenge exports missing")
    # Only the not-enough-rings and out-of-time branches call Reset here.
    # A successful finish calls it from somewhere else.
    for site, store in ((finish + 0x44, 0xA0620000), (update + 0x138, 0xA0500000)):
        original = image.read(site, 8)
        if original[:4] != packed([jump(reset, True)]) or int.from_bytes(original[4:], "little") & 0xFFFF0000 != store:
            raise RuntimeError("Native vehicle challenge failure branch changed")
        _latch_call(plan, site, reset, flag, token)
    # Vehicle challenges can restart without reloading the module.
    original = image.read(start, 8)
    if original[:4] != packed([0x27BDFFE0]) or int.from_bytes(original[4:], "little") & 0xFFFF0000 != 0x3C020000:
        raise RuntimeError("Native vehicle challenge start changed")
    entry = allocate(packed([m.lui(m.T0, m.hi(flag)), m.sw(m.ZERO, m.lo(flag), m.T0)])
                     + resume(original, start))
    plan.patches.append(Patch(start, original, packed([jump(entry), m.NOP])))


def build_mission_failure(plan: LevelPlan) -> MissionFailureLayout | None:
    image, symbols, allocate = plan.image, plan.symbols, plan.arena.allocate
    render = symbols.get("CLANK_MissionFailedText__FPv")
    entries = []
    for table, player_death in ((PLAYER_DEATH_ENTRIES, True), (MISSION_FAILURE_ENTRIES, False)):
        for name, instructions in table:
            address = symbols.get(name)
            if address is None:
                continue
            original = packed(instructions)
            if image.read(address, len(original)) != original:
                raise RuntimeError(f"Native failure entry changed: {name}")
            entries.append((address, original, player_death))
    for name, high in (("Enter__14GCP_DeathStateP16GiantClankPlayer", 0x3C020000),
                       ("Enter__17GCSHIP_DeathState", 0x3C030000)):
        if name in symbols:
            site = symbols[name]
            original = image.read(site, 8)
            if image.word(site) != 0x27BDFFF0 or image.word(site + 4) & 0xFFFF0000 != high:
                raise RuntimeError(f"Native death entry changed: {name}")
            entries.append((site, original, True))
    if render is None and not entries:
        return None
    flag = allocate(packed([0]))
    binding = _text(plan, render, flag) if render is not None else None
    token = binding[0] + 8 if binding else entries[0][0] + 8
    for site, original, player_death in entries:
        if player_death:
            # A restart can follow a mission failure. Never replace that more
            # specific reason with an ordinary death (site + 4).
            asm = m.Assembler(*m.li32(m.T0, flag), m.lw(m.T1, 0, m.T0))
            asm.branch(m.bne(m.T1, m.ZERO, 0), "resume")
            asm.emit(*m.li32(m.T1, token - 4), m.sw(m.T1, 0, m.T0))
            asm.label("resume")
            code = asm.code()
        else:
            code = packed([*m.li32(m.T1, token), m.lui(m.T0, m.hi(flag)),
                           m.sw(m.T1, m.lo(flag), m.T0)])
        # Two-instruction entries carry on after the hook; the Arena one returns itself.
        code += resume(original, site) if len(original) == 8 else original
        entry = allocate(code)
        replacement = packed([jump(entry), m.NOP])
        plan.patches.append(Patch(site, original[:8], replacement))
        if binding is None:
            binding = site, replacement, entry, code
    # Checkpoint retries can reuse the module and its latch. Clear both kinds
    # of failure when Clank resets, after the failure screen has finished.
    reset = plan.symbols.get("CLANK_Reset__FP6PLAYER")
    if reset is not None:
        original = packed([m.addiu(m.SP, m.SP, -0xD0), m.addiu(m.V1, m.ZERO, -2)])
        if plan.image.read(reset, 8) != original:
            raise RuntimeError("Native Clank reset entry changed")
        clear = packed([m.lui(m.V1, m.hi(flag)), m.sw(m.ZERO, m.lo(flag), m.V1)])
        entry = allocate(clear + resume(original, reset))
        plan.patches.append(Patch(reset, original, packed([jump(entry), m.NOP])))

    _challenge_failures(plan, flag, token)
    _vehicle(plan, flag, token)
    site, replacement, entry, code = binding
    return MissionFailureLayout(site=Code.span(site, len(replacement)), code=Code.span(entry, len(code)),
                                flag=Address(flag))
