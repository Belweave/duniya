#!/usr/bin/env python3
"""Does a phone compute the same world? The gym's 10,000 ticks, and Marble and the Pump House from their first tick to the last, on the simulator, against the hashes
that the Mac and Linux are held to (pkg/cli/out, examples/*/tapes). The programs for a phone itself are built and linked beside them, and run nowhere.

  same.py                builds, runs, compares: `GREEN: `, `RED: `, or `NOT RUN: ` when this Mac has no simulator
  same.py --no-build     what lies in out/phone already

No game's file is changed for it. Planted faults, each time: a crate moved by one unit in the last place after tick 4242 must be found, and a wrong tape refused.
Exit: 0 green, 1 red, 3 not run."""
import shutil, subprocess, sys
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

ROOT = Path(__file__).resolve().parents[3]
sys.dont_write_bytecode = True
sys.path.insert(0, str(Path(__file__).parent))
import phone
from simulator import NoSimulator, Simulator

GAMES = {"marble": "Marble", "pump-house": "The Pump House"}
OUT, ROOM = ROOT / "out/phone", phone.SCRATCH / "saves"


def rows(text): return [tuple(l.split()[-2:]) for l in text.splitlines() if l[:1].isdigit() or l.startswith("tick ")]


def apart(want, got):
    """Nothing, or where two lists of hashes part."""
    if len(want) != len(got): return f"{len(got)} hashes, and {len(want)} are written down"
    return next((f"tick {a[0]} is {b[1]} and not {a[1]}" for a, b in zip(want, got) if a != b), None)


def fresh(name, tape):
    to = ROOM / name
    shutil.rmtree(to, ignore_errors=True); to.mkdir(parents=True); shutil.copyfile(tape, to / "a.tape")
    return to


def gym(s, words=""):
    r = s.run(OUT / "simulator/same.app/same", f"a.tape {words}", DUNIYA_SAVES=str(fresh(f"gym{words}", ROOT / "pkg/cli/tapes/gym-10000.tape")))
    return rows(r.stdout) if "ended code=0" in r.stderr else r.stderr


def whole(s, game, tape):
    """The hashes of a whole game at the ticks that are written down, or what it said."""
    app, to = OUT / f"simulator/{GAMES[game]}.app", fresh(f"{game}-on-{tape}", ROOT / f"examples/{tape}/tapes/whole-game.tape")
    r = s.run(app / phone.program_of(app), "replay=a.tape", DUNIYA_SAVES=str(to))
    if "same_as_saved=true" not in r.stdout or not r.stdout.endswith("ended code=0\n"): return (r.stdout + r.stderr)[-600:]
    lines = (ROOT / f"examples/{game}/tapes/whole-game.hashes").read_text().splitlines()
    every = next(int(l.split()[2]) for l in lines if l.startswith("# every "))
    all_of_it = rows((to / "replay.log").read_text())
    return [x for x in all_of_it if int(x[0]) % every == 0 or x is all_of_it[-1]]


def main(a):
    if "--no-build" not in a:
        for m in ("props", "sounds"): subprocess.run([sys.executable, "-B", str(ROOT / f"examples/pump-house/make/{m}.py")], check=True, capture_output=True)
        made = phone.main(["--both", "--program", "phone_same.start", "same"]) or phone.main(["--both", *[str(ROOT / f"examples/{g}/app.json") for g in GAMES]])
        if made == 3: print("NOT RUN: this Mac has no SDK for an iPhone"); return 3
        if made: print("RED: a program for a phone was not made"); return 1
    bad = []
    try:
        with Simulator() as s, ThreadPoolExecutor(5) as several:
            true, planted, other = several.submit(gym, s), several.submit(gym, s, "plant"), several.submit(whole, s, "marble", "pump-house")
            played = {g: several.submit(whole, s, g, g) for g in GAMES}
            got = true.result()
            if isinstance(got, str): bad.append(f"the gym did not end: {got}")
            else:
                for f in sorted((ROOT / "pkg/cli/out").glob("hashes-*.txt")):
                    why = apart(rows(f.read_text()), got)
                    if why: bad.append(f"the gym against {f.stem[7:]}: {why}")
                    else: print(f"the gym: {len(got)} hashes of {got[-1][0]} ticks are those of {f.stem[7:]}")
                off = planted.result()
                if isinstance(off, str) or not (apart(got, off) or "").startswith("tick 4300 "): bad.append("the planted fault in the gym was not found at tick 4300")
            for g, f in played.items():
                got = f.result()
                want = rows((ROOT / f"examples/{g}/tapes/whole-game.hashes").read_text())
                why = f"it did not end: {got}" if isinstance(got, str) else apart(want, got)
                if why: bad.append(f"{g}: {why}")
                else: print(f"{g}: {len(got)} hashes of {got[-1][0]} ticks are those written down")
            if not isinstance(other.result(), str): bad.append("Marble took the tape of the Pump House")
    except NoSimulator as e: print(f"NOT RUN: {e}"); return 3
    for app in ("same", *GAMES.values()):
        for why in phone.faults(OUT / f"device/{app}.app"): bad.append(f"{app} for a phone: {why}")
    for b in bad: print(f"NO: {b}")
    print("RED: a phone does not compute the same world" if bad else "GREEN: the gym and two whole games come to the Mac's hashes on the simulator; the same programs are linked for a phone")
    return 1 if bad else 0


if __name__ == "__main__": sys.exit(main(sys.argv[1:]))
