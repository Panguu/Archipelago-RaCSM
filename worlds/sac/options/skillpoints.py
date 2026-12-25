from Options import Choice, OptionCounter, Range
from worlds.sac.constants.options import SkillPointsOptions, RandomSkillPointsOptions
from worlds.sac.constants.skillpoints import SKILL_POINTS_BY_NAME

class SkillPoints(Choice):
    """
    Include skill points as locations in the game.
    - Easy: includes only skill points that can be done by accident in most cases
    - Normal: includes skill points that require some effort but are generally achievable
    - Hard: includes skill points that are challenging or are completly unfair in this game
    - Pick & Mix: chose skill points you want to include as locations, requires adding them individually in Pick And Mix Option
    - Off: disables skill points as locations
    """
    display_name = "Skill Points"
    option_easy = SkillPointsOptions.EASY
    option_normal = SkillPointsOptions.NORMAL
    option_hard = SkillPointsOptions.HARD
    option_pick_and_mix = SkillPointsOptions.PICK_AND_MIX
    option_off = SkillPointsOptions.OFF
    default = SkillPointsOptions.DEFAULT

class PickAndMixSkillPoints(OptionCounter):
    """
    Select skill points to include using their in-game name
    Set skill points to 1 to enable and 0 to disable them as locations
    """
    display_name = "Pick And Mix Skill Points"
    min = 0
    max = 1
    valid_keys = list(SKILL_POINTS_BY_NAME)
    default= dict.fromkeys(valid_keys, 0)

class RandomSkillPoints(Range):
    """
    Include a random number of skill points as locations in the game
    This depends on the SkillPoints option selected above
    If value is 0 then all skill points will be included as locations
    """
    display_name = "Random Skill Points"
    range_start = RandomSkillPointsOptions.RANGE_START
    range_end = RandomSkillPointsOptions.RANGE_END
    default = RandomSkillPointsOptions.DEFAULT