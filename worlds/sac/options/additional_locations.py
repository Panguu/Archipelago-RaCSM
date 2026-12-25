from Options import Toggle, Range, Choice
from worlds.sac.constants.options import ProgressiveWeaponsOptions, WeaponLevelChecksOptions, StealthTakedownChecksOptions, ClankNanotechChecksOptions, RatchetNanotechChecksOptions

class ProgressiveWeapons(Choice):
    """Off: weapons level through combat normally.
    Manual: the first copy unlocks a weapon; further copies raise its combat XP level cap.
    Automatic: each copy immediately grants the next level, with combat XP disabled.
    Only upgradeable weapons participate.
    """
    display_name = "Progressive Weapons"
    option_off = ProgressiveWeaponsOptions.OFF
    option_manual = ProgressiveWeaponsOptions.MANUAL
    option_automatic = ProgressiveWeaponsOptions.AUTOMATIC
    default = ProgressiveWeaponsOptions.DEFAULT


class WeaponLevelChecks(Choice):
    """Checks for reaching weapon levels: V4, V8, both, or every level from V2.
    V5-V8 require NG+. The RYNO stops at V4. Gadgets and Clank Fu moves are excluded.
    """
    display_name = "Weapon Level Checks"
    option_off = WeaponLevelChecksOptions.OFF
    option_level_4 = WeaponLevelChecksOptions.LEVEL_4
    option_level_8 = WeaponLevelChecksOptions.LEVEL_8
    option_level_4_and_8 = WeaponLevelChecksOptions.LEVEL_4_AND_8
    option_all = WeaponLevelChecksOptions.ALL
    default = WeaponLevelChecksOptions.DEFAULT


class StealthTakedownChecks(Range):
    """Successful Clank stealth takedown checks per case: takedowns 1 up to this
    number in every case that has stealth takedowns, capped at what the case offers.
    Takedowns add up across replays of a case. 0 turns them off.
    Progress is tracked while the AP client is connected.
    The locations included in this setting are:
    - Boltaire (Clank) - Boltaire Museum
    - Asyanica (Clank) - Asyanica Rooftops
    - Rionosis (Clank) - Azcotal Alley
    - The Paradis Des Tricheurs Casino (Clank) - High-Rollers Casino
    - Venantonio (Clank) - Venantonio Labs
    - Fort Sprocket (Clank) - Galactic Bolt Reserve
    - Spaceship Graveyard (Clank) - Spaceship Graveyard
    - Hydrano (Clank) - Underwater Bunker
    """
    display_name = "Stealth Takedown Checks"
    range_start = StealthTakedownChecksOptions.RANGE_START
    range_end = StealthTakedownChecksOptions.RANGE_END
    default = StealthTakedownChecksOptions.DEFAULT


class ClankNanotechChecks(Toggle):
    """Add a location for each Clank nanotech increase: 16-60 in NG, 16-85 in NG+.
    Other operatives never award these locations.
    """
    display_name = "Clank Nanotech Locations"

class RatchetNanotechChecks(Toggle):
    """Add a location for each Ratchet nanotech increase: 21-60 in NG, 21-90 in NG+.
    Requires Ratchet. Locations use his saved XP, once per level across all missions.
    """
    display_name = "Ratchet Nanotech Locations"
