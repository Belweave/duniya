#!/usr/bin/env python3
"""Draws a level of the trial of ways from above: where one fits, and where everybody went.

  pkg/stage/tools/ways.py LEVEL OUT.png [--way N]      plays that level of pkg/stage/src/trial_tests.blood (a release build) and draws all its ways, or one
  pkg/stage/tools/ways.py --said FILE OUT.png [--way N]     draws what such a run has printed (WAYS_LEVEL=.. blood test --release pkg/stage -k "trial of ways" --show-output)

Dark is where nobody fits, grey where it is tight, light where there is room. The first one's trail is blue and the second's orange, from thin to thick as time goes; a red ring grows
where somebody stands on: a second a dot. A green ring is where they were sent. With nothing but Python's own library. North, +z, is up, and +x to the right."""
import math, os, re, struct, subprocess, sys, zlib
from pathlib import Path

ROOT = Path(__file__).resolve().parents[3]
CELL, SIDE = 12, 71                 # dots for 20 cm, and how many of those across
N = CELL * SIDE
SCALE = CELL / 0.2


def main(a):
    way = int(a[a.index("--way") + 1]) if "--way" in a else None
    if a[0] == "--said": said, out = Path(a[1]).read_text(), a[2]
    else:
        env = dict(os.environ, WAYS_LEVEL=a[0], BLOOD_NO_VERDICT_CACHE="1", PATH=f"{Path.home()}/.blood/bin{os.pathsep}{os.environ['PATH']}")
        p = subprocess.run(["blood", "test", "--release", "pkg/stage", "-k", "trial of ways", "--timeout=300", "--show-output"], cwd=ROOT, env=env, capture_output=True, text=True)
        said, out = p.stdout + p.stderr, a[1]
    rows = re.findall(r"([#.,x]{71})$", said, re.M)[:SIDE]
    if len(rows) != SIDE: sys.exit("ways.py: the run printed no map:\n" + said[-1500:])
    dots = bytearray(N * N * 3)
    def put(x, y, c):
        if 0 <= x < N and 0 <= y < N: i = (y * N + x) * 3; dots[i:i + 3] = bytes(c)
    shade = {"#": (58, 60, 68), ",": (176, 178, 184), ".": (232, 232, 228), "x": (232, 200, 200)}
    for y in range(N):
        row = rows[y // CELL]
        dots[y * N * 3:(y + 1) * N * 3] = b"".join(bytes(shade[row[x // CELL]]) for x in range(N))
    at = lambda x, z: ((x + 7.0) * SCALE + CELL / 2, (7.0 - z) * SCALE + CELL / 2)
    def disc(x, z, r, c, inner=0.0):
        u, v = at(x, z)
        for y in range(int(v - r) - 1, int(v + r) + 2):
            for k in range(int(u - r) - 1, int(u + r) + 2):
                d = math.hypot(k + 0.5 - u, y + 0.5 - v)
                if inner <= d <= r: put(k, y, c)
    trail = {}
    for l in said.splitlines():
        w = l.split()
        if len(w) == 9 and w[1][:1] == "@" and (way is None or int(w[0]) == way): trail.setdefault(int(w[0]), []).append((int(w[1][1:]), float(w[2]), float(w[4]), float(w[5]), float(w[6])))
    for n, steps in trail.items():
        for who, c in ((1, (38, 98, 214)), (3, (226, 120, 24))):
            held, last = 0, None
            for k, s in enumerate(steps):
                x, z = s[who], s[who + 1]
                if abs(x) > 7.2 or abs(z) > 7.2: continue
                if last and math.hypot(x - last[0], z - last[1]) < 0.05: held += 6
                else: held = 0
                disc(x, z, 1.6 + 2.0 * k / len(steps), c)
                if held > 60 and held % 60 < 6: disc(x, z, min(6 + held / 30, 34), (206, 30, 40), min(6 + held / 30, 34) - 1.6)
                last = (x, z)
    for l in said.splitlines():
        w = l.split()
        if len(w) == 6 and w[1] == "goal" and (way is None or int(w[0]) == way):
            for x, z in ((float(w[2]), float(w[3])), (float(w[4]), float(w[5]))):
                if abs(x) < 7.2: disc(x, z, 11, (20, 150, 70), 8)
    raw = b"".join(b"\0" + bytes(dots[y * N * 3:(y + 1) * N * 3]) for y in range(N))
    chunk = lambda k, d: struct.pack(">I", len(d)) + k + d + struct.pack(">I", zlib.crc32(k + d))
    Path(out).write_bytes(b"\x89PNG\r\n\x1a\n" + chunk(b"IHDR", struct.pack(">IIBBBBB", N, N, 8, 2, 0, 0, 0)) + chunk(b"IDAT", zlib.compress(raw, 9)) + chunk(b"IEND", b""))
    print(f"{out}: {len(trail)} ways")


main(sys.argv[1:])
