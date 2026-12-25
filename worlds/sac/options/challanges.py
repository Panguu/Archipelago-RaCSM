from Options import Toggle, Range, Choice
from worlds.sac.constants.options import ProgressiveWeaponsOptions, ProgressiveWrenchOptions, NGPlusOptions

class TreehouseRatchetChallenges(Toggle):
    """Add five Ratchet challenge locations in High Impact Treehouse after all 27 Alien Codes.
    Requires Ratchet. These checks do not count toward Ratchet Prison Escape.
    """
    display_name = "Treehouse Ratchet Challenges"

class NgPlus(Range):
    """0 is the base game, 1 is challenge mode, and 2 is challenge mode level 2.
    With Progressive Challenge Mode enabled, this is the maximum obtainable level.
    Otherwise, this is the challenge-mode level used from the start.
    """
    display_name = "Max Challenge Mode"
    range_start = NGPlusOptions.RANGE_START
    range_end = NGPlusOptions.RANGE_END
    default = NGPlusOptions.DEFAULT


class ProgressiveChallengeMode(Toggle):
    """Start at challenge level 0 and add one Progressive Challenge Mode item per
    Max Challenge Mode level. Each received copy raises the level by one, up to
    that maximum. Off starts directly at Max Challenge Mode.
    """
    display_name = "Progressive Challenge Mode"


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
    default = ProgressiveWeaponsOptions.OFF

class ProgressiveWrench(Choice):
    """Shuffles Ratchet's wrench and its four mods into the pool. Requires Ratchet.

    - Off: the wrench works as normal.
    - All Progressive: 5 Progressive Wrench items. The first unlocks the wrench, each after it the next mod.
    - Start With Wrench: as All Progressive, but you start with the first copy.
    - Wrench As Item: the wrench and each mod are separate items, found in any order.

    Until the wrench is received, Ratchet can't use it.
    """
    display_name = "Progressive Wrench"
    option_off = ProgressiveWrenchOptions.OFF
    option_all_progressive = ProgressiveWrenchOptions.ALL_PROGRESSIVE
    option_start_with_wrench = ProgressiveWrenchOptions.START_WITH_WRENCH
    option_wrench_as_item = ProgressiveWrenchOptions.WRENCH_AS_ITEM
    default = ProgressiveWrenchOptions.OFF