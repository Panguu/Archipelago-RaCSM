from dataclasses import dataclass

from .clank_gadgets import SACClankGadgets, SACClankWeapons
from .equipment import WEAPONS_BY_PROGRESSIVE
from .planets import SACCases
from .weapons import SACRatchetWeapons


@dataclass(frozen=True, kw_only=True)
class AgencyVendor:
    case: str
    stock_requires: tuple[str, ...] = ()
    open_requires: tuple[str, ...] = ()


AGENCY_VENDORS: tuple[AgencyVendor, ...] = (
    AgencyVendor(
        case=SACCases.BOLTAIRE_MUSEUM,
        stock_requires=(SACClankGadgets.BLACK_OUT_PEN,),
    ),
    AgencyVendor(
        case=SACCases.MAX_SECURITY_CELLS,
        open_requires=(SACRatchetWeapons.RATCHETPDA,),
    ),
    AgencyVendor(
        case=SACCases.ASYANICA_ROOFTOPS,
    ),
    AgencyVendor(
        case=SACCases.COUNTESS_VILLA,
    ),
    AgencyVendor(
        case=SACCases.THE_MESS_HALL,
        open_requires=(SACRatchetWeapons.RATCHETPDA,),
    ),
    AgencyVendor(
        case=SACCases.AZCOTAL_ALLEY,
    ),
    AgencyVendor(
        case=SACCases.GONDOLA_ASCENT,
    ),
    AgencyVendor(
        case=SACCases.HIGH_ROLLERS_CASINO,
        stock_requires=(SACClankGadgets.HOLOMONOCLE, SACClankWeapons.CUFFLINK),
    ),
    AgencyVendor(
        case=SACCases.THE_EXERCISE_YARD,
        open_requires=(SACRatchetWeapons.RATCHETPDA,),
    ),
    AgencyVendor(
        case=SACCases.VENANTONIO_LABS,
    ),
    AgencyVendor(
        case=SACCases.GALACTIC_BOLT_RESERVE,
    ),
    AgencyVendor(
        case=SACCases.THE_SHOWERS,
        open_requires=(SACRatchetWeapons.RATCHETPDA,),
    ),
    AgencyVendor(
        case=SACCases.SPACESHIP_GRAVEYARD,
    ),
    AgencyVendor(
        case=SACCases.PRISON_BREAKOUT,
        open_requires=(SACRatchetWeapons.RATCHETPDA,),
    ),
    AgencyVendor(
        case=SACCases.UNDERWATER_BUNKER,
    ),
    AgencyVendor(
        case=SACCases.KLUNKS_LAIR,
    ),
)

AGENCY_VENDORS_BY_CASE: dict[str, AgencyVendor] = {vendor.case: vendor for vendor in AGENCY_VENDORS}


def vendor_unlocked_cases(owned_cases, received_names) -> frozenset[str]:
    """Owned cases whose stock is listed at an open vendor."""
    received = set(received_names)
    # Match World.collect: the first progressive weapon grants its base unlock.
    received.update({WEAPONS_BY_PROGRESSIVE[name].name for name in received if name in WEAPONS_BY_PROGRESSIVE})
    return frozenset(case for case in owned_cases
                     if case in AGENCY_VENDORS_BY_CASE
                     and received.issuperset(AGENCY_VENDORS_BY_CASE[case].stock_requires))
