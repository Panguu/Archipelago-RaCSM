"""
Quality of Life options for the game.
This file is for a collection of quality of life options such as Omni-Key behaviour
Bolt, Weapon Exp, Nanotech multipliers etc.
"""

from Options import Choice, Range
from worlds.sac.constants.options import OmnikeyOptions, SendScoutedLocationsOptions, BoltMultiplierOptions, WeaponExpMultiplierOptions, NanotechMultiplierOptions

class OmniKey(Choice):
    """
    Options for Omni-Key behavior in the game.
    - OFF: Keeps the normal puzzles.
    - Location: adds a separate check for each individual Omni-Key puzzle.
    - Skip: automatically opens/completes the omni-key puzzles once clank owns the Omni-Key gadget.
    """
    display_name = "Omni-Key"
    option_off = OmnikeyOptions.OFF
    option_location = OmnikeyOptions.LOCATION
    option_skip = OmnikeyOptions.SKIP
    default = OmnikeyOptions.DEFAULT

class SendScoutedLocations(Choice):
    """
    Option to automatically send scouted locations.
    Vedors & Challanges are already shown in the game menus, this will send them out as hints for other players.
    - All: sends all scouted locations automatically.
    - Vendor: sends only scouted vendor locations automatically.
    - Challenge: sends only scouted challenge locations automatically.
    - Off: disables automatic sending of scouted locations, chose this if you dont want to help others.
    """
    display_name = "Send out Scouted Locations"
    option_all = SendScoutedLocationsOptions.ALL
    option_vendor = SendScoutedLocationsOptions.VENDOR
    option_challenge = SendScoutedLocationsOptions.CHALLENGE
    option_off = SendScoutedLocationsOptions.OFF
    default = SendScoutedLocationsOptions.DEFAULT

class BoltMultiplier(Range):
    """
    Multiplier for earned bolts. 
    """
    display_name = "Bolt Multiplier"
    range_start = BoltMultiplierOptions.RANGE_START
    range_end = BoltMultiplierOptions.RANGE_END
    default = BoltMultiplierOptions.DEFAULT

class WeaponExpMultiplier(Range):
    """
    Multiplier for earned weapon experience. 
    """
    display_name = "Weapon Experience Multiplier"
    range_start = WeaponExpMultiplierOptions.RANGE_START
    range_end = WeaponExpMultiplierOptions.RANGE_END
    default = WeaponExpMultiplierOptions.DEFAULT

class NanotechMultiplier(Range):
    """
    Multiplier for nanotech experience gain. 
    """
    display_name = "Nanotech Multiplier"
    range_start = NanotechMultiplierOptions.RANGE_START
    range_end = NanotechMultiplierOptions.RANGE_END
    default = NanotechMultiplierOptions.DEFAULT


