#!/usr/bin/env python3
"""That tools/games.py finds a game that broke, says which and where, and lets a change of the picture pass. Each fault is planted in a copy.

  tools/games_test.py            every case, two at a time; about a minute on an M3, most of it one build of the program.
  tools/games_test.py --only WORD the cases whose name holds the word.
  tools/games_test.py --no-build without the case that changes the engine.

Ends `planted=N caught=M survived=K`, and exits 1 when one survived or a harmless change was called a fault.
"""
import os, pathlib, shutil, subprocess, sys, tempfile
from concurrent.futures import ThreadPoolExecutor

ROOT = pathlib.Path(__file__).resolve().parent.parent
BIN = pathlib.Path(os.environ.get("DUNIYA_BIN") or ROOT / "bin" / "duniya").absolute()
WHY = ["--why", "a planted case"]
# name, the file, what stands there, what is put there, the words for games.py, must it be GREEN, what its answer must say, what it must not say
CASES = [
    # Of seven numbers of the mover tried by hand the two games notice four: this one, the gain that a step up must bring, when two directions are one, and gravity.
    # The probe's thickness, the slack of a held plane and the least step do nothing in them: those are for the tests of pkg/phys.
    ("one number of the mover: how many times a move asks what it touches", "pkg/phys/src/mover.blood", "MOVE_ROUNDS: u64 = 5", "MOVE_ROUNDS: u64 = 2",
     ["marble", "pump-house"], False, ["RED: pump-house: it is the same up to tick "], ["RED: marble"]),
    ("a rule of Marble: two lights bring the bridge up, and not three", "examples/marble/game/src/game.blood", "g.has[0] && g.has[1] && g.has[2] }", "g.has[0] && g.has[1] }",
     ["marble", "pump-house"], False, ["RED: marble: it is the same up to tick ", "still comes to its end"], ["RED: pump-house"]),
    ("a rule of Marble that shuts the way home: a fourth light is wanted", "examples/marble/game/src/game.blood", "g.has[0] && g.has[1] && g.has[2] }", "g.has[0] && g.has[1] && g.has[2] && g.on == 9 }",
     ["marble"], False, ["RED: marble: it is the same up to tick ", "NO LONGER COMES TO ITS END"], []),
    ("a rule of the Pump House: the torch must rest on a lamp for longer", "examples/pump-house/game/src/game.blood", "const HOLD: f32 = 1.5", "const HOLD: f32 = 1.8",
     ["pump-house"], False, ["RED: pump-house: it is the same up to tick ", "NO LONGER COMES TO ITS END"], []),
    ("a round of cards that requires more points", "starters/cards/game/src/rules.blood", "const GOAL: u32 = 7", "const GOAL: u32 = 15",
     ["cards"], False, ["RED: cards: it is the same up to tick ", "NO LONGER COMES TO ITS END"], []),
    ("a starter's rule: the second jump of hop is a hand lower", "starters/hop/game/src/jump.blood", "const SECOND: f32 = 6.8", "const SECOND: f32 = 6.2",
     ["hop"], False, ["RED: hop: it is the same up to tick "], []),
    ("one written hash is another", "examples/marble/tapes/whole-game.hashes", "4012 a", "4012 b", ["marble"], False, ["RED: marble: it is the same up to tick 4004, and at tick 4012"], []),
    ("a game that no longer ends is not written down", "examples/marble/game/src/game.blood", "g.has[0] && g.has[1] && g.has[2] }", "g.has[0] && g.has[1] && g.has[2] && g.on == 9 }",
     ["--record", "marble", *WHY], False, ["RED: marble: not recorded"], []),
    ("ONLY THE PICTURE of Marble: another sun and another sky", "examples/marble/game/src/light.blood", "kit.rgb(10500.0, 9000.0, 7000.0)", "kit.rgb(4000.0, 5000.0, 9000.0)", ["marble"], True, ["GREEN: "], []),
    ("ONLY THE PICTURE of the Pump House: more rain, a warmer moon", "examples/pump-house/game/src/light.blood", "rain: 0.45,", "rain: 0.9,", ["pump-house"], True, ["GREEN: "], []),
]


def run(case):
    name, file, was, becomes, words, green, says, never = case
    room = pathlib.Path(tempfile.mkdtemp(prefix="duniya-games-test.", dir=os.environ.get("XDG_CACHE_HOME") or None)).resolve()
    try:
        engine = file.startswith("pkg/")
        leave = shutil.ignore_patterns(".git", ".duniya", ".blood", "bin", "out")
        if engine: shutil.copytree(ROOT, room / "w", ignore=leave)
        else:
            for place in ("examples", "starters"): shutil.copytree(ROOT / place, room / "w" / place, ignore=leave)
        at = room / "w" / file
        text = at.read_text()
        if text.count(was) != 1: return False, f"{file} does not hold what is to be changed, once"
        at.write_text(text.replace(was, becomes))
        bin_ = BIN
        if engine:
            bin_ = room / "w" / "bin" / "duniya"; bin_.parent.mkdir()
            b = subprocess.run(["blood", "build", "--release", "--export-rt", "duniya.main", "-o", str(bin_)], cwd=room / "w", capture_output=True, text=True)
            if b.returncode: return False, "it does not build: " + (b.stdout + b.stderr)[-400:]
        r = subprocess.run([sys.executable, "-B", str(ROOT / "tools" / "games.py"), *words], capture_output=True, text=True,
                           env={**os.environ, "DUNIYA_GAMES_ROOT": str(room / "w"), "DUNIYA_BIN": str(bin_)})
        said = (r.stdout + r.stderr).strip()
        held = (r.returncode == 0) == green and all(s in said for s in says) and not any(s in said for s in never)
        return held, said
    finally: shutil.rmtree(room, ignore_errors=True)


cases = [c for c in CASES if "--no-build" not in sys.argv or not c[1].startswith("pkg/")]
if "--only" in sys.argv: cases = [c for c in CASES if sys.argv[sys.argv.index("--only") + 1] in c[0]]
with ThreadPoolExecutor(2) as two: said = list(two.map(run, cases))
bad = 0
for case, (held, text) in zip(cases, said):
    print(f"{'ok' if held else 'NOT HELD'}: {case[0]}\n    {text[:500]}")
    bad += not held
faults = [h for c, (h, _) in zip(cases, said) if not c[5]]
print(f"planted={len(faults)} caught={sum(faults)} survived={len(faults) - sum(faults)}, and {len(cases) - len(faults)} changes of the picture alone let through: {bad == 0}")
sys.exit(bad != 0)
