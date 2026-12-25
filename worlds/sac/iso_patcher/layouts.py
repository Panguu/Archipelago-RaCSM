"""What the client needs to know about each patched module, handed from the ISO build to the RAM runtime.

Every `Address` is an offset from the module's base, both in these records and in sac-runtime.json.
`rebase` gives a copy with real addresses once the client knows where the module loaded.
"""
import dataclasses
import types
from dataclasses import dataclass
from typing import Any, NewType, Union, get_args, get_origin, get_type_hints

from worlds.sac.iso_patcher.toolchain.snr2 import write_relocation

Address = NewType("Address", int)

# Every module starts with a 128-byte SNR2 header.
HEADER_SIZE = 128
RELOCATION_KINDS = frozenset((1, 2, 4, 5, 6, 119))


@dataclass(frozen=True)
class Fixup:
    offset: int
    kind: int
    relative: bool
    addend: int


@dataclass(frozen=True)
class Code:
    """Code the build placed at `address`, which the client reads back to check the patch is in RAM.

    `data` is the code before relocation and `fixups` rewrite it for the base the module loaded at.
    """
    address: Address
    data: bytes
    fixups: tuple[Fixup, ...] = ()

    @classmethod
    def span(cls, address: int, size: int) -> "Code":
        """A placeholder for `size` bytes of code; the build fills in `data` and `fixups` after compiling."""
        return cls(Address(address), bytes(size))

    def relocated(self, base: int) -> bytes:
        data = bytearray(self.data)
        for fixup in self.fixups:
            write_relocation(data, fixup.offset, fixup.kind, fixup.addend + (base if fixup.relative else 0))
        return bytes(data)


@dataclass(frozen=True, kw_only=True)
class HudLayout:
    buffer: Address
    timer: Address
    cooldown: Address
    blink: Address
    window: Address
    left: Address
    right: Address
    screen: Address
    palette: Address
    opening: Address | None = None


@dataclass(frozen=True, kw_only=True)
class HooksLayout:
    marker_address: Address
    tables: dict[str, Address]
    locations: dict[str, dict[int, str]]
    entitlement_table: Address
    gadget_base: Address
    omni_address: Address | None


@dataclass(frozen=True, kw_only=True)
class WrenchLayout:
    ownership_address: Address
    power_address: Address


@dataclass(frozen=True, kw_only=True)
class MissionTravelLayout:
    completion_mailbox: Address


@dataclass(frozen=True, kw_only=True)
class SkinsLayout:
    config_address: Address
    actor_path: Address
    pointer_address: Address


@dataclass(frozen=True, kw_only=True)
class WeaponModsLayout:
    base: Address
    mod_list: Address
    table: Address | None


@dataclass(frozen=True, kw_only=True)
class ProgressionLayout:
    base: Address
    save_pointer_address: Address
    cap_address: Address | None
    pickup_challenge_address: Address | None
    config_address: Address


@dataclass(frozen=True, kw_only=True)
class VendorDescriptor:
    address: Address
    name: str
    unchecked: int


@dataclass(frozen=True, kw_only=True)
class VendorCatalogLayout:
    case_descriptors: tuple[VendorDescriptor, ...]
    location_descriptors: tuple[VendorDescriptor, ...]
    challenge_descriptors: frozenset[Address]


@dataclass(frozen=True, kw_only=True)
class PresentationLayout:
    mailbox: Address
    timer: Address


@dataclass(frozen=True, kw_only=True)
class MenusLayout:
    mailbox: Address


@dataclass(frozen=True, kw_only=True)
class ConnectionWarningLayout:
    heartbeat: Address
    code: Code


@dataclass(frozen=True, kw_only=True)
class KeycardHuntLayout:
    table: Address
    pointer_address: Address
    enable_address: Address
    code: Code


@dataclass(frozen=True, kw_only=True)
class MissionFailureLayout:
    site: Code
    code: Code
    flag: Address


@dataclass(frozen=True, kw_only=True)
class StealthLayout:
    case: str
    counter: Address
    site: Code
    code: Code


@dataclass(frozen=True, kw_only=True)
class DeathStatesLayout:
    """Where the operative's dying state is kept, at `offset` into the player.

    Ratchet keeps a state number; Clank a State object, trusted only if its vtable is in `states`,
    with `deaths` naming the vtables that mean a death.
    """
    kind: str
    offset: int
    deaths: dict[str, Address]
    states: frozenset[Address]


@dataclass(frozen=True, kw_only=True)
class NativeLayout:
    """Retail globals the client reads, decoded and checked from the module's code when the ISO is built."""
    global_flags_pointer: Address
    mission_list: Address
    pause_screen: Address
    case_menu_child: Address
    case_menu_parent: Address
    vendor_header: Address
    player_pointer: Address
    death_states: DeathStatesLayout | None
    cheat_root_pointer: Address
    switching_timer: Address
    nanotech_tables: dict[str, Address]
    nanotech_caps: dict[str, Address]
    max_health: Address


@dataclass(frozen=True, kw_only=True)
class FrontendLayout:
    size: int
    identity: bytes
    identity_address: Address
    config_address: Address


@dataclass(frozen=True, kw_only=True)
class LevelLayout:
    size: int
    identity: bytes
    identity_address: Address
    hooks: HooksLayout
    wrench: WrenchLayout | None
    mission_travel: MissionTravelLayout | None
    skins: SkinsLayout
    weapon_mods: WeaponModsLayout
    progression: ProgressionLayout
    menus: MenusLayout
    connection_warning: ConnectionWarningLayout
    keycard_hunt: KeycardHuntLayout | None
    mission_failure: MissionFailureLayout | None
    stealth: StealthLayout | None
    vendor_catalog: VendorCatalogLayout | None
    presentation: PresentationLayout | None
    native: NativeLayout
    hud: HudLayout | None = None

    @property
    def vendor(self) -> bool:
        return self.vendor_catalog is not None


