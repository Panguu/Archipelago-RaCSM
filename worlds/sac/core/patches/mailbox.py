def publish(pine, flag: int, value: int, blocks=()) -> None:
    """Write `blocks` behind a cleared `flag`, then set it to `value`, in the tick's one request.

    The ISO routines only draw a mailbox whose flag matches, so the game never shows a half-written entry.
    The TickBatch keeps one write per address, so only the final flag goes out, queued after the blocks.
    """
    pine.write_int32(flag, 0)
    for address, data in blocks:
        pine.write_bytes(address, data)
    pine.write_int32(flag, value)


def unpublish(pine, flag: int) -> None:
    pine.write_int32(flag, 0)
