from worlds.sac.constants import SKILL_POINT_FLAGS

from .base import EventFlagInventory


class SkillPointInventory(EventFlagInventory):
    flags = SKILL_POINT_FLAGS
