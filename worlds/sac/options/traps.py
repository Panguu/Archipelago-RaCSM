from Options import Range, ItemDict, OptionCounter
from worlds.sac.constants.options import TrapChanceOptions, TrapWeightOptions, TrapDurationOptions

class TrapChance(Range):
    """Percent chance for each filler item (Bolts, Nanotech XP or Weapon XP) to be a trap instead."""
    display_name = "Trap Chance"
    range_start = TrapChanceOptions.RANGE_START
    range_end = TrapChanceOptions.RANGE_END
    default = TrapChanceOptions.DEFAULT


class TrapWeight(ItemDict):
    """Sets the relative weights of trap types in the filler pool."""
    display_name = "Trap Weight"
    min = TrapWeightOptions.MIN
    max = TrapWeightOptions.MAX
    valid_keys = TrapWeightOptions.VALID_KEYS
    default = TrapWeightOptions.DEFAULT


class TrapDuration(OptionCounter):
    """How many seconds each trap type stays active once triggered.
    One HP keeps the player on 1 HP for its duration; damage can still kill them.
    Gadgetron Debt and Damage are instant, so they have no duration.
    """
    display_name = "Trap Duration"
    min = TrapDurationOptions.MIN
    max = TrapDurationOptions.MAX
    valid_keys = TrapDurationOptions.VALID_KEYS
    default = TrapDurationOptions.DEFAULT