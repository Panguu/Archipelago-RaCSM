
from Options import Choice, Range, Toggle
from worlds.sac.constants.options import RingLinkOptions, RingLinkBaseMultiplierOptions, DeathLinkAmnestyOptions


class DeathLink(Toggle):
    """
    Option to enable or disable DeathLink in the game.
    - Off: disables DeathLink.
    - On: enables DeathLink.
    """
    display_name = "DeathLink"

class DeathLinkAmnesty(Range):
    """
    Number of deaths allowed before a DeathLink is sent out.
    """
    display_name = "DeathLink Amnesty"
    range_start = DeathLinkAmnestyOptions.RANGE_START
    range_end = DeathLinkAmnestyOptions.RANGE_END
    default = DeathLinkAmnestyOptions.DEFAULT

class RingLink(Choice):
    """
    Enable of Disable Ringlink with other games.
    - On: enables Ringlink for collecting and spending bolts in game.
    - Items: enables Ringlink for collecting bolts and recieving bolt packs in game.
    - Items And Traps: enables Ringlink for collecting bolts, receiving bolt packs, and losing bolts due to agency debt traps.
    - Off: disables RingLink
    """
    display_name = "RingLink"
    option_on = RingLinkOptions.ON
    option_items = RingLinkOptions.ITEMS
    option_items_and_traps = RingLinkOptions.ITEMS_AND_TRAPS
    option_off = RingLinkOptions.OFF
    default = RingLinkOptions.DEFAULT

class RingLinkBaseMultiplier(Range):
    """
    Base multiplier for RingLink behavior.
    Clank gains a lot of bolts in this game the default multiplier is 1000 bolts per ring collected. 
    The calculation for this multiplier is base X bolt multiplier X challenge mode
    This can be adjusted in the client during gameplay. 
    """
    display_name = "RingLink Base Multiplier"
    range_start = RingLinkBaseMultiplierOptions.RANGE_START
    range_end = RingLinkBaseMultiplierOptions.RANGE_END
    default = RingLinkBaseMultiplierOptions.DEFAULT

class TrapLink(Toggle):
    """
    Share traps with other players, check the docs for what traps are mapped to eachother, cause chaos with other trap link players
    """
    display_name = "TrapLink"