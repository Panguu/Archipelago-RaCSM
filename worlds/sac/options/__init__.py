
from worlds.sac.constants import SACOperatives

from .skins import *
from .additional_locations import *
from .challanges import *
from .starting_options import *
from .traps import *
from .game_links import *
from .qol_options import *
from .game_progress import *
from .skillpoints import *


from Options import OptionGroup, PerGameCommonOptions, StartInventoryPool
from worlds.sac.constants.options import GoalOptions, SkillPointsOptions
from dataclasses import dataclass

GOAL_OPERATIVES = {
    GoalOptions.QWARK_OPERA: "Qwark",
    GoalOptions.ALL_GADGETBOTS: "Gadgetbots",
    GoalOptions.RATCHET_PRISON_ESCAPE: "Ratchet",
    GoalOptions.THESE_ARE_THE_REAL_ADVENTURES_OF_CAPTAIN_QWARK: "Qwark",
}

@dataclass
class SecretAgentClankOptions(PerGameCommonOptions):
    # Skins for the main characters
    clank_skins: ClankSkin
    ratchet_skins: RatchetSkin
    qwark_skins: QwarkSkin

    # Additional locations
    progressive_weapons: ProgressiveWeapons
    weapon_level_checks: WeaponLevelChecks
    stealth_takedown_checks: StealthTakedownChecks
    clank_nanotech_checks: ClankNanotechChecks
    ratchet_nanotech_checks: RatchetNanotechChecks

    # challanges
    treehouse_ratchet_challenges: TreehouseRatchetChallenges
    ng_plus: NgPlus
    progressive_challenge_mode: ProgressiveChallengeMode
    progressive_weapons: ProgressiveWeapons
    progressive_wrench: ProgressiveWrench

    # game links
    death_link: DeathLink
    death_link_amnesty: DeathLinkAmnesty
    ring_link: RingLink
    ring_link_base_multiplier: RingLinkBaseMultiplier
    trap_link: TrapLink

    # game progress
    missions: Missions
    all_cutscenes: AllCutscenes
    keycards_and_alien_codes: KeycardsAndAlienCodes
    infobots: Infobots
    operatives: Operatives
    keycard_hunt: KeycardHunt 
    goal: Goal
    pick_and_mix_goal: PickAndMixGoals

    # QOL options
    omni_key_options: OmniKey
    send_scouted_locations: SendScoutedLocations
    bolt_multiplier: BoltMultiplier
    weapon_exp_multiplier: WeaponExpMultiplier
    nanotech_multiplier: NanotechMultiplier

    # skill points
    skill_points: SkillPoints
    pick_and_mix_skill_points: PickAndMixSkillPoints
    random_skill_points: RandomSkillPoints

    # starting options
    starting_weapons: StartingWeapons
    starting_gadgets: StartingGadgets
    starting_bolts: StartingBolts

    # traps
    trap_chance: TrapChance
    trap_weight: TrapWeight
    trap_duration: TrapDuration

    #start inventory from pool
    start_inventory_from_pool: StartInventoryPool


    # early enforcement checks
    # enforment is meant to catch option errors we can use them for either setting defaults or raising a warning during generation
    # this depends on the severity of the option or missing requirement.
    @property
    def enforce_keycard_checks(self) -> bool:
        if self.keycards_and_alien_codes or self.keycard_hunt:
            return False
        if self.goal == GoalOptions.CHALICE_OF_POWER:
            return True
        return self.goal == GoalOptions.PICK_AND_MIX and self.pick_and_mix_goal.value.get("chalice_of_power", 0) > 0

    @property
    def enforce_pick_and_mix_skillpoints_when_none(self) -> bool:
        if self.skill_points != SkillPointsOptions.PICK_AND_MIX:
            return False
        return not any(self.pick_and_mix_skill_points.value.values())

    @property
    def enforce_pick_and_mix_goal_when_none(self) -> bool:
        return self.goal == GoalOptions.PICK_AND_MIX and not any(self.pick_and_mix_goal.value.values())

    @property
    def selected_goals(self) -> set[int]:
        if self.goal != GoalOptions.PICK_AND_MIX:
            return {self.goal.value}
        return {Goal.options[name] for name, amount in self.pick_and_mix_goal.value.items() if amount}

    @property
    def enforce_goal_operatives(self) -> bool:
        disabled = {name for name, amount in self.operatives.value.items() if not amount}
        return any(GOAL_OPERATIVES.get(goal) in disabled for goal in self.selected_goals)
    
    @property
    def verify_ratchet_exists_for_treehouse_challenges(self) -> bool:
        return bool(self.treehouse_ratchet_challenges) and SACOperatives.RATCHET in self.operatives.value

SLOT_DATA_OPTIONS = [
    # skins
    "clank_skins",
    "ratchet_skins",
    "qwark_skins",

    # additional locations
    "progressive_weapons",
    "weapon_level_checks",
    "stealth_takedown_checks",
    "clank_nanotech_checks",
    "ratchet_nanotech_checks",

    # challanges
    "treehouse_ratchet_challenges",
    "ng_plus",
    "progressive_challenge_mode",
    "progressive_wrench",

    # game links
    "death_link",
    "death_link_amnesty",
    "ring_link",
    "ring_link_base_multiplier",
    "trap_link",

    # game progress
    "missions",
    "all_cutscenes",
    "keycards_and_alien_codes",
    "infobots",
    "operatives",
    "keycard_hunt",
    "goal",
    "pick_and_mix_goal",

    # QOL options
    "omni_key_options",
    "send_scouted_locations",
    "bolt_multiplier",
    "weapon_exp_multiplier",
    "nanotech_multiplier",

    # skill points
    "skill_points",
    "pick_and_mix_skill_points",
    "random_skill_points",

    # starting options
    "starting_weapons",
    "starting_gadgets",
    "starting_bolts",

    # traps
    "trap_chance",
    "trap_weight",
    "trap_duration",
]
    


sac_option_groups = [
    OptionGroup(
        "SAC Game Link Options",
        [
            DeathLink,
            DeathLinkAmnesty,
            RingLink,
            RingLinkBaseMultiplier,
            TrapLink,
        ],
    ),
    OptionGroup("SAC Goal Options", [Goal, PickAndMixGoals]),
    OptionGroup(
        "SAC Game Options",
        [
            Infobots,
            Operatives,
            NgPlus,
            ProgressiveChallengeMode,
            WeaponExpMultiplier,
            NanotechMultiplier,
            BoltMultiplier,
        ],
    ),
    OptionGroup(
        "SAC Item Options",
        [
            KeycardHunt,
            ProgressiveWeapons,
            ProgressiveWrench,
            StartingWeapons,
            StartingGadgets,
            StartingBolts,
            TrapChance,
            TrapWeight,
            TrapDuration,
        ],
    ),
    OptionGroup(
        "SAC Location Options",
        [
            OmniKey,
            Missions,
            AllCutscenes,
            SkillPoints,
            PickAndMixSkillPoints,
            RandomSkillPoints,
            WeaponLevelChecks,
            ClankNanotechChecks,
            RatchetNanotechChecks,
            StealthTakedownChecks,
            TreehouseRatchetChallenges,
            KeycardsAndAlienCodes,
            SendScoutedLocations,
        ],
    ),
    OptionGroup("SAC Cosmetic Options", [ClankSkin, RatchetSkin, QwarkSkin]),
]
