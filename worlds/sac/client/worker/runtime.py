import logging
import traceback

from worlds.sac.client.constants import DEFAULT_PINE_PORT, GAME_ID, GAME_NAME
from worlds.sac.client.other_ratchet_games import GAME_ID_TO_OTHER_RATCHET
from worlds.sac.client.vendor_scouts import VendorScouts
from worlds.sac.constants import CASE_ID_TO_CASE, GameState, ResidentLoader, SACOperatives
from worlds.sac.constants.options import GoalOptions, MissionsOptions
from worlds.sac.core import Core
from worlds.sac.core.patches.identity import WrongPatchedGame
from worlds.sac.iso_patcher.release import load_runtime_build
from worlds.sac.locations import LOCATION_NAME_TO_ID
from worlds.sac.pypine import Pine
from worlds.sac.vendor_logic import VendorLogic

from .batch import TickBatch
from .protocol import CONNECTION_COMMANDS, Command, Event, TickRequest, TickResult

PINE_HELP = ("Couldn't reach PCSX2. Check PINE is enabled in its global and game settings, "
             "and restart PCSX2 if you changed them.")


class GameRuntime:
    """Owns PINE and Core. Connection handling follows the RaC3 client's GameInterface."""

    def __init__(self, emit, *, permanent_build=None):
        self.emit = emit
        self.identity = None
        self.connected = False
        self.emulator_connected = False
        self.current_game: str | None = None
        self.connect_error: str | None = None
        self.settled = False
        self.allowed: set[str] = set()
        self.data: dict = {}
        self.checked: set[str] = set()
        self.received: list[str] = []
        self.pine = TickBatch(Pine())
        self.pine_port = DEFAULT_PINE_PORT
        self.permanent_build = load_runtime_build() if permanent_build is None else permanent_build
        self._handlers = {
            Command.CONFIGURE: self._configure,
            Command.TICK: self._tick,
            Command.UPDATE_SETTINGS: self._update_settings,
            Command.AP_DISCONNECTED: self._ap_disconnected,
            Command.LOAD_BOLTS: self._load_bolts,
            Command.RESET_TRAPS: self._reset_traps,
            Command.SAC_INFO: self._sac_info,
        }
        self._make_core()

    def _make_core(self):
        self.core = Core(self.pine, log=lambda message: self.event(Event.LOG, message),
                         debug=lambda message: self.event(Event.DEBUG, message), build=self.permanent_build)
        self.scouts = VendorScouts(LOCATION_NAME_TO_ID)
        self.core.vendor_rewards.scouts = self.scouts
        self.core.wire(
            send_location=self.location,
            send_deathlink=lambda cause: self.event(Event.DEATH, {"cause": cause, "planet": self._planet_name(),
                                                                 "operative": self._operative_name()}),
            death_amnesty=lambda: self.data["death_link_amnesty"],
            death_link_enabled=lambda: bool(self.data["death_link"]),
            on_goal=lambda: self.event(Event.GOAL, None),
            missions_all=lambda: self.data["missions"] == MissionsOptions.ALL,
            on_bolt_state_changed=lambda delivered, pending: self.event(Event.BOLTS, (delivered, pending)),
        )

    def event(self, kind: Event, value):
        self.emit(kind, value, self.identity)

    def _planet_name(self):
        case = CASE_ID_TO_CASE.get(self.core.module)
        return case.planet if case else None

    def _operative_name(self):
        """Who died: the character whose death state was read, else the case's operative."""
        layout = self.core.layout
        if layout is not None and layout.native.death_states is not None:
            return layout.native.death_states.kind
        case = CASE_ID_TO_CASE.get(self.core.module)
        if case is None or case.operative == SACOperatives.SPECIAL_MISSIONS:
            return None
        return case.operative

    def location(self, name):
        if name in self.allowed:
            self.event(Event.LOCATION, name)
        return False

    def connect_to_game(self):
        """Connect to PCSX2, then check it is running the patched game. Failures set connect_error."""
        try:
            self.pine.connect()
        except Pine.ConnectionError:
            self.emulator_connected = False
            self.connect_error = PINE_HELP
            return
        except Pine.DuplicateConnectionError:
            self.emulator_connected = False
            self.connect_error = "Another connection to PCSX2's PINE slot is already open."
            return
        if not self.pine.is_connected():
            self.emulator_connected = False
            self.connect_error = PINE_HELP
            return
        if not self.emulator_connected:
            self.event(Event.LOG, "Connected to PCSX2 Emulator")
        self.emulator_connected = True
        self.current_game = None
        try:
            self.verify_game_version()
        except (RuntimeError, OSError) as error:
            self.connect_error = f"PCSX2 stopped responding ({error})."
            self.emulator_connected = False

    def disconnect_from_game(self):
        """Close Core while the patched game is still verified, then drop the PINE socket."""
        try:
            if self.connected:
                self.core.verify()
                self.core.close()
        except Exception:
            self.pine.discard()
            raise
        finally:
            self.pine.disconnect()
            self.connected = False
            self.settled = False
            self.core.ready = False
            self.current_game = None
            self.emulator_connected = False

    def verify_game_version(self) -> bool:
        """Whether PCSX2 is running Secret Agent Clank from this world's patched ISO."""
        try:
            game_id = self.pine.get_game_id()
        except OSError as error:
            self.connect_error = f"PCSX2 stopped responding ({error})."
            return False
        if not game_id.strip("\x00"):
            self.connect_error = f"PCSX2 is open, but {GAME_NAME} isn't running."
            return False
        if game_id != self.current_game:
            self.connected = False
            if game_id != GAME_ID:
                self.current_game = None
                running = GAME_ID_TO_OTHER_RATCHET.get(game_id, game_id)
                self.connect_error = f"PCSX2 is running {running}, not {GAME_NAME}."
                return False
            self.current_game = game_id
            self.event(Event.LOG, "Version Detected: US release")
        if not self.connected:
            try:
                self.core.verify()
            except WrongPatchedGame as error:
                self.connect_error = f"{error}. Boot the patched ISO from your .apsac file."
                return False
            self.event(Event.LOG, f"[SAC] Verified patched ISO {self.permanent_build.build_id}. "
                                  "Native patches are installed on disc.")
            self.connected = True
        return True

    def get_connection_state(self) -> bool:
        """Whether the patched game is connected. Never raises."""
        try:
            return self.pine.is_connected() and self.verify_game_version()
        except (RuntimeError, OSError):
            return False

    def _connection_command(self, command, payload):
        if command == Command.CONNECTION_STATE:
            return self.get_connection_state()
        if command == Command.CONNECT:
            if payload != self.pine_port:
                self.disconnect_from_game()
                self.pine.set_slot(payload)
                self.pine_port = payload
            self.connect_error = None
            self.connect_to_game()
            ready = self.get_connection_state()
            return ready, None if ready else self.connect_error
        self.disconnect_from_game()
        return None

    def _verify(self) -> None:
        """Check the patched game before touching memory; settled says whether gameplay can be changed."""
        self.settled = False
        if not self.connected:
            return
        try:
            self.core.verify()
        except Exception:
            self.core.runtime.close(disarm=False)
            self.pine.discard()
            self.core.ready = False
            self.pine.disconnect()
            self.connected = False
            raise
        self.settled = self.core.ready

    def dispatch(self, command, payload):
        if command in CONNECTION_COMMANDS:
            return self._connection_command(command, payload)
        self._verify()
        try:
            result = self._handlers[command](payload)
        except Exception:
            self.pine.discard()
            raise
        self.pine.flush()
        return result

    def _configure(self, payload):
        identity, data, allowed = payload
        if data["iso_patch_abi"] != self.permanent_build.abi:
            raise RuntimeError("This seed requires a different SAC ISO patch ABI; update the world and client.")
        changed = identity != self.identity
        if changed and self.identity is not None:
            self.disconnect_from_game()
            self._make_core()
        w = self.core
        self.identity, self.data, self.allowed = identity, dict(data), set(allowed)
        self.checked.clear()
        self.received.clear()
        if changed:
            w.notifications.queue.clear()
        w.stealth.configure(dict(data.get("stealth_cases", {})))
        w.bolt_rewards.enabled = False
        self.scouts.rewards.clear()
        w.ap_connected = True
        w.runtime.starting_case.configure(data)
        w.progression.configure(data)
        w.nanotech.configure(w.progression.nanotech_checks_enabled, w.progression.ratchet_nanotech_checks_enabled)
        w.omni_mode = data["omni_key_options"]
        w.ring_link.configure(data["ring_link"], data["bolt_multiplier"], data["ring_link_base_multiplier"])
        w.vendor_logic = VendorLogic(data["vendor_rules"])
        w.available_vendor_locations = frozenset()
        w.keycards.hunt.enabled = bool(data["keycard_hunt"])
        w.skins.configure(data)
        w.weapon_mods.configure({name for name, count in data["operatives"].items() if count},
                                w.progression.max_challenge_mode, data["weapon_mod_ids"])
        w.wrench.enabled = bool(data["progressive_wrench"])
        w.planet_cases = data.get("planet_cases")
        w.traps.durations.update(data["trap_duration"])
        w.goal = data["goal"]
        w.pick_and_mix_goals = (
            tuple(getattr(GoalOptions, name.upper()) for name, count in data["pick_and_mix_goal"].items() if count)
            if w.goal == GoalOptions.PICK_AND_MIX else None
        )
        w._goal_sent = False
        w.allowed_locations = frozenset(self.allowed)
        w.skill_points.allowed_locations = self.allowed
        w.ratchet_challenges.allowed_locations = self.allowed

    def _apply_inventory(self):
        self.core.apply_inventory(self.received)

    def _apply_effects(self, names) -> int:
        """How many of `names`, in order, applied; the rest wait for a later tick."""
        for applied, name in enumerate(names):
            if not self.core.activate_effect(name):
                return applied
        return len(names)

    def _tick(self, request: TickRequest) -> TickResult:
        if not self.connected:
            raise ConnectionError("PINE is not connected")
        w = self.core
        if request.checked:
            self.checked.update(request.checked)
            w.sync_from_ap(self.checked)
        del self.received[request.items_from:]
        self.received.extend(item.name for item in request.items)
        self._apply_inventory()
        for item in request.items:
            if item.notify:
                w.notifications.enqueue(item.name, item.sender, item.flags)
        for notice in request.sent_notices:
            w.notifications.enqueue_sent(*notice)
        for notice in request.hint_notices:
            w.notifications.enqueue_hint(*notice)
        for message in request.death_notices:
            w.notifications.enqueue_death_sent(message)
        if request.scouts is not None:
            self.scouts.rewards = request.scouts
        if request.menu_status is not None:
            hinted, reachable = request.menu_status
            w.menu_rewards.hinted = frozenset(hinted)
            w.menu_rewards.reachable = None if reachable is None else frozenset(reachable)

        w.tick()

        result = TickResult(
            case_id=w.module,
            vendor_active=w.vendor.active,
            vendor_locations=tuple(w.available_vendor_locations or ()),
            rings_out=w.ring_link.poll(w.bolt_balance()),
            settled=self.settled,
        )
        if not self.settled:
            return result
        for source, cause in request.deaths_in:
            w.notifications.enqueue_death(source, cause)
            w.receive_death()
        result.rings_in_applied = bool(request.rings_in) and w.receive_ring_link(request.rings_in)
        result.linked_traps_applied = self._apply_effects(request.linked_traps)
        result.effects_applied = self._apply_effects(request.effects)
        return result

    def _update_settings(self, settings: dict):
        self.data.update(settings)
        if "ring_link" in settings:
            self.core.ring_link.configure(self.data["ring_link"], self.data["bolt_multiplier"],
                                          self.data["ring_link_base_multiplier"])
        if "ring_link_base_multiplier" in settings:
            self.core.ring_link.set_base(settings["ring_link_base_multiplier"])
            return self.core.ring_link.base
        return None

    def _ap_disconnected(self, _):
        self.core.ap_connected = False

    def _load_bolts(self, state: dict):
        self.core.bolt_rewards.configure(**state)

    def _reset_traps(self, _):
        return self.settled and self.core.reset_traps()

    def _sac_info(self, _):
        w = self.core
        barrier = w.runtime.barrier
        loader = None
        if self.connected:
            addresses = (ResidentLoader.SIGNATURE_START, ResidentLoader.STATE, ResidentLoader.STATUS,
                         ResidentLoader.TARGET, ResidentLoader.HANDLE,
                         GameState.REQUESTED_MODULE, GameState.CURRENT_MODULE, GameState.STATE)
            loader = dict(zip(
                ("barrier_instruction", "state", "status", "target", "handle",
                 "requested_module", "current_module", "game_state"),
                (f"0x{value:08X}" for value in self.pine.batch_read_int32(list(addresses))), strict=True))
        return {"module": w.module, "ready": w.ready, "inventory_initialized": w._inventory_initialized,
                "loader": loader, "startup_barrier_attached": barrier.attached,
                "stealth_cases": len(w.stealth.cases),
                "owned_equipment": sorted(slot.name for slot, owned in w.entitlements().items() if owned),
                "missions": repr(w.missions)}


def worker_main(connection, runtime_factory=GameRuntime):
    """One blocking command at a time, with events interleaved in the reply stream."""
    runtime = None

    def emit(kind, value, identity=None):
        connection.send(("event", kind, value, identity))

    class ForwardLog(logging.Handler):
        def emit(self, record):
            emit(Event.LOG, self.format(record))

    handler = ForwardLog()
    logger = logging.getLogger("CommonClient")
    logger.addHandler(handler)
    logger.setLevel(logging.INFO)
    try:
        runtime = runtime_factory(emit)
        while True:
            command, payload = connection.recv()
            try:
                connection.send(("result", runtime.dispatch(command, payload)))
            except (OSError, WrongPatchedGame) as error:
                connection.send(("lost", str(error)))
            except Exception:
                connection.send(("error", traceback.format_exc()))
            if command == Command.SHUTDOWN:
                break
    except (EOFError, BrokenPipeError, OSError):
        pass
    finally:
        try:
            if runtime is not None:
                runtime.disconnect_from_game()
        finally:
            logger.removeHandler(handler)
            connection.close()
