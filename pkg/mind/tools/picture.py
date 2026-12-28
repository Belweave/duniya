#!/usr/bin/env python3
"""Draws the gym from above: the mesh, two ways over it, and where the hunter and the player of the trial went.

  pkg/mind/tools/picture.py OUT.png        runs the trial's first 1,100 ticks (a release build) and draws them

It draws with nothing but Python's own library, so it shows what the numbers say and nothing of an engine's look. North, which is +z, is
up, and +x is to the right. The ramp's colour is its height.
"""
import math, os, struct, subprocess, sys, zlib

SIZE, HALF = 1500, 7.6          # dots on a side, and metres from the middle to an edge
SMOOTH = 2                      # so many dots each way make one
N = SIZE * SMOOTH
SCALE = N / (2 * HALF)
DOING = {"GoesHome": (120, 120, 130), "Stands": (120, 120, 130), "Wonders": (230, 170, 40), "Chases": (214, 40, 40), "Searches": (240, 130, 30), "LooksRound": (150, 60, 190)}
PLAYER = (40, 110, 220)

dots = bytearray(b"\x5a\x5c\x62" * (N * N))


def at(x, z):
    return (x + HALF) * SCALE, (HALF - z) * SCALE


def row(y, x0, x1, colour, part=1.0):
    a, b = max(int(math.ceil(x0 - 0.5)), 0), min(int(math.floor(x1 - 0.5)) + 1, N)
    if b <= a or not 0 <= y < N:
        return
    i = (y * N + a) * 3
    if part >= 1.0:
        dots[i:i + (b - a) * 3] = bytes(colour) * (b - a)
        return
    for k in range(i, i + (b - a) * 3):
        dots[k] = int(dots[k] + (colour[(k - i) % 3] - dots[k]) * part)


def fill(points, colour, part=1.0):
    """A polygon with no dent, its corners in dots."""
    ys = [p[1] for p in points]
    for y in range(max(int(min(ys)), 0), min(int(max(ys)) + 1, N)):
        cut = []
        for (ax, ay), (bx, by) in zip(points, points[1:] + points[:1]):
            if (ay <= y + 0.5) != (by <= y + 0.5):
                cut.append(ax + (bx - ax) * (y + 0.5 - ay) / (by - ay))
        if len(cut) >= 2:
            row(y, min(cut), max(cut), colour, part)


def disc(x, z, metres, colour, part=1.0):
    cx, cy = at(x, z)
    r = metres * SCALE
    for y in range(int(cy - r), int(cy + r) + 1):
        d = r * r - (y + 0.5 - cy) ** 2
        if d > 0:
            row(y, cx - math.sqrt(d), cx + math.sqrt(d), colour, part)


def line(a, b, metres, colour):
    (ax, ay), (bx, by) = at(*a), at(*b)
    l = math.hypot(bx - ax, by - ay)
    if l < 1e-6:
        return
    w = metres * SCALE / 2
    nx, ny = (by - ay) / l * w, (ax - bx) / l * w
    fill([(ax + nx, ay + ny), (bx + nx, by + ny), (bx - nx, by - ny), (ax - nx, ay - ny)], colour)


