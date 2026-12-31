#!/usr/bin/env python3
"""What stands on the screen of a new game: WORDS.md of `duniya new`, line by line, and its two dresses put into the same yard as the page says.

  words.py [--keep DIR] [--film]
    --keep DIR   the pictures go there (else to a scratch folder that is removed when all held)
    --film       also the short films in which the camera goes round while a prompt keeps off the player; wants ffmpeg

Held: each dress builds, `look` finds nothing wrong with it on three screens, in the hand of a pad and with the menu open; the two and the starter's own share hardly a word's place; and the world is
the same to its last bit with any of them, and with the line `kit.draws` taken out. No window, no sound. DUNIYA_BIN names a program that is built already.
The last line is GREEN or RED. Exit: 0 all held, 1 not, 2 it could not be begun."""
import json, os, re, shutil, subprocess, sys, tempfile
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

sys.dont_write_bytecode = True
sys.path.insert(0, str(Path(__file__).resolve().parent))
from touch import draw_guard

ROOT = Path(__file__).resolve().parents[3]
PROGRAM = Path(os.environ.get("DUNIYA_BIN") or ROOT / "bin/duniya")
MAC = sys.platform == "darwin"
SCREENS = {"": "1920x1200", "-small": "1280x800", "-phone": "1170x2532"}
red = []


def main(a):
    if not PROGRAM.is_file(): print(f"RED: there is no {PROGRAM}: build it, or name one in DUNIYA_BIN"); return 2
    base = Path(tempfile.mkdtemp(prefix="duniya-words-", dir=os.environ.get("XDG_CACHE_HOME") or None)).resolve()
    kept = Path(a[a.index("--keep") + 1]).resolve() if "--keep" in a else base / "pictures"
    kept.mkdir(parents=True, exist_ok=True)
    env = dict(os.environ, DUNIYA_QUIET_S="120")

    def dressed(name):
        """One yard in one dress, played by the same inputs. What it said, and the world's hashes."""
        told, at, hashes = [], base / name, []
        def hold(what, is_so, more=""):
            told.append(f"   {'ok' if is_so else 'NO'}: {name}: {what}{'' if is_so else ' -- ' + str(more)[:600]}")
            if not is_so: red.append(f"{name}: {what}")
            return is_so
        def do(line):
            words = line.split()
            with draw_guard(words[0] if words else ""):
                r = subprocess.run(["./duniya", *words, "--json"], cwd=at, env=env, capture_output=True, text=True)
            try: q = json.loads(r.stdout)
            except ValueError: q = {"ok": False, "error": r.stdout + r.stderr}
            hold(line, q.get("ok"), q.get("error"))
            return q.get("result") or {}
        def step(line): hashes.append(do(line).get("hash"))
        def look(kind, more=""):
            if name == "bare" and kind != "gate" or not MAC: return
            lit = do(f"look{more}").get("lit") or {}
            hold(f"nothing is wrong on the screen: {kind}", lit.get("screen") == [] and lit.get("elsewhere", []) == [], [lit.get("screen"), lit.get("elsewhere")])
            hold(f"something is on it: {kind}", (lit.get("covered", 0) > 0) == (name != "bare"), lit.get("covered"))
            if lit.get("full"): shutil.copy2(lit["full"], kept / f"{name}-{kind}.png")

        r = subprocess.run([PROGRAM, "new", name, "--json"], cwd=base, env=env, capture_output=True, text=True)
        if not hold("a new game", r.returncode == 0, r.stdout + r.stderr): return told, hashes
        src = at / "game/src"
        if name == "bare":
            old = (src / "door.blood").read_text(); new = re.sub(r"\n    kit\.draws<[^\n]*", "", old)
            hold("the line `kit.draws` is there to be taken out", new != old); (src / "door.blood").write_text(new)
        elif name != "starter":
            code = re.search(r"^```blood " + name + r"\n(.*?)^```", (at / "WORDS.md").read_text(), re.M | re.S)
            if not hold("WORDS.md has it", code is not None): return told, hashes
            (src / "words.blood").write_text(code.group(1))
            shutil.copytree(ROOT / "pkg/kit/words" / name, at, dirs_exist_ok=True)
        try:
            hashes.append(do("load").get("hash"))
            step("step 70"); look("title", " --screen 1920x1200")
            step("step 430 --to gate"); step("step 30")
            for tail, size in SCREENS.items(): look(f"gate{tail}", f" --screen {size}")
            look("gate-pad", " --screen 1920x1200 --pad"); look("menu", " --screen 1920x1200 --menu 0"); look("menu-phone", " --screen 1170x2532 --menu 1")
            if "--film" in a and name != "bare":
                # All the way round while the prompt stands; then the world goes back, for the hashes are of one way only.
                do("step 524 --turn 2"); f = do(f"film out/{name}-round.mp4 --ticks 524").get("file") or at / f"out/{name}-round.mp4"
                hold("the film is there", Path(at / f).is_file(), f)
                if Path(at / f).is_file(): shutil.copy2(at / f, kept / f"{name}-round.mp4")
                do("rewind --to 530"); step("step 100 --press use --fresh")
            else: step("step 100 --press use")
            for tail, size in SCREENS.items(): look(f"line{tail}", f" --screen {size}")
        finally: subprocess.run(["./duniya", "daemon-stop"], cwd=at, env=env, capture_output=True)
        return told, hashes

    # Two at a time: each has a daemon and a chip's work of its own.
    with ThreadPoolExecutor(2) as pool: all_of = dict(zip(("starter", "bare", "quiet", "loud"), pool.map(dressed, ("starter", "bare", "quiet", "loud"))))
    for told, _ in all_of.values(): print("\n".join(told))
    ways = {n: h for n, (_, h) in all_of.items()}
    same = None not in ways["bare"] and len(ways["bare"]) >= 5 and all(h == ways["bare"] for h in ways.values())
    print(f"   {'ok' if same else 'NO'}: the world is the same with every dress and with none: {ways['bare'] if same else ways}")
    if not same: red.append("the world is the same with every dress and with none")
    if red: print(f"kept: {base}\nRED: {len(red)} did not hold: {red[0]}"); return 1
    shutil.rmtree(base)
    print(f"GREEN: one yard in three dresses and in none, the same world to the last bit{'' if MAC else '; no picture was made, for that wants a Mac'}{f', pictures in {kept}' if '--keep' in a else ''}"); return 0


if __name__ == "__main__": sys.exit(main(sys.argv[1:]))
