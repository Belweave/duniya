#!/usr/bin/env python3
"""Goes down the whole river by its inputs, from its head to the boathouse, saves the tape, and plays the tape twice, each time in a new world. Run it in the game's folder, with `duniya` on the path. No window, no sound; it drops what the
session `main` held. Exit: 0 the boat came home, touched no bank harder than a hand would, was never out of the water, and both tapes are the same.
  prove.py [SECONDS]    only so many seconds of it, and no tape: for a picture (`duniya look`) on the way
A new tape wants new hashes, with their reason: `tools/games.py --record ways --why "..."` in the engine's folder."""
import json, math, re, subprocess, sys
from pathlib import Path


def do(*a):
    r = subprocess.run(["duniya", *a, "--json"], capture_output=True, text=True)
    q = json.loads(r.stdout)
    if not q.get("ok"): sys.exit(f"RED: {' '.join(a)}: {q.get('error')}")
    return q["result"]


def state(): return {f["name"]: json.loads(f["value"]) for f in do("game-state")["fields"] if f["name"] in ("boat", "home", "lit", "time")}


def river():
    """The middle of the water, out of the course's own text."""
    text = Path("game/src/course.blood").read_text()
    n = [float(x) for x in re.search(r"line: kit\.Line \{ closed: false, places: kit\.points\(\[(.*?)\]\)", text, re.S)[1].replace("\n", " ").split(",")]
    return [(n[i], n[i + 1], n[i + 2]) for i in range(0, len(n), 3)]


def by_the_arm(line):
    """The same river, but round the other side of the island."""
    text = Path("game/src/course.blood").read_text(); arm = text[text.index("byways: ["):]
    n = [float(x) for x in re.search(r"places: kit\.points\(\[(.*?)\]\)", arm, re.S)[1].replace("\n", " ").split(",")]
    way = [(n[i], n[i + 1], n[i + 2]) for i in range(0, len(n), 3)]
    near = lambda p: min(range(len(line)), key=lambda i: math.dist((p[0], p[2]), (line[i][0], line[i][2])))
    return line[:near(way[0])] + way + line[near(way[-1]) + 1:]


def down(seconds, line=None):
    """As somebody steers who looks some twenty metres ahead: full on where it is straight, less before a bend."""
    line, at, told = line or river(), 5, {"hits": 0, "hardest": 0.0, "fast": 0.0, "off": 0.0}
    for k in range(int(seconds * 6)):
        s = state(); b = s["boat"]; p = b["at"]
        if s["home"] > 0: break
        while at + 1 < len(line) and math.dist((p["x"], p["z"]), (line[at + 1][0], line[at + 1][2])) < math.dist((p["x"], p["z"]), (line[at][0], line[at][2])): at += 1
        pace = math.hypot(b["goes"]["x"], b["goes"]["z"])
        t = line[min(at + 5 + int(pace * 0.45), len(line) - 1)]
        off = (math.degrees(math.atan2(t[0] - p["x"], t[2] - p["z"])) - b["way"] + 180) % 360 - 180
        told["hits"] += b["hit"] > 0.9; told["hardest"] = max(told["hardest"], b["hit"]); told["fast"] = max(told["fast"], pace); told["off"] = max(told["off"], abs(p["y"] - line[at][1]))
        do("step", "10", "--push", f"go={max(-1, min(1, -off / 22)):.2f},{1.0 if abs(off) < 25 else 0.35}")
    return state(), told


def told(s): return f"{math.hypot(s['boat']['goes']['x'], s['boat']['goes']['z']):.1f} m/s"


def alone():
    """Two things that make it a river: with no hand on it the boat is carried off, and nobody gets it onto the land."""
    do("load", "--replace"); do("step", "600"); s = state()
    line, b = river(), s["boat"]["at"]
    near = min(range(len(line)), key=lambda i: math.dist((b["x"], b["z"]), (line[i][0], line[i][2])))
    if near < 8: sys.exit(f"RED: the current carries nothing: after ten seconds it lies at place {near}, and it began at 5")
    print(f"with no hand on it: {(near - 5) * 2.4:.0f} m in ten seconds, now {told(s)}")
    half = [float(x) for x in re.search(r"half: \[([^\]]*)\]", Path("game/src/course.blood").read_text().split("line: kit.Line")[1])[1].replace("\n", " ").split(",") if x.strip()]
    for way in (1, -1):
        do("load", "--replace"); worst = -99.0
        for _ in range(40):
            do("step", "15", "--push", f"go={way},1"); b = state()["boat"]["at"]
            worst = max(worst, min(math.dist((b["x"], b["z"]), (p[0], p[2])) - h for p, h in zip(line, half)))
        if worst > 0: sys.exit(f"RED: with full gas and the rudder hard over it is {worst:.2f} m up the bank")
        print(f"full gas and hard over to the {'right' if way > 0 else 'left'} for ten seconds: never nearer than {-worst:.2f} m to dry land")


if __name__ == "__main__":
    short = len(sys.argv) > 1
    if not short: alone()
    do("load", "--replace")
    s, how = down(float(sys.argv[1]) if short else 240)
    print(f"{s['time']:.1f} s, {bin(s['lit']).count('1')} lanterns, up to {how['fast']:.1f} m/s; the bank: {how['hits']} hard touches, the hardest {how['hardest'] * 10:.1f} m/s; never more than {how['off']:.2f} m from where the water lies")
    if short: sys.exit(0)
    if not s["home"] > 0: sys.exit("RED: it did not come home")
    if how["hits"] or how["off"] > 1.0: sys.exit("RED: it hit the bank hard, or was out of the water")
    do("load", "--replace"); s2, how2 = down(240, by_the_arm(river()))
    print(f"round the island by the side arm: {s2['time']:.1f} s, {bin(s2['lit']).count('1')} lanterns, {how2['hits']} hard touches, never more than {how2['off']:.2f} m from where the water lies")
    if not s2["home"] > 0 or s2["lit"] >> 13 & 3 == 0 or how2["off"] > 1.0: sys.exit("RED: nobody comes through the side arm")
    do("load", "--replace"); s, how = down(240)
    do("step", "120"); do("tape-save", "tapes/whole-game.tape")
    ends = []
    for n in ("one", "two"):
        subprocess.run(["duniya", "session-new", n], capture_output=True)
        r = do("tape-run", "tapes/whole-game.tape", "--session", n, "--replace")
        ends.append((r.get("to_tick"), r.get("hash"), r.get("same_as_saved")))
    print(*ends, sep="\n")
    sys.exit(0 if ends[0] == ends[1] and ends[0][2] else "RED: the tape does not play the same")
