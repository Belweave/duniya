#!/usr/bin/env python3
"""Draws the grey room's icon: a corner of a grey room and the capsule that walks in it. Ours, drawn by this file alone.
icon.png is for 64 dots and more. icon-small.png is for 32 and 16, where tiles are mud: it has none, its floor is dark, its capsule
is wide, and every straight edge lies on a multiple of 64, which is a whole dot at both sizes.
Run it again only to change it; the pictures are committed. About ten seconds."""
import importlib.util, math, sys
from pathlib import Path

sys.dont_write_bytecode = True
here = Path(__file__).resolve().parent
spec = importlib.util.spec_from_file_location("ship", here.parents[1] / "ship/tools/ship.py")
ship = importlib.util.module_from_spec(spec); spec.loader.exec_module(ship)
N = 1024
# The square with round corners that macOS icons keep to: 824 dots of 1024, corners of 185.
HALF, ROUND = 412.0, 185.0
LINE = (96, 98, 104)


def edge(x, y, half, round):
    dx, dy = max(abs(x - 512) - (half - round), 0.0), max(abs(y - 512) - (half - round), 0.0)
    return min(max(round - math.hypot(dx, dy) + 0.5, 0.0), 1.0)


def pill(x, y, cx, top, low, r): return r - math.hypot(x - cx, y - min(max(y, top), low))


def dot(x, y):
    # Two walls meet at a line, and the floor runs from it to both sides.
    floor = 610 + abs(x - 600) * 0.34
    if y > floor:
        # Tiles, in true perspective: how far off this dot of the floor is (1 at the corner), then how far it is from each wall.
        off = 180 / (y - 430)
        across, near = (x - 600) * off, (1 - off) * 180 / 0.34
        u, v, depth = (near + across) / 118, (near - across) / 118, (y - 560) / 380
        c = [150 + 40 * depth] * 3 if min(u % 1, v % 1) > 0.045 else LINE
    else: c = [196 - 26 * (y / N)] * 3 if x < 600 else [168 - 26 * (y / N)] * 3
    if abs(y - floor) < 3 or (abs(x - 600) < 2.5 and y < floor): c = LINE
    # Its shadow on the floor, then the capsule, lit from the left.
    s = 1 - math.hypot((x - 500) / 150, (y - 806) / 42)
    if s > 0: c = [k * (1 - 0.55 * min(s * 2, 1)) for k in c]
    d = pill(x, y, 455, 420, 720, 98)
    if d > -0.5:
        lit = 0.62 + 0.38 * max(0.0, 1 - math.hypot((x - 415) / 150, (y - min(max(y, 400), 690)) / 150))
        body = [min(255, k * lit * 1.12) for k in (240, 128, 44)]
        k = min(d + 0.5, 1.0); c = [a * (1 - k) + b * k for a, b in zip(c, body)]
    return c


def small_dot(x, y):
    c = [104] * 3 if y > 704 else [206] * 3 if x < 704 else [158] * 3
    d = pill(x, y, 448, 320, 704, 128)
    if d > -0.5:
        k = min(d + 0.5, 1.0); c = [a * (1 - k) + b * k for a, b in zip(c, (255, 138, 44) if x < 448 else (228, 112, 30))]
    return c


def draw(name, dot, half, round_):
    rows = []
    for y in range(N):
        row = bytearray()
        for x in range(N):
            a = edge(x + 0.5, y + 0.5, half, round_)
            row += bytes([*(int(min(max(k, 0), 255)) for k in dot(x + 0.5, y + 0.5)), round(a * 255)]) if a > 0 else b"\0\0\0\0"
        rows.append(row)
    (here / name).write_bytes(ship.png_of(rows, N))


draw("icon.png", dot, HALF, ROUND)
draw("icon-small.png", small_dot, 448.0, 192.0)
