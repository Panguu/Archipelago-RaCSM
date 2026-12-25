from dataclasses import dataclass


@dataclass(frozen=True)
class SACCheats:
    BIG_HEADED_CLANK = "Big Headed Clank"
    BIG_HEADED_RATCHET = "Big Headed Ratchet"
    MIRRORED_LEVELS = "Mirrored Levels"
    WEAPON_SWITCHING = "Weapon Switching"
    BIG_HEADED_ENEMIES = "Big Headed Enemies"
    SUPER_BLOOM = "Super Bloom"
    OLD_TIMEY = "Old Timey"
    EXPAT_EXCHANGE = "Expat Exchange"
    BOLT_CONFUSION = "Bolt Confusion"
    PUMPKIN_HEADS = "Pumpkin Heads"
    SNOWMAN_HEADS = "Snowman Heads"
    KAPOW = "Kapow"
    RATCHET_PACK = "Ratchet Pack"

@dataclass(frozen=True)
class SACTraps:
    WEAPON_SWITCHING = "Weapon Switching Trap"
    MIRRORED_LEVELS = "Mirrored Levels Trap"
    BOLT_CONFUSION = "Bolt Confusion Trap"
    BIG_HEADED = "Big Headed Trap"
    AGENCY_DEBT = "Agency Debt Trap"
    ONE_HP = "One HP Trap"
    DAMAGE = "Damage Trap"
    OLD_TIMEY = "Old Timey Trap"
    KAPOW = "Kapow Trap"


DEFAULT_TRAP_DURATION = 30


@dataclass(frozen=True, kw_only=True)
class Trap:
    name: str
    link_name: str
    link_aliases: tuple[str, ...] = ()
    cheats: tuple[str, ...] = ()
    percent: int | None = None
    # Lasts for its trap duration like a cheat trap, but the client applies it every tick.
    held: bool = False

    @property
    def timed(self) -> bool:
        return bool(self.cheats) or self.held

TRAPS: tuple[Trap, ...] = (
    Trap(name=SACTraps.WEAPON_SWITCHING, link_name="Gadget Shuffle Trap",
         link_aliases=("Tool Swap Trap",), cheats=(SACCheats.WEAPON_SWITCHING,)),
    Trap(name=SACTraps.MIRRORED_LEVELS, link_name="Mirror Trap",
         link_aliases=("Flip Horizontal Trap", "Screen Flip Trap"), cheats=(SACCheats.MIRRORED_LEVELS,)),
    Trap(name=SACTraps.BOLT_CONFUSION, link_name="Confusion Trap",
         link_aliases=("Reverse Controls Trap",), cheats=(SACCheats.BOLT_CONFUSION,)),
    Trap(name=SACTraps.BIG_HEADED, link_name=SACTraps.BIG_HEADED,
         cheats=(SACCheats.BIG_HEADED_CLANK, SACCheats.BIG_HEADED_RATCHET)),
    Trap(name=SACTraps.AGENCY_DEBT, link_name="Market Crash Trap",
         link_aliases=("Player Money Trap", "Expensive Stocks"), percent=8),
    Trap(name=SACTraps.ONE_HP, link_name="One Hit KO", link_aliases=("One Hit Trap",), held=True),
    Trap(name=SACTraps.DAMAGE, link_name="Damage Trap", percent=25),
    Trap(name=SACTraps.OLD_TIMEY, link_name="Vintage Trap", link_aliases=("Grayscale Trap",),
         cheats=(SACCheats.OLD_TIMEY,)),
    Trap(name=SACTraps.KAPOW, link_name=SACTraps.KAPOW, cheats=(SACCheats.KAPOW,)),
)

TRAPS_BY_NAME: dict[str, Trap] = {trap.name: trap for trap in TRAPS}
TRAPS_BY_LINK_NAME: dict[str, Trap] = {
    name: trap for trap in TRAPS for name in (trap.name, trap.link_name, *trap.link_aliases)
}
