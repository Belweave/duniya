#!/usr/bin/env python3
"""The figure of the grey room turns right about, at a walk and at a run, in eight phases of a stride each; and by a quarter.

Run from the repository root, with the room and its clips made (pkg/walk/tools/try.sh, clips.sh):  python3 pkg/anim/tools/turns.py [GAME]
GAME is another folder with the game half's sources. No window. About ten seconds. For each kind of turn, the mean of the eight and the worst:
how long no foot is down, how far a planted foot slides, how far the figure is from its capsule, how low its hips come. Exit 1 if in a turn
right about no foot is down for longer than in a stride of a run straight on, or a planted foot slides 1 cm/s or more in the mean, or the
body sinks.
"""
import concurrent.futures, math, os, re, subprocess, sys, tempfile

ROOT, HZ = os.getcwd(), 60
OUT = os.path.join(ROOT, "pkg/walk/out/turns")
GAME = os.path.abspath(sys.argv[1]) if len(sys.argv) > 1 else os.path.join(ROOT, "pkg/walk/game/src")
# The stick before and after, and the ticks before: a stride takes about 32.
KINDS = {"right about at a walk": ("0,-1", "", 90), "right about at a run": ("0,-1", " rt=1", 80), "a quarter at a walk": ("1,0", "", 90), "a quarter at a run": ("1,0", " rt=1", 70)}
# A person who brakes and turns bends the knees: the clip itself has its hips at 0.8 m.
LOW = 0.75

def walk(name, pad, scratch):
    open(f"{OUT}/{name}.pad", "w").write(pad)
    tc = re.search(r'toolchain: *"([^"]*)"', open("workspace.blood").read()).group(1)
    r = subprocess.run(["pkg/walk/out/walk", "root=" + ROOT, "out=" + os.path.dirname(OUT), "scratch=" + scratch, "toolchain=" + tc, "game=" + GAME, f"script={OUT}/{name}.pad", "name=turns/" + name, "from=-9,2.2,1.5708"], capture_output=True, text=True)
    if r.returncode: sys.exit(f"{name} did not run: {r.stdout[-400:]}{r.stderr[-400:]}")
    return [l.split() for l in open(f"{OUT}/{name}.fig")]

def flat(w, a, u, b): return math.hypot(float(w[a]) - float(u[b]), float(w[a + 2]) - float(u[b + 2]))
def longest(ts):
    n = most = 0
    for w in ts: n = 0 if int(w[27]) or int(w[34]) else n + 1; most = max(most, n)
    return most
def slide(ts):
    ways = []
    for a, b in zip(ts, ts[1:]):
        for heel, down in ((21, 27), (28, 34)):
            both = int(a[down]) & int(b[down])
            if both: at = heel + (3 if both & 2 else 0); ways.append(100 * HZ * flat(b, at, a, at))
    return sum(ways) / max(1, len(ways))

def main():
    os.makedirs(OUT, exist_ok=True)
    if not os.path.exists("pkg/walk/out/clips.anim"): sys.exit("NOT RUN: pkg/walk/tools/clips.sh makes the clips")
    bad = []
    with tempfile.TemporaryDirectory() as scratch, concurrent.futures.ThreadPoolExecutor(4) as pool:
        # The first makes the game's image and the others find it.
        on = longest(walk("on", "30\n220 left=0,1 rt=1\n30\n", scratch)[90:240])
        print(f"straight on at a run: no foot down for at most {on} ticks")
        runs = {(k, n): pool.submit(walk, f"{i}-{n}", f"30\n{t + 4 * n} left=0,1{rt}\n100 left={to}{rt}\n10\n", scratch) for i, (k, (to, rt, t)) in enumerate(KINDS.items()) for n in range(8)}
        for k, (to, rt, t) in KINDS.items():
            rows = []
            for n in range(8):
                ts = runs[(k, n)].result()[30 + t + 4 * n:][:80]
                rows.append((longest(ts), slide(ts), max(100 * flat(w, 1, w, 9) for w in ts), min(float(w[19]) - float(w[2]) for w in ts)))
            c = list(zip(*rows)); mean = lambda x: sum(x) / 8
            print(f"{k}: no foot down for {mean(c[0]):.1f} ticks, at most {max(c[0])}; slide {mean(c[1]):.2f} cm/s, at most {max(c[1]):.1f}; from the capsule {mean(c[2]):.0f} cm, at most {max(c[2]):.0f}; hips at least {min(c[3]):.2f} m up")
            if "about" in k and max(c[0]) > on: bad.append(f"{k}: floats")
            if mean(c[1]) >= 1: bad.append(f"{k}: slides")
            if min(c[3]) < LOW: bad.append(f"{k}: sinks")
    print("RED: " + "; ".join(bad) if bad else "GREEN: in every turn right about a foot is down as often as in a run straight on")
    return 1 if bad else 0

sys.exit(main())
