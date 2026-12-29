#!/usr/bin/env python3
"""Makes paper.png beside this file: a sheet of paper with a torn rim, by rule. Run it with other numbers for other paper."""
import math, random, struct, sys, zlib
from pathlib import Path

W, H, RIM = 512, 384, 14
rnd = random.Random(7)


def noise(cells):
    """Smooth unevenness from -1 to 1 with so many cells across, the same at both ends."""
    n = {}
    def at(x, y): return n.setdefault((x % cells, y % cells), rnd.uniform(-1, 1))
    def f(x, y):
        x, y = x * cells / W, y * cells / W
        i, j = math.floor(x), math.floor(y)
        u, v = x - i, y - j
        u, v = u * u * (3 - 2 * u), v * v * (3 - 2 * v)
        return (at(i, j) * (1 - u) + at(i + 1, j) * u) * (1 - v) + (at(i, j + 1) * (1 - u) + at(i + 1, j + 1) * u) * v
    return f


big, mid, fine, tear, small = noise(5), noise(17), noise(140), noise(26), noise(90)
rows = []
for y in range(H):
    row = bytearray([0])
    for x in range(W):
        off = min(x, y, W - 1 - x, H - 1 - y) - RIM * (0.45 + 0.35 * tear(x, y) + 0.2 * small(x, y))
        covers = max(0.0, min(1.0, off + 0.5))
        # The torn rim shows the white inside of the paper; folds and fibres are light and dark by a little.
        light = 0.93 + 0.022 * big(x, y) + 0.016 * mid(x, y) + 0.018 * fine(x, y)
        if off < 4.5: light = 1.0 - 0.03 * max(0.0, fine(x, y))
        for fold in (W * 0.5 + 3 * big(3, y),):
            d = x - fold
            if abs(d) < 5: light += 0.03 * (d / 5) * (1 - abs(d) / 5) * 2
        warm = (1.0, 0.972, 0.905) if off >= 4.5 else (1.0, 0.99, 0.97)
        row += bytes([min(255, max(0, round(255 * light * c))) for c in warm] + [round(255 * covers)])
    rows.append(bytes(row))


def part(kind, data): return struct.pack(">I", len(data)) + kind + data + struct.pack(">I", zlib.crc32(kind + data))


out = Path(sys.argv[1] if len(sys.argv) > 1 else Path(__file__).with_name("paper.png"))
out.write_bytes(b"\x89PNG\r\n\x1a\n" + part(b"IHDR", struct.pack(">IIBBBBB", W, H, 8, 6, 0, 0, 0)) + part(b"IDAT", zlib.compress(b"".join(rows), 9)) + part(b"IEND", b""))
