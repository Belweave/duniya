#!/usr/bin/env python3
"""What is driven, sailed and flown (pkg/kit/src/drives, floats, flies, course, joints): `drives/` beside this is a proving ground, a game in which karts, a lorry with its trailer, boats, aeroplanes,
a helicopter, one on tracks and things held by joints each do what they are measured by. It is run for fifty seconds of its own, with no picture, no window and no sound. Then:

  - what each came to lies within its band: how fast it is at 50, how it brakes, how long a drift can be held, that nothing shakes or rolls over;
  - each is the same, to the last bit, as on every other kind of machine: `out/drives-<kind>.txt` is written, and held against the others' beside it.

  drives.py [--keep DIR] [--says]
    --keep DIR   the game stays there (else in a scratch folder that is removed when all held)
    --says       every number, also those within their bands

DUNIYA_BIN names a program that is built already; without it bin/duniya of this folder is taken.
The last line is GREEN or RED. Exit: 0 all held, 1 not, 2 it could not be begun."""
import json, os, shutil, subprocess, sys, tempfile
from pathlib import Path

ROOT = Path(__file__).resolve().parents[3]
PROGRAM = Path(os.environ.get("DUNIYA_BIN") or ROOT / "bin/duniya")
HERE, OUT = Path(__file__).resolve().parent / "drives/game/src", ROOT / "pkg/kit/out"
red = []
# What a kart did: the field, from, to, and what that is. A real kart for hire has 3 to 4.5 s to 50 and brakes from there in 10 to 18 m; the one for play is livelier.
KARTS = [
    ("hired", "parked", "shakes", 0.0, 0.002, "m/s at rest"), ("played", "parked", "shakes", 0.0, 0.002, "m/s at rest"),
    ("hired", "sprint", "t50", 3.0, 4.5, "s from 0 to 50 km/h"), ("played", "sprint", "t50", 1.3, 2.2, "s from 0 to 50 km/h"),
    ("hired", "sprint", "top", 20.0, 25.0, "m/s at the most"), ("played", "sprint", "top", 23.0, 28.0, "m/s at the most"),
    ("hired", "sprint", "brakes", 10.0, 18.0, "m from 50 km/h to a stand"), ("played", "sprint", "brakes", 4.0, 8.0, "m from 50 km/h to a stand"),
    ("hired", "circle", "circle", 1.8, 3.5, "m, its tightest circle"), ("played", "circle", "circle", 1.2, 3.0, "m, its tightest circle"),
    ("hired", "fast circle", "g", 0.8, 1.4, "g sideways at 43 km/h"), ("played", "fast circle", "g", 1.2, 2.0, "g sideways at 43 km/h"),
    ("hired", "fast circle", "slides", 0.0, 8.0, "degrees aslant with the wheel all the way over"), ("played", "fast circle", "slides", 0.0, 12.0, "degrees aslant with the wheel all the way over"),
    ("played", "drift", "held", 5.5, 6.1, "s that a drift was held, of six"), ("played", "drift", "slides", 20.0, 45.0, "degrees at the most in the drift"), ("played", "drift", "straight", 0.0, 4.0, "degrees aslant 1.5 s after it was let go"),
    ("hired", "kerb", "tips", 0.0, 0.03, "over a kerb of 8 cm: how far it leant"), ("played", "kerb", "tips", 0.0, 0.03, "over a kerb of 8 cm: how far it leant"), ("hired", "kerb", "high", 0.19, 0.40, "m high over it"), ("played", "kerb", "high", 0.19, 0.36, "m high over it"),
    ("hired", "half kerb", "tips", 0.0, 0.05, "with one side over a kerb: how far it leant"), ("played", "half kerb", "tips", 0.0, 0.05, "with one side over a kerb: how far it leant"),
    ("hired", "jump", "tips", 0.0, 0.15, "off a ramp at 54 km/h: how far it leant"), ("played", "jump", "tips", 0.0, 0.10, "off a ramp at 54 km/h: how far it leant"), ("played", "jump", "air", 0.4, 0.9, "s in the air"),
    ("hired", "sixty", "shakes", 0.0, 0.25, "at 60 m/s: how it shakes"), ("played", "sixty", "shakes", 0.0, 0.35, "at 60 m/s: how it shakes"), ("hired", "sixty", "straight", 0.0, 2.0, "degrees off its way after braking from it"), ("played", "sixty", "straight", 0.0, 2.0, "degrees off its way after braking from it"),
    ("hired", "bump", "tips", 0.0, 0.05, "knocked aside: how far it leant"), ("played", "bump", "tips", 0.0, 0.05, "knocked aside: how far it leant"), ("hired", "bump", "straight", 0.0, 5.0, "degrees aslant afterwards"), ("played", "bump", "straight", 0.0, 5.0, "degrees aslant afterwards"),
    ("hired", "hill", "top", 0.2, 4.0, "m up a hill of 60 degrees"), ("played", "hill", "top", 0.2, 4.0, "m up a hill of 60 degrees"), ("hired", "hill", "tips", 0.0, 1.3, "on it: how far it leant"), ("played", "hill", "tips", 0.0, 1.3, "on it: how far it leant"),
    ("hired", "backwards", "top", 6.0, 13.0, "m/s backwards"), ("played", "backwards", "top", 8.0, 14.0, "m/s backwards"),
    ("hired", "braked bend", "slides", 1.0, 25.0, "degrees aslant at the most, braking hard in a bend"), ("played", "braked bend", "slides", 0.0, 25.0, "degrees aslant at the most, braking hard in a bend"),
    ("hired", "all at once", "slides", 0.0, 40.0, "degrees aslant with wheel, gas and handbrake all at once"), ("played", "all at once", "slides", 20.0, 40.0, "degrees aslant with wheel, gas and drift key all at once"),
]
TASKS = ["parked", "sprint", "circle", "fast circle", "drift", "kerb", "half kerb", "jump", "sixty", "bump", "hill", "backwards", "braked bend", "all at once"]
OTHERS = {
    "lorry: seconds to 50": (10, 20), "lorry: metres from 50 to a stand": (12, 24), "lorry: how far the trailer bent, degrees": (0, 6), "lorry: how far it leant": (0, 0.01), "lorry: metres of its tightest circle": (4.5, 9),
    "boat: top m/s": (13, 21), "boat: seconds until it planes": (2.8, 5.5), "boat at speed: how much of it is under": (0.01, 0.12), "boat: metres of its circle": (12, 45), "boat ahead: how far it leant": (0, 0.1), "boat round: how far it leant": (0, 0.15),
    "boat at rest: how far it leant": (0, 0.1), "boat at rest: highest": (0.2, 0.7), "boat at rest: deepest": (0.0, 0.4),
    "glider: metres ahead for one down": (18, 34), "glider: m/s": (22, 32), "plane: metres until it is up": (180, 420), "plane: height after 25 s": (30, 110), "plane: m/s": (29, 48), "plane: bank held, degrees": (26, 34), "plane: seconds for a whole turn": (30, 60), "plane: metres lost in steep turns to both sides": (-20, 12),
    "stall: how steep it lay to the air, degrees": (17, 60), "stall: degrees off its course a while after": (0, 10), "stall: m/s after": (30, 60),
    "helicopter: m/s while it hangs": (0, 0.5), "helicopter: top m/s": (20, 60), "helicopter: height at the end": (1.0, 1.2), "helicopter: m/s at the end": (0, 0.05), "helicopter: how far it leans at the end": (0, 0.01),
    "tracks: seconds to 32": (2, 7), "tracks: top m/s": (16, 19), "tracks: radians a second on the spot": (0.6, 1.8), "tracks: m/s on the spot": (0, 0.2),
}
TIED = {
    "rope: how far the load ever was, m": (3.3, 3.65), "rope: what its first link bears, N": (300, 3000), "bridge: drawn up to, degrees": (-86, -83), "bridge: let down to, degrees": (3, 6), "lift: highest, m": (4.98, 5.02), "weld: how far they parted, m": (0, 0.002),
    "spring: how long it hangs, m": (2.15, 2.4), "wheel joints: how far it leant": (0, 0.02), "wheel joints: how it shakes, m/s up and down": (0, 0.1), "wheel joints: metres aside": (0, 0.2),
}
# One lap of the circuit, 640 m. (lap from, to; off the road at the most; aslant from, to)
LAPS = {0: ("who drives well", 31, 36, 0.1, 0, 10), 1: ("who is careful", 38, 44, 0.1, 0, 6), 2: ("who is wild", 30, 36, 3, 2, 25), 3: ("who drifts through the bends", 32, 40, 4, 12, 45), 4: ("who only presses, all or nothing, and never brakes", 34, 50, 25, 2, 40), 5: ("who drives the one for hire", 40, 47, 0.1, 0, 12)}


