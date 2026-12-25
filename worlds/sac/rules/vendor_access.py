from dataclasses import dataclass

from typing_extensions import override

from rule_builder.rules import CanReachRegion, False_, Has, HasAll, Or, Rule, TWorld
from worlds.sac.constants import AGENCY_VENDORS_BY_CASE, ALL_CASES, EQUIPMENT, Source
from worlds.sac.constants.options import InfobotsOptions

from .rule_helpers import HasEnemyAccess, has_progressive_planet, region_names

VENDOR_ONLY_ITEM_NAMES: frozenset[str] = frozenset(item.name for item in EQUIPMENT if item.source == Source.VENDOR)

VENDOR_REQUIREMENTS = {
    case.name: HasAll(*AGENCY_VENDORS_BY_CASE[case.name].stock_requires)
    if case.name in AGENCY_VENDORS_BY_CASE else False_()
    for case in ALL_CASES
}


@dataclass
class CaseOwnershipRule(Rule[TWorld], game="Secret Agent Clank"):
    """Whether the player owns the case, worked out the same way as the client does."""

    cases: str

    @override
    def _instantiate(self, world: TWorld) -> Rule.Resolved:
        rule = Has(self.cases)
        if world.options.infobots == InfobotsOptions.PROGRESSIVE_PLANET:
            rule = rule | has_progressive_planet(world, self.cases)
        return rule.resolve(world)


def _stock_rule(case):
    return CanReachRegion(case) & VENDOR_REQUIREMENTS.get(case, False_()) & CaseOwnershipRule(case)


@dataclass
class VendorCaseRule(Rule[TWorld], game="Secret Agent Clank"):
    """A case's stock is listed in every shop, so buying it needs that stock and any shop the player can open."""

    cases: str

    @override
    def _instantiate(self, world: TWorld) -> Rule.Resolved:
        regions = region_names(world)
        if self.cases not in regions:
            return False_().resolve(world)
        shops = [_stock_rule(case) & HasAll(*AGENCY_VENDORS_BY_CASE[case].open_requires)
                 for case, rule in VENDOR_REQUIREMENTS.items()
                 if case in regions and not isinstance(rule, False_)]
        # Buying anything needs bolts, so the player has to be able to reach enemies.
        return (_stock_rule(self.cases) & Or(*shops) & HasEnemyAccess()).resolve(world)
