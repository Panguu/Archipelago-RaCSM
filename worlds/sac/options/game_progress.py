from Options import Choice, OptionCounter, Toggle
from worlds.sac.constants.options import MissionsOptions, GoalOptions, InfobotsOptions

class Missions(Choice):
    """
    Mission completions being part of the locations.
    - Level Completion: includes only level completion missions for each level
    - All Missions: includes all missions as locations 
    """
    display_name = "Missions"
    option_level_completion = MissionsOptions.LEVEL_COMPLETION
    option_all_missions = MissionsOptions.ALL
    default = MissionsOptions.DEFAULT

class AllCutscenes(Toggle):
    """
    Include all cutscenes as locations in the game.
    """
    display_name = "All Cutscenes"

class KeycardsAndAlienCodes(Toggle):
    """
    Include keycards and alien codes as locations in the game.
    This will automatically be selected if keycard, alien codes or Challice goal is selected.
    """
    display_name = "Enable Keycards and Alien Codes"

class Infobots(Choice):
    """
    Infobots unlock case files in the game.
    - Case Files: each individual case file is unlocked through its corresponding Infobot.
    - Progressive Planet: Progressive Planets become unlock items, each case file is split into their respective planets.
    """
    display_name = "Infobots"
    option_case_files = InfobotsOptions.CASES
    option_progressive_planet = InfobotsOptions.PROGRESSIVE_PLANET
    default = InfobotsOptions.DEFAULT

class Operatives(OptionCounter):
    """
    Each Operative (Qwark, Gadgetbots, Ratchet, Special Missions) can be disabled and their infobots and locations wont be included in the randomizer.
    Setting a operative to 0 will remove it from the randomizer.
    """
    display_name = "Operatives"
    min = 0
    max = 1
    valid_keys = [
        "Qwark",
        "Gadgetbots",
        "Ratchet",
        "Special Missions"
    ]
    default = dict.fromkeys(valid_keys, 1)

class KeycardHunt(Toggle):
    """
    Shuffle Red, Blue and Yellow Keycards into the AP as items.
    You are required to find these keycards in order to open the door in the Treehouse.
    Treehouse access still requires collecting all Alien Codes.
    """
    display_name = "Keycard Hunt"

class Goal(Choice):
    """
    Determines what the player needs to complete to achieve their goal.
    - Defeat Klunk: Complete the showdown with Klunk in the Klunk's Lair case file.
    - Qwark Opera: Complete the Madam Butterqwark case file.
    - All Gadgetbots: Complete all Gadgetbot case files.
    - Ratchet Prison Escape: Complete all Ratchet case files.
    - These Are the Real Adventures of Captain Qwark: Complete all Qwark case files.
    - Alien Codes: Scan all 27 alien codes.
    - Chalice of Power: Obtain the Chalice of Power.
    - Any: Complete any one of the objectives above.
    - Pick and Mix: Complete every goal you select in Pick and Mix Goals.
    """
    display_name = "Goal"
    option_defeat_klunk = GoalOptions.DEFEAT_KLUNK
    option_qwark_opera = GoalOptions.QWARK_OPERA
    option_all_gadgetbots = GoalOptions.ALL_GADGETBOTS
    option_ratchet_prison_escape = GoalOptions.RATCHET_PRISON_ESCAPE
    option_these_are_the_real_adventures_of_captain_qwark = GoalOptions.THESE_ARE_THE_REAL_ADVENTURES_OF_CAPTAIN_QWARK
    option_alien_codes = GoalOptions.ALIEN_CODES
    option_chalice_of_power = GoalOptions.CHALICE_OF_POWER
    option_any = GoalOptions.ANY
    option_pick_and_mix = GoalOptions.PICK_AND_MIX
    default = GoalOptions.DEFAULT


class PickAndMixGoals(OptionCounter):
    """Add or remove victory conditions. All selected conditions must be completed.
    At least one must be selected when Goal is Pick and Mix.
    The valid options are: defeat_klunk, qwark_opera, all_gadgetbots, ratchet_prison_escape,
    these_are_the_real_adventures_of_captain_qwark, alien_codes, chalice_of_power
    """
    display_name = "Pick and Mix Goals"
    valid_keys = {"defeat_klunk", "qwark_opera", "all_gadgetbots", "ratchet_prison_escape",
                  "these_are_the_real_adventures_of_captain_qwark", "alien_codes", "chalice_of_power"}
    default = dict.fromkeys(valid_keys, 1)