@dataclass(frozen=True, kw_only=True)
class RuntimeBuild:
    abi: int
    build_id: str
    elf_crc: str
    source_sha256: str
    loader_routine: int
    frontend: FrontendLayout
    levels: dict[int, LevelLayout]


def _optional(hint) -> tuple[Any, bool]:
    if get_origin(hint) in (Union, types.UnionType):
        args = [arg for arg in get_args(hint) if arg is not type(None)]
        if len(args) == 1 and len(get_args(hint)) == 2:
            return args[0], True
        raise TypeError(f"Unsupported layout union: {hint}")
    return hint, False


def _walk(value, hint, *, address, code, dump):
    """Rebuild `value` as `hint` describes it, passing every Address and Code through the given functions.

    With dump=True the result is plain JSON data; otherwise it is the layout records again.
    """
    hint, optional = _optional(hint)
    if value is None:
        if not optional:
            raise ValueError(f"Missing {getattr(hint, '__name__', hint)} value")
        return None

    def walk(item, item_hint):
        return _walk(item, item_hint, address=address, code=code, dump=dump)

    if hint is Address:
        if type(value) is not int:
            raise ValueError(f"Expected an address, got {value!r}")
        return address(value)
    if hint is Code:
        return code(value)
    if dataclasses.is_dataclass(hint):
        hints = get_type_hints(hint)
        names = [field.name for field in dataclasses.fields(hint)]
        if dump or isinstance(value, hint):
            items = {name: walk(getattr(value, name), hints[name]) for name in names}
            return items if dump else hint(**items)
        if not isinstance(value, dict) or set(value) != set(names):
            raise ValueError(f"{hint.__name__} fields differ: expected {sorted(names)}, "
                             f"got {sorted(value) if isinstance(value, dict) else type(value).__name__}")
        return hint(**{name: walk(value[name], hints[name]) for name in names})
    origin, args = get_origin(hint), get_args(hint)
    if origin is tuple:
        items = [walk(item, args[0]) for item in value]
        return items if dump else tuple(items)
    if origin is frozenset:
        items = [walk(item, args[0]) for item in value]
        return sorted(items) if dump else frozenset(items)
    if origin is dict:
        key_hint, value_hint = args
        if dump:
            return {str(key): walk(item, value_hint) for key, item in value.items()}
        return {key_hint(key): walk(item, value_hint) for key, item in value.items()}
    if hint is bytes:
        return value.hex() if dump else (value if isinstance(value, bytes) else bytes.fromhex(value))
    if hint in (int, str, bool) and type(value) is hint:
        return value
    raise ValueError(f"Expected {hint.__name__}, got {value!r}")


def _same(value):
    return value


def _dump_code(code: Code):
    return {"address": code.address, "data": code.data.hex(),
            "fixups": [[fixup.offset, fixup.kind, fixup.relative, fixup.addend] for fixup in code.fixups]}


def _load_code(size):
    def load(value) -> Code:
        if not isinstance(value, dict) or set(value) != {"address", "data", "fixups"}:
            raise ValueError("Invalid code layout")
        code = Code(_check_address(size)(value["address"]), bytes.fromhex(value["data"]),
                    tuple(Fixup(*fixup) for fixup in value["fixups"]))
        if code.address + len(code.data) > size:
            raise ValueError("Code layout outside module")
        for fixup in code.fixups:
            if fixup.offset % 4 or not 0 <= fixup.offset <= len(code.data) - 4 or fixup.kind not in RELOCATION_KINDS:
                raise ValueError("Invalid code layout fixup")
        return code
    return load


def _check_address(size):
    def check(offset):
        if not HEADER_SIZE <= offset < size:
            raise ValueError(f"Layout address {offset:#x} outside module of size {size:#x}")
        return Address(offset)
    return check


def dump(build: RuntimeBuild) -> dict:
    return _walk(build, RuntimeBuild, address=_same, code=_dump_code, dump=True)


def load(data: dict) -> RuntimeBuild:
    """Read sac-runtime.json, refusing any missing, unknown or out-of-module field."""
    def module(record, layout_type):
        size = record.get("size") if isinstance(record, dict) else None
        if type(size) is not int or size <= HEADER_SIZE:
            raise ValueError(f"Invalid {layout_type.__name__} size")
        return _walk(record, layout_type, address=_check_address(size), code=_load_code(size), dump=False)

    levels = data.get("levels") if isinstance(data, dict) else None
    if not isinstance(levels, dict):
        raise ValueError("Runtime build has no level layouts")
    modules = {"frontend": module(data.get("frontend"), FrontendLayout),
               "levels": {key: module(record, LevelLayout) for key, record in levels.items()}}
    return _walk({**data, **modules}, RuntimeBuild, address=_same, code=_same, dump=False)


def map_layout(layout, *, address, code):
    """A copy of a module layout with every Address and Code passed through the given functions."""
    return _walk(layout, type(layout), address=address, code=code, dump=False)


def rebase(layout, base: int):
    """A copy of a module layout with every address at `base` and every Code relocated for it."""
    return map_layout(layout, address=lambda offset: Address(base + offset),
                      code=lambda value: Code(Address(base + value.address), value.relocated(base)))
