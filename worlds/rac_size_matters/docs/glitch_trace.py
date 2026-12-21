"""Run from the world directory with PCSX2 PINE enabled and AP disconnected."""
import csv
import struct
import sys
import time
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path[:0] = [str(ROOT), str(ROOT / "core")]
import address_maps as maps
from pypine import Pine


def sample(pine):
    planet = pine.read_int8(maps.CURRENT_PLANET_ADDRESS)
    fields = maps.WEAPON_CYCLER_ADDRS_BY_PLANET.get(planet)
    if not fields or None in fields:
        return None
    pad = maps.PLANET_ADDRESSES[planet].controller_pause_select_v2
    ghost = getattr(maps, "GHOST_RATCHET_ADDRESSES", {}).get(planet)
    byte, word = Pine.DataSize.INT8, Pine.DataSize.INT32
    reads = [(byte, maps.CURRENT_PLANET_ADDRESS)] + [(word, addr) for addr in fields]
    if pad:
        reads.extend([(byte, pad), (byte, pad + 1)])
    if ghost:
        reads.extend((word, ghost.player_position + i) for i in (0, 4, 8))
    values = pine.batch_read(reads)
    if values[0] != planet:
        return None
    inputs = [hex(v) for v in values[5:7]] if pad else ["", ""]
    xyz = struct.unpack("<3f", struct.pack("<3I", *values[-3:])) if ghost else ("", "", "")
    return (*values[:5], *inputs, *xyz)


def main():
    pine = Pine()
    pine.connect()
    try:
        serial = pine.get_game_id()
        maps.select_game(serial)
        path = Path.cwd() / time.strftime(f"trace-{serial}-%Y%m%d-%H%M%S.csv")
        with path.open("x", newline="", encoding="utf8") as stream:
            print(f"Recording changes to {path}. Ctrl+C stops.")
            writer = csv.writer(stream)
            writer.writerow("ms planet applied state current stored dpad buttons x y z".split())
            start = time.perf_counter()
            last = None
            while True:
                row = sample(pine)
                if row and row != last:
                    ms = round((time.perf_counter() - start) * 1000, 2)
                    writer.writerow((ms, *row))
                    stream.flush()
                    if not last or last[:5] != row[:5]:
                        print(ms, "planet/applied/state/current/stored", *row[:5])
                last = row
                time.sleep(0.003)
    except KeyboardInterrupt:
        pass
    finally:
        pine.disconnect()


if __name__ == "__main__":
    main()
