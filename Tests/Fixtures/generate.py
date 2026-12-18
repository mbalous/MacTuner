#!/usr/bin/env python3
"""Generate tiny synthetic inputs for Samples/all_datatypes.xdf."""

from pathlib import Path
import struct
import sys


def main(output: Path) -> None:
    stock = bytearray(1024)
    struct.pack_into("<4H", stock, 0x10, 1000, 2500, 4000, 6000)
    stock[0x18:0x1C] = bytes((20, 40, 60, 80))
    struct.pack_into("<16H", stock, 0x20, *range(100, 420, 20))
    struct.pack_into("8b", stock, 0x60, -20, -10, 0, 10, 20, 30, 40, 50)
    struct.pack_into(">12H", stock, 0x80, *range(500, 1700, 100))
    struct.pack_into("<f", stock, 0xB0, 6500)
    stock[0xB4] = 140
    compare = stock.copy()
    compare[0x20] += 5  # inside a map
    compare[0x10] += 1  # inside a shared axis
    compare[0x3FF] = 1  # outside the definition
    (output / "stock.bin").write_bytes(stock)
    (output / "compare.bin").write_bytes(compare)


if __name__ == "__main__":
    main(Path(sys.argv[1]))
