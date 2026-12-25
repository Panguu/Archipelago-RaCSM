from dataclasses import dataclass

from typing_extensions import override

from rule_builder.rules import CanReachRegion, False_, Has, Or, Rule, TWorld
from worlds.sac.constants import CASES_BY_OPERATIVE, EQUIPMENT_BY_NAME, PROGRESSIVE_CHALLENGE_MODE, SACOperatives

from .rule_helpers import HasEnemyAccess, region_names


@dataclass
class WeaponLevelRule(Rule[TWorld], game="Secret Agent Clank"):
    weapon: str
    level: int

    @override
    def _instantiate(self, world: TWorld) -> Rule.Resolved:
        weapon = EQUIPMENT_BY_NAME[self.weapon]
        existing = region_names(world)
        reachable = [CanReachRegion(case.name) for case in CASES_BY_OPERATIVE[weapon.operative]
                     if case.name in existing]
        rule = Or(*reachable) if reachable else False_()
        if weapon.operative == SACOperatives.CLANK:
            rule = rule & HasEnemyAccess()
        rule = rule & (Has(weapon.progressive, self.level)
                       if world.options.progressive_weapons else Has(weapon.name))
        if world.options.progressive_challenge_mode and self.level > 4:
            rule = rule & Has(PROGRESSIVE_CHALLENGE_MODE)
        return rule.resolve(world)