def main(out):
    here = os.path.dirname(os.path.abspath(__file__))
    env = dict(os.environ, WAYS_PICTURE="1", BLOOD_NO_VERDICT_CACHE="1")
    p = subprocess.run(["blood", "test", "pkg/mind", "--release", "-k", "what a picture from above needs", "--show-output"], cwd=os.path.join(here, "..", "..", ".."), env=env, capture_output=True, text=True)
    said = [l.split() for l in (p.stdout + p.stderr).splitlines()]
    # The first line of a test's output may stand behind the word of its verdict.
    said = [l[l.index(w):] for l in said for w in ("piece", "way", "loose", "trail") if w in l[:3]]
    pieces, ways, loose, trail = ([l[1:] for l in said if l[0] == w] for w in ("piece", "way", "loose", "trail"))
    if not pieces or not trail:
        sys.exit("picture: the trial printed nothing:\n" + p.stdout[-2000:] + p.stderr[-2000:])

    def places(numbers):
        n = [float(x) for x in numbers]
        return [tuple(n[k:k + 3]) for k in range(0, len(n), 3)]

    # The floor between the walls; what no piece covers is where the walker's middle cannot be.
    fill([at(-7, -7), at(7, -7), at(7, 7), at(-7, 7)], (176, 172, 166))
    for q in map(places, pieces):
        high = sum(c[1] for c in q) / len(q)
        t = min(high / 1.2, 1.0)
        fill([at(c[0], c[2]) for c in q], tuple(int(a + (b - a) * t) for a, b in zip((226, 236, 222), (244, 206, 110))))
    for q in map(places, pieces):
        for a, b in zip(q, q[1:] + q[:1]):
            line((a[0], a[2]), (b[0], b[2]), 0.018, (128, 148, 128))
    # What can be pushed: small dots where it rolled, and itself where it lies at the end.
    end = max(int(l[4]) for l in loose)
    for l in loose:
        x, _y, z, r = map(float, l[:4])
        if int(l[4]) < end:
            disc(x, z, 0.05, (190, 90, 80) if r < 0.35 else (150, 104, 62))
        elif r < 0.35:
            disc(x, z, r, (190, 90, 80))
        else:
            fill([at(x - 0.3, z - 0.3), at(x + 0.3, z - 0.3), at(x + 0.3, z + 0.3), at(x - 0.3, z + 0.3)], (150, 104, 62))
    for w in map(places, ways):
        for a, b in zip(w, w[1:]):
            line((a[0], a[2]), (b[0], b[2]), 0.07, (20, 140, 90))
        for c in w:
            disc(c[0], c[2], 0.08, (10, 90, 60))
    last = None
    for l in trail:
        tick, doing = int(l[0]), l[1].split(".")[-1]
        hx, _hy, hz, yaw, px, _py, pz = map(float, l[2:9])
        if last and math.hypot(px - last[2], pz - last[3]) < 1.0:
            line((last[2], last[3]), (px, pz), 0.035, PLAYER)
        if last:
            line((last[0], last[1]), (hx, hz), 0.06, DOING[doing])
        if tick % 60 == 0:
            disc(hx, hz, 0.075, DOING[doing])
            line((hx, hz), (hx + 0.35 * math.sin(yaw), hz + 0.35 * math.cos(yaw)), 0.03, DOING[doing])
        last = (hx, hz, px, pz)
    first = trail[0]
    disc(float(first[2]), float(first[4]), 0.13, (20, 20, 20))

    rows = []
    for y in range(SIZE):
        line_ = bytearray(b"\0")
        a, b = y * 2 * N * 3, (y * 2 + 1) * N * 3
        p0, p1 = dots[a:a + N * 3], dots[b:b + N * 3]
        for x in range(0, N * 3, 6):
            for c in range(3):
                line_.append((p0[x + c] + p0[x + c + 3] + p1[x + c] + p1[x + c + 3]) >> 2)
        rows.append(bytes(line_))

    def chunk(kind, data):
        return struct.pack(">I", len(data)) + kind + data + struct.pack(">I", zlib.crc32(kind + data))

    png = b"\x89PNG\r\n\x1a\n" + chunk(b"IHDR", struct.pack(">IIBBBBB", SIZE, SIZE, 8, 2, 0, 0, 0)) + chunk(b"IDAT", zlib.compress(b"".join(rows), 6)) + chunk(b"IEND", b"")
    with open(out + ".new", "wb") as f:
        f.write(png)
    os.replace(out + ".new", out)
    print(f"picture: {len(pieces)} pieces, {len(ways)} ways, {len(trail)} ticks, in {out}")


if len(sys.argv) != 2:
    sys.exit(__doc__)
main(sys.argv[1])
