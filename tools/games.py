#!/usr/bin/env python3
"""Plays whole games, those of examples/ and of starters/ that have a tape, from their first tick to behind their last, by the inputs somebody once gave, and holds what happens against what happened then.

  tools/games.py [NAME...]                  all of them, or the ones named. Ends `GREEN: ` or, a line for every game that broke, `RED: `.
  tools/games.py --record NAME --why TEXT   writes down what the game comes to now, with the reason, and saves its tape on the game as it is now.

The inputs are NAME/tapes/whole-game.tape. They are played on the game and the engine as they are now (`tape-run --anew`), not on the image the
tape was recorded with: so a change of a colour, a lamp or a sound leaves every hash as it was, and a change of what happens is found at the tick it
begins. The hashes are NAME/tapes/whole-game.hashes, one file for every kind of machine.

A changed hash is a question and not a chore: something of the game or the engine changed what happens to a player. If that was meant, --record keeps the
reason beside the new hashes. It refuses when the game no longer comes to its end: then the inputs do not play this game any more, and somebody has to
play it again (examples/NAME/make/prove.*). Nothing records by itself.

No window, no sound. Works on copies in a scratch folder. DUNIYA_BIN names the program; bin/duniya without it. Planted faults: tools/games_test.py.
"""
import json, os, pathlib, shutil, subprocess, sys, tempfile
from concurrent.futures import ThreadPoolExecutor

ROOT = pathlib.Path(os.environ.get("DUNIYA_GAMES_ROOT") or pathlib.Path(__file__).resolve().parent.parent)
ROWS = 380      # as many ticks as are held; one receipt has room for 400
# How a game says that it is over: a field of its own state, and when that holds.
OVER = {"marble": ("home", lambda v: (v or 0) > 0), "pump-house": ("done", lambda v: v is True), "ways": ("home", lambda v: (v or 0) > 0),
        "hop": ("over", lambda v: v == "Won"), "cards": ("phase", lambda v: v == "Over")}
# A game lies in examples/NAME or, one to begin a game of one's own from, in starters/NAME.
def home(name): return next((ROOT / place / name for place in ("examples", "starters") if (ROOT / place / name).is_dir()), ROOT / "examples" / name)


class Broke(Exception):
    pass


def ask(where, *words, need=True):
    """One command of the program in a game's folder; its answer."""
    r = subprocess.run([str(BIN), *words, "--json"], cwd=where, capture_output=True, text=True, timeout=300)
    try: said = json.loads(r.stdout)
    except ValueError: raise Broke(f"`{' '.join(words)}` gave no answer: {(r.stderr or r.stdout).strip()[:300]}")
    if need and not said.get("ok"):
        raise Broke(f"`{' '.join(words)}` was refused, {said['error'].get('code')}: {str(said['error'].get('what'))[:400]}")
    return said.get("result", {})


def ticks_of(where):
    return ask(where, "tape-run", "tapes/whole-game.tape", "--anew", "--until", "0", "--replace")["ticks"]


