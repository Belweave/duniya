#!/usr/bin/env python3
"""The corner of a street at night: what the kit's words come to in the hands of one who has read the new folder's pages and nothing of the engine.
`corner/` beside this is its level, its light and what happens in it, 150 lines in all. They are put into a new game, which is loaded, walked
round, looked at from three places and timed; and with --page made into a page and held beside the same tick from here.

  corner.py [--keep DIR] [--page] [--times]
    --keep DIR   the pictures go there (else to a scratch folder that is removed when all held)
    --page       also in a browser with no window: the tape's hash, and its picture against this machine's
    --times      also the slowest frame in a hundred must be in time, and with --page how long one of the page takes. Under tools/quiet.sh run only

DUNIYA_BIN names a program that is built already; without it bin/duniya of this folder is taken. No window, no sound. It wants a Mac.
The last line is GREEN or RED. Exit: 0 all held, 1 not, 2 it could not be begun."""
import json, os, shutil, subprocess, sys, tempfile
from pathlib import Path

sys.dont_write_bytecode = True
sys.path.insert(0, str(Path(__file__).resolve().parent))
from touch import draw_guard

ROOT = Path(__file__).resolve().parents[3]
PROGRAM = Path(os.environ.get("DUNIYA_BIN") or ROOT / "bin/duniya")
VIEWS = {"street": "from:-3.2,1.7,-3.2:at:0.3,1.6,3.4", "counter": "from:4.6,1.5,0.4:at:-0.4,1.6,4.0", "behind": "from:-3.4,2.0,6.8:at:-0.4,1.4,2.0"}
# Round the stall: before it, past its boxes, behind it, and back.
ROUND = [(-3.5, 1.4), (-3.5, 6.8), (3.4, 6.8), (3.4, 1.4), (-1.0, 1.75)]
red = []


def hold(what, is_so, more=""):
    print(f"   {'ok' if is_so else 'NO'}: {what}{'' if is_so else ' -- ' + str(more)[:600]}", flush=True)
    if not is_so: red.append(what)
    return is_so


def apart(a, b):
    """How far two pictures of one size are apart in the mean, of 255, and the means of both; on small copies, where grain and drops of rain are gone."""
    dots = lambda f: subprocess.run(["ffmpeg", "-loglevel", "error", "-i", f, "-vf", "scale=96:60:flags=area", "-f", "rawvideo", "-pix_fmt", "rgb24", "-"], capture_output=True, check=True).stdout
    x, y = dots(a), dots(b)
    return sum(abs(p - q) for p, q in zip(x, y)) / len(x), sum(x) / len(x), sum(y) / len(y)


def main(a):
    if sys.platform != "darwin": print("NOT RUN: a lit picture wants a Mac"); return 0
    if not PROGRAM.is_file(): print(f"RED: there is no {PROGRAM}: build it, or name one in DUNIYA_BIN"); return 2
    base = Path(tempfile.mkdtemp(prefix="duniya-corner-", dir=os.environ.get("XDG_CACHE_HOME") or None)).resolve()
    kept = Path(a[a.index("--keep") + 1]).resolve() if "--keep" in a else base / "pictures"
    kept.mkdir(parents=True, exist_ok=True)
    env, at = dict(os.environ, DUNIYA_QUIET_S="120"), base / "corner"

    def do(line):
        words = line.split()
        with draw_guard(words[0] if words else ""):
            r = subprocess.run(["./duniya", *words, "--json"], cwd=at, env=env, capture_output=True, text=True)
        try: q = json.loads(r.stdout)
        except ValueError: q = {"ok": False, "error": r.stdout + r.stderr}
        hold(line, q.get("ok"), q.get("error"))
        return q.get("result") or {}

    def looked(line, name):
        lit = do(line).get("lit") or {}
        hold(f"{name}: {lit.get('says', '').split(';')[0]}", 15 < lit.get("mean", 0) < 110 and lit.get("burnt", 1) < 0.02, lit)
        hold("it asks no more than a frame bears", lit.get("asks") == [], lit.get("asks"))
        shutil.copy2(lit["full"], kept / f"corner-{name}.png")

    try:
        r = subprocess.run([PROGRAM, "new", "corner", "--json"], cwd=base, env=env, capture_output=True, text=True)
        if not hold("new `corner`", r.returncode == 0, r.stdout + r.stderr): return 1
        for f in (ROOT / "pkg/kit/tools/corner").glob("*.blood"): shutil.copy2(f, at / "game/src" / f.name)
        do("load"); do("step 60")
        for name, view in VIEWS.items(): looked(f"look --view {view}", name)
        for x, z in ROUND:
            do(f"step 330 --to {x},{z}"); p = do("show player").get("position", {})
            hold(f"one can walk to {x},{z}", abs(p.get("x", 99) - x) < 0.4 and abs(p.get("z", 99) - z) < 0.4, p)
        said = do("step 40 --press lift").get("player", {})
        hold("the lid is lifted: a line, a hiss", said.get("line") != "" and any("hiss" in s for s in said.get("sounds", [])), said)
        film = do("film out/walk.mp4 --ticks 600")
        # How long a frame takes is judged by --times alone: beside other work it says nothing, and a gate must not be red for that.
        hold(film.get("cost", "no cost"), 0 < film.get("frame_ms_worst" if "--times" in a else "frame_ms", 0) < (13.5 if "--times" in a else 1000), film)
        do("tape-save tapes/walk.tape"); looked("look", "player")
        if "--page" in a:
            page = do("page")
            print(f"   {page.get('bytes')} bytes, {page.get('packed')} packed; {page.get('tried')}")
            r = subprocess.run([sys.executable, "-B", ROOT / "pkg/page/tools/trying.py", page.get("page", "none"), "--picture", kept / "corner-player-in-a-browser.png", "--tape", at / "tapes/walk.tape", *(["--times"] if "--times" in a else [])], capture_output=True, text=True)
            print("   " + r.stdout.strip().replace("\n", "\n   "))
            if hold("the page plays the tape to the hash it was saved with", r.returncode == 0 and "same_as_saved=true" in r.stdout, r.stdout + r.stderr):
                off, here, there = apart(kept / "corner-player.png", kept / "corner-player-in-a-browser.png")
                hold(f"its picture is this machine's: {off:.1f} of 255 apart in the mean, {here:.1f} and {there:.1f} bright", off < 4, off)
    finally:
        if at.exists(): subprocess.run(["./duniya", "daemon-stop"], cwd=at, env=env, capture_output=True)
    if red: print(f"kept: {base}\nRED: {len(red)} did not hold: {red[0]}"); return 1
    shutil.rmtree(base)
    print(f"GREEN: the corner stands{f', pictures in {kept}' if '--keep' in a else ''}"); return 0


if __name__ == "__main__": sys.exit(main(sys.argv[1:]))
