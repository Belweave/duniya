#!/usr/bin/env python3
"""A held camera in a new game, from the outside: the program, a new folder, its commands. No window, no sound.

  try.py                  a scene watched, skipped, gone back into, swapped in its middle and played again from its tape
  try.py --credits        an app and a page of a yard with no held camera, and of one with a shoulder: which has the recordings in it, and whose they are said to be

The program is DUNIYA_BIN, or bin/duniya of this checkout. The last line is GREEN or RED. Exit: 0 all held, 1 not."""
import os, shutil, subprocess, sys, tempfile
from pathlib import Path

sys.dont_write_bytecode = True
sys.path.insert(0, str(Path(__file__).resolve().parent))
from yard import ROOT, do, written
sys.path.insert(0, str(ROOT / "pkg/ship/tools"))
sys.path.insert(0, str(ROOT / "pkg/page/tools"))
import ship

BIN = Path(os.environ.get("DUNIYA_BIN") or ROOT / "bin/duniya").resolve()
red = []


def hold(what, is_so, more=""):
    print(f"   {'ok' if is_so else 'NO'}: {what}{'' if is_so else ' -- ' + str(more)[:500]}", flush=True)
    if not is_so: red.append(what)


def new(base, name):
    subprocess.run([BIN, "new", name], cwd=base, check=True, capture_output=True); return base / name


def eye(g, more=""):
    """Where the player's camera is and what stands before it. The lit picture after going back is held by `pkg/kit/tools/faults.py --only back`."""
    at = do(g, "look" + more)["report"]["camera"]["again"]
    return at, do(g, f"look --plain --view {at}{more}")["hash"]


def played(base):
    g = new(base, "yard"); ticks = written(g, "past-the-gate"); end = ticks + 150
    do(g, "load"); do(g, "step 200"); seen = eye(g)
    do(g, f"step {end - 200}"); watched = do(g, "step 1")["hash"]
    r = do(g, "shots"); hold("the shot is read as it ran, and has no fault", r["faults"] == 0 and r["shots"][0]["ran"], r)
    # The middle of a shot that only follows: what its camera had gone through is there again.
    do(g, "rewind --to 200"); hold("gone back into the middle of the shot, its picture is the same", eye(g) == seen)
    do(g, "rewind --to 90"); do(g, "step 110"); hold("and gone back further and stepped there again", eye(g) == seen)
    # Another number of the game comes in while it runs: the shot goes on from where it is.
    f = g / "game/src/game.blood"; was = f.read_text()
    f.write_text(was.replace("3.4)\n}", "3.5)\n}")); how = do(g, "swap")["how"]
    hold("new code in the middle of a shot takes nothing from its picture", f.read_text() != was and how == "kept" and eye(g) == seen, how)
    f.write_text(was); do(g, "load --replace"); do(g, "step 200"); do(g, f"step {end - 199}"); do(g, "tape-save tapes/shot.tape")
    do(g, "session-new again"); s = do(g, "tape-run tapes/shot.tape --session again")
    hold("its tape comes to its hash in another session", s.get("same_as_saved") is True, s)
    do(g, "rewind --to 200 --session again"); hold("and shows the same picture there", eye(g, " --session again") == seen)
    do(g, "session-new skipped"); do(g, "load --session skipped"); do(g, "step 60 --session skipped"); do(g, "step 2 --press skip --session skipped")
    hold("who skips it is in the world of who watched it", do(g, f"step {end - 61} --session skipped")["hash"] == watched)
    # The same world with nobody holding it.
    written(g, "past-the-gate", steady=True); do(g, "load --replace"); do(g, "step 200"); bare = eye(g); s = do(g, f"step {end - 199}")
    hold("a player who turns the hand down sees another picture of the same world", bare != seen and s["hash"] == watched, (bare, seen, s["hash"], watched))
    subprocess.run(["./duniya", "daemon-stop"], cwd=g, capture_output=True)


def parts(folder):
    """The program and the notices of an app or a page."""
    files = [f for f in Path(folder).rglob("*") if f.is_file()]
    return max(files, key=lambda f: f.stat().st_size * (f.suffix == ".wasm" or f.parent.name == "MacOS")).read_bytes(), next(f for f in files if f.name.lower() == "notices.txt").read_text()


def laid_out(g, held):
    """What a page would be built of, where nothing can link one."""
    import page
    app = page.read(g / "app.json"); ws, used, _ = page.workspace(app, (g / "game/src").resolve())
    text = "".join(f.read_text() for f in (ws / "pkg/grip/src").glob("*.blood"))
    there = {t for t, (_, _, row) in ship.tapes().items() if row in text}
    hold(f"what a page {'with a shoulder' if held else 'that asks for none'} is built of has the recordings that it asks for", there == ({"standing", "walking", "running"} if held else set()), there)
    hold(f"and its notices {'say' if held else 'do not say'} whose they are", ("TUM-VIE" in ship.notices(app, used)) == held)
    print("   NOT RUN: the page itself: there is no wasm-ld on this machine")
    shutil.rmtree(page.SCRATCH, ignore_errors=True)


def credits(base):
    size = {}
    for held in (True, False):
        g = new(base, "held" if held else "bare")
        if held: written(g, "past-the-gate")
        for kind, tool in (("app", ROOT / "pkg/ship/tools/ship.py"), ("page", ROOT / "pkg/page/tools/page.py")):
            if kind == "page" and not (shutil.which("wasm-ld") or os.environ.get("BLOOD_WASM_LD")): laid_out(g, held); continue
            r = subprocess.run(["python3", "-B", tool, g / "app.json", "--out", g / "out"], capture_output=True, text=True)
            made = next((l.split(" ", 1)[1] for l in r.stdout.splitlines() if l.startswith(("shipped ", "made "))), "")
            if not made: hold(f"the {kind} is made", False, r.stdout + r.stderr); continue
            program, notices = parts(made); size[kind, held] = len(program)
            there = {t for t, (_, _, row) in ship.tapes().items() if row.encode() in program}
            hold(f"the {kind} {'with a shoulder has its three recordings and no other' if held else 'of a yard that asks for none has no recording'}", there == ({"standing", "walking", "running"} if held else set()), there)
            hold(f"and its notices {'say' if held else 'do not say'} whose they are", ("TUM-VIE" in notices and "Camera Shakify" in notices) == held and "Pablo Thiermann" in notices)
            if held: hold("with the credit left out it would be refused", ship.uncredited(program, "") != [] and ship.uncredited(program, notices) == [])
    for kind in ("app", "page"):
        if (kind, True) in size and (kind, False) in size: print(f"   the program of the {kind}: {size[kind, False]:,} bytes, and {size[kind, True]:,} with the recordings of a shoulder")


def main(a):
    if a not in ([], ["--credits"]): print(__doc__); return 2
    base = Path(tempfile.mkdtemp(prefix="duniya-grip-", dir=os.environ.get("XDG_CACHE_HOME") or None)).resolve()
    try: credits(base) if a else played(base)
    finally:
        for g in base.iterdir(): subprocess.run(["./duniya", "daemon-stop"], cwd=g, capture_output=True)
        shutil.rmtree(base)
    print(f"RED: {len(red)} did not hold: {red[0]}" if red else "GREEN: a held camera, from the outside"); return 1 if red else 0


if __name__ == "__main__": sys.exit(main(sys.argv[1:]))
