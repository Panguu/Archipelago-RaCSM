from typing import ClassVar

from BaseClasses import Tutorial
from worlds.AutoWorld import WebWorld
from worlds.sac.options import sac_option_groups


class SACWeb(WebWorld):
    theme = "ocean"
    tutorials: ClassVar[list[Tutorial]] = [
        Tutorial(
            "Multiworld Setup Guide",
            "A guide to setting up Secret Agent Clank for Archipelago.",
            "English",
            "setup_en.md",
            "setup/en",
            ["Pangu"],
        )
    ]
    option_groups = sac_option_groups
