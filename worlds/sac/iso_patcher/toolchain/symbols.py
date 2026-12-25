def require(symbols, *names: str) -> "int | tuple[int, ...]":
    """Resolve exports from `symbols` (anything with .get()); raise ValueError listing any that are missing."""
    values = tuple(symbols.get(name) for name in names)
    missing = [name for name, value in zip(names, values, strict=True) if value is None]
    if missing:
        raise ValueError(f"Required native export(s) missing: {', '.join(missing)}")
    return values[0] if len(names) == 1 else values


def forbid(symbols, *names: str) -> None:
    """Raise ValueError listing any of these exports that are present, for plans that need a module to lack them."""
    present = [name for name in names if symbols.get(name) is not None]
    if present:
        raise ValueError(f"Unexpected native export(s) present: {', '.join(present)}")
