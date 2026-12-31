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
    ("one number of the mover: how many times a move asks what it touches", "pkg/phys/src/mover.blood", "MOVE_ROUNDS: u64 = 5", "MOVE_ROUNDS: u64 = 1",
     ["hop", "cards"], False, ["RED: hop: it is the same up to tick "], ["RED: cards"]),
    ("a round of cards that requires more points", "starters/cards/game/src/rules.blood", "const GOAL: u32 = 7", "const GOAL: u32 = 15",
     ["cards"], False, ["RED: cards: it is the same up to tick ", "NO LONGER COMES TO ITS END"], []),
    ("a starter's rule: the second jump of hop is a hand lower", "starters/hop/game/src/jump.blood", "const SECOND: f32 = 6.8", "const SECOND: f32 = 6.2",
     ["hop"], False, ["RED: hop: it is the same up to tick "], []),
    ("one written hash is another", "starters/hop/tapes/whole-game.hashes", "2936 2", "2936 3", ["hop"], False, ["RED: hop: it is the same up to tick 2928, and at tick 2936"], []),
    ("a game that no longer ends is not written down", "starters/cards/game/src/rules.blood", "const GOAL: u32 = 7", "const GOAL: u32 = 15",
     ["--record", "cards", *WHY], False, ["RED: cards: not recorded"], []),
]


def run(case):
    name, file, was, becomes, words, green, says, never = case
    room = pathlib.Path(tempfile.mkdtemp(prefix="duniya-games-test.", dir=os.environ.get("XDG_CACHE_HOME") or None)).resolve()
    try:
        engine = file.startswith("pkg/")
        leave = shutil.ignore_patterns(".git", ".duniya", ".blood", "bin", "out")
        if engine: shutil.copytree(ROOT, room / "w", ignore=leave)
        else:
            shutil.copytree(ROOT / "starters", room / "w/starters", ignore=leave)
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