def play(name, room, every=0):
    """The game's folder in `room`, played to the end: the rows, the tick of the end, whether the game is over, and every how many ticks a row is."""
    where = room / name
    shutil.copytree(home(name), where, ignore=shutil.ignore_patterns(".duniya", ".blood", "out"))
    for make in ("props.py", "sounds.py"):        # models and sounds are not in Git: they are made
        if (where / "make" / make).exists():
            subprocess.run([sys.executable, "-B", str(where / "make" / make)], cwd=where, check=True, capture_output=True)
    every = every or -(-ticks_of(where) // ROWS)
    got = ask(where, "tape-run", "tapes/whole-game.tape", "--anew", "--every", str(every), "--replace")
    if got.get("hashes_left_out"): raise Broke(f"{got['hashes_left_out']} rows were left out of the receipt: play it with fewer")
    field, holds = OVER[name]
    state = {f["name"]: f["value"] for f in ask(where, "game-state")["fields"]}
    return {"rows": [(h["tick"], h["hash"]) for h in got["hashes"]], "end": got["to_tick"], "every": every,
            "over": holds(json.loads(state[field])) if field in state else False, "where": where}


def written(name):
    file = home(name) / "tapes" / "whole-game.hashes"
    if not file.exists(): raise Broke(f"nothing is written down for it: tools/games.py --record {name} --why \"...\"")
    lines = file.read_text().splitlines()
    every = next(int(l.split()[2]) for l in lines if l.startswith("# every "))
    return every, [(int(t), h) for t, h in (l.split() for l in lines if l and l[0] != "#")]


def at(tick): return f"tick {tick} ({tick // 3600}:{tick // 60 % 60:02d} into the game)"


def judge(name, room):
    """None when the game is what it was, or the one line that says how it is not."""
    try:
        every, want = written(name)
        got = play(name, room, every)
    except Broke as e: return str(e)
    ends = "The game still comes to its end." if got["over"] else "THE GAME NO LONGER COMES TO ITS END."
    same = 0
    for (tick, hash_), (tick2, hash2) in zip(want, got["rows"]):
        if (tick, hash_) != (tick2, hash2):
            return f"it is the same up to tick {same}, and at {at(tick)} something else has happened. {ends}"
        same = tick
    if len(want) != len(got["rows"]): return f"the tape has {got['end']} ticks and {want[-1][0]} are written down. {ends}"
    if not got["over"]: return f"every hash is the same and the game is not over at tick {got['end']}: the field `{OVER[name][0]}` does not say so"
    return None


def record(name, why, room):
    got = play(name, room)
    if not got["over"]: raise Broke(f"not recorded: the inputs no longer bring the game to its end. Play it again: {home(name).relative_to(ROOT)}/make/")
    ask(got["where"], "tape-save", "tapes/whole-game.tape")
    tapes = home(name) / "tapes"
    shutil.copyfile(got["where"] / "tapes" / "whole-game.tape", tapes / "whole-game.tape")
    (tapes / "whole-game.hashes").write_text(
        "# What the whole game comes to when whole-game.tape is played on it, the same on every machine. Written by tools/games.py --record.\n"
        f"# why: {why}\n# every {got['every']} ticks, and the last\n" + "".join(f"{t} {h}\n" for t, h in got["rows"]))
    print(f"recorded: {name}, {got['end']} ticks, {len(got['rows'])} hashes, the last {got['rows'][-1][1]}")


def main(words):
    global BIN
    BIN = pathlib.Path(os.environ.get("DUNIYA_BIN") or ROOT / "bin" / "duniya").absolute()
    if not BIN.exists(): sys.exit(f"RED: no program at {BIN}: blood build --release --export-rt duniya.main -o bin/duniya")
    why = ""
    if "--why" in words:
        n = words.index("--why"); why = " ".join(words[n + 1:n + 2]).strip(); del words[n:n + 2]
    recording = "--record" in words
    names = [w for w in words if w != "--record"] or list(OVER)
    for n in names:
        if n not in OVER: sys.exit(f"RED: no whole game is kept of `{n}`; there are {', '.join(OVER)}")
    if recording and (len(names) != 1 or len(words) != 2 or not why): sys.exit("RED: one game at a time, and with its reason: tools/games.py --record NAME --why \"what was changed, and why this follows\"")
    room = pathlib.Path(tempfile.mkdtemp(prefix="duniya-games.", dir=os.environ.get("XDG_CACHE_HOME") or None)).resolve()
    os.environ.setdefault("DUNIYA_QUIET_S", "60")       # a daemon this loses still ends by itself in a minute
    try:
        if recording:
            try: record(names[0], why, room)
            except Broke as e: sys.exit(f"RED: {names[0]}: {e}")
            return 0
        with ThreadPoolExecutor(len(names)) as several: said = list(several.map(lambda n: judge(n, room), names))
        for name, broke in zip(names, said):
            if broke: print(f"RED: {name}: {broke}")
        if any(said): return 1
        print("GREEN: " + " and ".join(f"{n} ({at(written(n)[1][-1][0]).split(' (')[1].split(' ')[0]})" for n in names) + " played from the first tick to the end, every hash as it was")
        return 0
    finally:
        for name in names:
            if (room / name).exists(): ask(room / name, "daemon-stop", need=False)
        shutil.rmtree(room, ignore_errors=True)


if __name__ == "__main__": sys.exit(main(sys.argv[1:]))
