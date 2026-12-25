import struct

from worlds.sac.pypine import Pine


class TickBatch:
    """Pine with writes held until flush(), as RaC3's write_batcher does, so a tick reaches PCSX2 as one batch write.

    Reads go to PCSX2 at once but see this tick's queued writes. Write through `pine` directly when the game
    itself must see a value before the next read.
    """

    def __init__(self, pine: Pine) -> None:
        self.pine = pine
        self.writes: dict[tuple[int, int], bytes] = {}

    def __getattr__(self, name):
        if name == "pine":
            raise AttributeError(name)
        return getattr(self.pine, name)

    def queue(self, size: int, address: int, data: bytes) -> None:
        # Re-queue at the end, so the batch keeps write order and a value published last stays last.
        self.writes.pop((address, size), None)
        self.writes[(address, size)] = data

    def _overlay(self, size: int, address: int, value: int) -> int:
        """`value`, read from PCSX2, with any bytes this tick has queued over it."""
        data = bytearray(value.to_bytes(size, "little"))
        for (start, length), chunk in self.writes.items():
            low, high = max(start, address), min(start + length, address + size)
            if low < high:
                data[low - address:high - address] = chunk[low - start:high - start]
        return int.from_bytes(data, "little")

    def batch_read(self, reads: list[tuple[int, int]]) -> list[int]:
        values = self.pine.batch_read(reads)
        if not self.writes:
            return values
        return [self._overlay(size, address, value) for (size, address), value in zip(reads, values, strict=True)]

    def batch_read_int8(self, addresses: list[int]) -> list[int]:
        return self.batch_read([(1, address) for address in addresses])

    def batch_read_int32(self, addresses: list[int]) -> list[int]:
        return self.batch_read([(4, address) for address in addresses])

    def read_int8(self, address: int) -> int:
        return self.batch_read([(1, address)])[0]

    def read_int32(self, address: int) -> int:
        return self.batch_read([(4, address)])[0]

    def read_blocks(self, spans: list[tuple[int, int]]) -> list[bytes]:
        """The bytes of every (address, length) span, in one request."""
        pieces = [Pine._chunks(address, length) for address, length in spans]
        values = iter(self.batch_read([chunk for chunks in pieces for chunk in chunks]))
        return [b"".join(next(values).to_bytes(size, "little") for size, _ in chunks) for chunks in pieces]

    def read_bytes(self, address: int, length: int) -> bytes:
        return self.read_blocks([(address, length)])[0]

    def write_int8(self, address: int, value: int) -> None:
        self.queue(1, address, Pine.to_bytes(value, 1))

    def write_int32(self, address: int, value: int) -> None:
        self.queue(4, address, Pine.to_bytes(value, 4))

    def write_float(self, address: int, value: float) -> None:
        self.queue(4, address, struct.pack("<f", value))

    def write_bytes(self, address: int, data: bytes) -> None:
        for size, chunk in Pine._chunks(address, len(data)):
            self.queue(size, chunk, data[chunk - address:chunk - address + size])

    def batch_write(self, writes: list[tuple[int, int, bytes]]) -> None:
        for size, address, data in writes:
            self.queue(size, address, data)

    def batch_write_int8(self, operations: list[tuple[int, int]]) -> None:
        for address, value in operations:
            self.write_int8(address, value)

    def batch_write_int32(self, operations: list[tuple[int, int]]) -> None:
        for address, value in operations:
            self.write_int32(address, value)

    def flush(self) -> None:
        writes, self.writes = self.writes, {}
        if writes:
            self.pine.batch_write([(size, address, data) for (address, size), data in writes.items()])

    def discard(self) -> None:
        self.writes.clear()

    def disconnect(self) -> None:
        try:
            self.flush()
        except (ConnectionError, OSError, RuntimeError):
            self.discard()
        finally:
            self.pine.disconnect()