def main(a):
    if not PROGRAM.is_file(): print(f"RED: there is no {PROGRAM}: build it, or name one in DUNIYA_BIN"); return 2
    base = Path(a[a.index("--keep") + 1]).resolve() if "--keep" in a else Path(tempfile.mkdtemp(prefix="duniya-drives-", dir=os.environ.get("XDG_CACHE_HOME") or None)).resolve()
    base.mkdir(parents=True, exist_ok=True)
    at, says, count = base / "proving", "--says" in a, 0
    if at.exists(): shutil.rmtree(at)

    def do(*words):
        r = subprocess.run(["./duniya", *words, "--json"], cwd=at, env=dict(os.environ, DUNIYA_QUIET_S="120"), capture_output=True, text=True)
        try: q = json.loads(r.stdout)
        except ValueError: q = {"ok": False, "error": r.stdout + r.stderr}
        if not q.get("ok"): print("RED:", " ".join(words), str(q.get("error"))[:900]); raise SystemExit(1)
        return q["result"]

    def fields(path): return {f["name"]: f["value"] for f in do("game-state", path)["fields"]}

    def hold(what, is_, low, high):
        nonlocal count
        count += 1
        if not low <= is_ <= high: red.append(what); print(f"   NO: {what}: {is_:.3f}, and it is to be {low} to {high}", flush=True)
        elif says: print(f"   ok: {what}: {is_:.3f}  ({low} to {high})", flush=True)

    r = subprocess.run([PROGRAM, "new", "proving", "--json"], cwd=base, capture_output=True, text=True)
    if r.returncode: print("RED:", r.stdout + r.stderr); return 2
    for f in (at / "game/src").glob("*.blood"): f.unlink()
    for f in HERE.glob("*.blood"): shutil.copy2(f, at / "game/src" / f.name)
    try:
        do("load")
        for _ in range(10): do("step", "300")
        karts = {}
        for who, task, field, low, high, what in KARTS:
            i = TASKS.index(task) + (len(TASKS) if who == "played" else 0)
            if i not in karts: karts[i] = fields(f"all.{i}")
            hold(f"kart {'for hire' if who == 'hired' else 'for play'}, {task}: {what}", float(karts[i][field]), low, high)
        for path, bands in (("others.said", OTHERS), ("tied.said", TIED)):
            said, i = {}, 0
            while True:
                r = subprocess.run(["./duniya", "game-state", f"{path}.{i}", "--json"], cwd=at, capture_output=True, text=True); q = json.loads(r.stdout)
                if not q.get("ok") or not q["result"].get("fields"): break
                f = {x["name"]: x["value"] for x in q["result"]["fields"]}; said[f["what"].strip('"')] = float(f["is"]); i += 1
            for what, (low, high) in bands.items(): hold(what, said.get(what, float("nan")), low, high)
        for i, (who, low, high, off, least, most) in LAPS.items():
            f = {k: float(v) for k, v in fields(f"laps.all.{i}").items() if k in ("lap", "off", "slides", "tips", "wrong")}
            hold(f"a lap, {who}: s", f["lap"], low, high); hold(f"a lap, {who}: s off the road", f["off"], 0, off); hold(f"a lap, {who}: degrees aslant", f["slides"], least, most); hold(f"a lap, {who}: how far it leant", f["tips"], 0, 0.1); hold(f"a lap, {who}: s the wrong way", f["wrong"], 0, 0)
        # The same bits.
        lines, i = ["# duniya drives v1: what each kind is at a tick"], 0
        while True:
            q = json.loads(subprocess.run(["./duniya", "game-state", f"marks.{i}", "--json"], cwd=at, capture_output=True, text=True).stdout)
            if not q.get("ok") or not q["result"].get("fields"): break
            f = {x["name"]: x["value"].strip('"') for x in q["result"]["fields"]}; lines.append(f"{f['what'].replace(' ', '-')} {f['tick']} {int(f['hash']):016x}"); i += 1
        host = subprocess.run([ROOT / "tools/host.sh"], capture_output=True, text=True).stdout.strip()
        OUT.mkdir(exist_ok=True); mine = OUT / f"drives-{host}.txt"; mine.write_text("\n".join(lines) + "\n")
        others = [p for p in sorted(OUT.glob("drives-*.txt")) if p != mine]
        for p in others:
            theirs = p.read_text().splitlines()
            off = next((f"{x!r} here and {y!r} there" for x, y in zip(lines, theirs) if x != y), None) or (None if len(lines) == len(theirs) else "another number of lines")
            if off: red.append(p.name); print(f"   NO: not the same bits as {p.name}: {off}")
        if len(lines) < 30: red.append("marks"); print(f"   NO: {len(lines) - 1} marks and not 33")
        print(f"   {len(lines) - 1} marks of {len({l.split()[0] for l in lines[1:]})} kinds, {'the same as ' + ', '.join(p.name for p in others) if others and not red else 'written to ' + mine.name}")
    finally: subprocess.run(["./duniya", "daemon-stop"], cwd=at, capture_output=True)
    if red: print(f"kept: {base}\nRED: {len(red)} did not hold: {red[0]}"); return 1
    if "--keep" not in a: shutil.rmtree(base)
    print(f"GREEN: {count} numbers of what drives, sails and flies are within their bands"); return 0


if __name__ == "__main__": sys.exit(main(sys.argv[1:]))
