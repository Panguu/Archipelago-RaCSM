from .equipment import EQUIPMENT, WEAPONS, Source

PROGRESSIVE_CHALLENGE_MODE = "Progressive Challenge Mode"
CHALLENGE_VENDOR_LOCATIONS = frozenset({
    *(item.location for item in EQUIPMENT if item.source == Source.VENDOR and item.challenge_mode),
    *(mod.location for weapon in WEAPONS for mod in weapon.mods if mod.location and mod.challenge_mode),
    *(weapon.titan_location for weapon in WEAPONS if weapon.can_titan),
})
