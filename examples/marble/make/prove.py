#!/usr/bin/env python3
"""Plays the whole game by its inputs, from the first tick to home, saves the tape, and plays the tape twice, each time in a new world. Run it in the game's folder, with
`duniya` on the path. It opens no window, makes no sound, and drops what the session `main` held. Exit: 0 it came home and both are the same.
A new tape wants new hashes, with their reason: `tools/games.py --record marble --why "..."` in the engine's folder."""
import json, math, subprocess, sys


def do(*a):
    r = subprocess.run(["duniya", *a, "--json"], capture_output=True, text=True)
    q = json.loads(r.stdout)
    if not q.get("ok"): sys.exit(f"RED: {' '.join(a)}: {q.get('error')}")
    return q["result"]


def ball():
    p = do("show", "marble"); a, b = p["position"], p["velocity"]
    return a["x"], a["y"], a["z"], b["x"], b["z"]


def lean(px, pz, vx, vz, x, z, soft=1.0, ticks=8, going=0.0):
    """One short lean of a hand towards a place that itself goes along z so fast."""
    ax, az = soft * 4.0 * (x - px) - 3.0 * vx, soft * 4.0 * (z - pz) - 3.0 * (vz - going)
    hard = math.hypot(ax, az)
    held = 0 if hard < 0.6 else min(ticks, max(1, round(ticks * hard / 8)))
    # Up on the stick is north-east, as the camera looks (`ROUND` in feel.blood).
    if held: way = math.radians(45) - math.atan2(ax, az); do("step", str(held), "--push", f"lean={math.sin(way):.3f},{math.cos(way):.3f}")
    if held < ticks: do("step", str(ticks - held))


def roll(x, z, near=0.35, slow=1.2, most=150, soft=1.0):
    """Leans on the marble as a hand would until it is there and slow enough."""
    for _ in range(most):
        px, py, pz, vx, vz = ball()
        if math.hypot(x - px, z - pz) < near and math.hypot(vx, vz) < slow:
            if "--tell" in sys.argv: print(f"at {px:.2f},{pz:.2f} for {x},{z}: {state()['has']} falls {state()['falls']}")
            return
        if py < -1: sys.exit(f"RED: it fell on the way to {x},{z}, at {px:.1f},{pz:.1f}")
        lean(px, pz, vx, vz, x, z, soft)
    sys.exit(f"RED: it never came to {x},{z}; it is at {ball()}")


def ride():
    """Holds the marble on the middle of the ferry while that goes over."""
    was = 7.4
    for _ in range(400):
        f = state()["ferry"]
        if f == 1: return
        z = 7.4 - 4.0 * f * f * (3 - 2 * f)
        px, py, pz, vx, vz = ball()
        if py < 0: sys.exit(f"RED: it fell off the ferry at {px:.1f},{pz:.1f}, which was at {z:.1f}")
        lean(px, pz, vx, vz, 13.0, z, ticks=4, going=(z - was) * 15)
        was = z
    sys.exit("RED: the ferry never went")


def state(): return {f["name"]: json.loads(f["value"]) for f in do("game-state")["fields"]}


def wait_until(what, most=100):
    for _ in range(most):
        if what(): return
        do("step", "10")
    sys.exit("RED: waited in vain")


do("load", "--replace"); do("step", "30")
# Over the plank and round the bar to the first light, and up the ramp.
roll(0, 2.4); roll(0, 8.9, slow=0.8); wait_until(lambda: 100 < state()["bar"] % 180 < 110); roll(3.0, 11.3, slow=2); roll(2.2, 14.3, slow=2); roll(0, 14.9)
roll(2.4, 13.9, slow=1); roll(3.2, 12.0, slow=1); roll(11.2, 12.0, near=0.8, slow=1.5)
# The ice: softly.
roll(12.6, 12.1, soft=0.6); roll(15.1, 13.0, soft=0.6)
# The ferry, when it is here; and off it on the other side.
roll(12.9, 11.6, soft=0.5, slow=0.6); roll(12.9, 9.6, soft=0.5, slow=0.5); wait_until(lambda: state()["ferry"] == 0)
roll(13.0, 7.4, slow=0.5); ride(); roll(13.0, 1.4, slow=1); roll(14.3, -2.8)
# Down, and home over the bridge that has come up.
roll(10.6, -1.0, slow=0.8); roll(2.0, -1.0, slow=1.5); roll(-2.2, 0, slow=0.8); wait_until(lambda: state()["bridge"] == 1); roll(-9.6, 0, slow=1.5); roll(-12, 0, near=0.6, slow=9)
do("step", "420")
s = state()
if not s["home"]: sys.exit("RED: it did not come home")
print(f"home after {do('status')['sessions'][0].get('tick')} ticks, and fell {s['falls']} times")
do("tape-save", "tapes/whole-game.tape")
ends = []
for n in ("one", "two"):
    subprocess.run(["duniya", "session-new", n], capture_output=True)
    r = do("tape-run", "tapes/whole-game.tape", "--session", n, "--replace")
    ends.append((r.get("to_tick"), r.get("hash"), r.get("same_as_saved")))
print(*ends, sep="\n")
sys.exit(0 if ends[0] == ends[1] and ends[0][2] else "RED: the tape does not play the same")
