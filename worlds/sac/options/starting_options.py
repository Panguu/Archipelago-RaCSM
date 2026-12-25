from Options import Range
from worlds.sac.constants.options import StartingWeaponsOptions, StartingGadgetsOptions, StartingBoltsOptions

class StartingWeapons(Range):
    """Number of random Ratchet weapons the player begins the game with."""
    display_name = "Starting Weapons"
    range_start = StartingWeaponsOptions.RANGE_START
    range_end = StartingWeaponsOptions.RANGE_END
    default = StartingWeaponsOptions.DEFAULT


class StartingGadgets(Range):
    """Number of random Clank spy gadgets the player begins the game with."""
    display_name = "Starting Gadgets"
    range_start = StartingGadgetsOptions.RANGE_START
    range_end = StartingGadgetsOptions.RANGE_END
    default = StartingGadgetsOptions.DEFAULT


class StartingBolts(Range):
    """Number of bolts the player begins the game with."""
    display_name = "Starting Bolts"
    range_start = StartingBoltsOptions.RANGE_START
    range_end = StartingBoltsOptions.RANGE_END
    default = StartingBoltsOptions.DEFAULT