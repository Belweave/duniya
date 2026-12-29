#!/usr/bin/env python3
"""Is what a phone shows what a Mac shows? On the simulator, with no window on this Mac's screen (D-184).

  seen.py                 builds Marble and the Pump House for the simulator and for this Mac, then does what is below
  seen.py --no-build      with what lies in out/phone already

1. Ticks of both games' whole tapes are drawn with no window, at a phone's own size (2556 by 1179 dots, 1520 by 702 of them reckoned), by the simulator and by the same
   program on this Mac, and held against each other dot by dot (`TICKS` says what may differ, and why). Both take the engine's own upscale, for a simulator has no MetalFX.
2. The app is put on the simulator and plays the first 900 ticks of Marble's tape in its window: a picture for each time the display asks, each tick's hash the one written
   down, and a picture read back from the window that is lit and as large as the screen.
Pictures go to out/play/iphone. A simulator draws with this Mac's own chip: this holds the way there, and says nothing of a phone's chip or of its speed.
Planted fault, each time: the picture of another tick must be told from it.
Exit: 0 green, 1 red, 3 not run."""
import json, shutil, subprocess, sys
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

ROOT = Path(__file__).resolve().parents[3]
sys.dont_write_bytecode = True
sys.path.insert(0, str(Path(__file__).parent))
import phone, same
import dots   # pkg/page/tools: phone.py has put it on the path
from simulator import NoSimulator, Simulator, simctl

# A tick, and how far a colour may be from the Mac's in the mean, of 255. 0 is dot by dot. More is allowed where rain, steam or sparks are in the picture: their lamplight is
# reckoned in the vertex stage, and there the simulator's comparison sampler answers "in shadow" whatever the map says, so a drop is darker (measured on 29 December 2026:
# with that one question taken out all is within 3 of 255). It is a thing that the simulator says it lacks and every phone in use has. The ceilings are a third over what was measured.
TICKS = {"marble": {600: 0, 1800: 0, 3600: 0.001}, "pump-house": {900: 0.055, 4200: 0.37, 8000: 1.25}}
PLAYED = 900
PICTURES = ROOT / "out/play/iphone"


def held(a, b): return dots.apart(dots.read(a.read_bytes()), dots.read(b.read_bytes()))


def drawn(s, game, where):
    """The pictures of a game's ticks by the simulator, or by this Mac when `s` is None. Where they are, or what was said."""
    app, to = same.OUT / f"{where}/{same.GAMES[game]}.app", same.fresh(f"seen-{where}-{game}", ROOT / f"examples/{game}/tapes/whole-game.tape")
    words, program = f"replay=a.tape own pictures={','.join(map(str, TICKS[game]))}", app / phone.program_of(app)
    if s: r = s.run(program, words, DUNIYA_SAVES=str(to))
    else: r = subprocess.run([program], capture_output=True, text=True, timeout=600, env=dict(DUNIYA_WORDS=words, DUNIYA_SAVES=str(to), HOME=str(to)))
    return to if r.stdout.endswith("ended code=0\n") and "check=FAIL" not in r.stdout else r.stdout + r.stderr


def played(s, bad):
    """The app in its window, by the tape."""
    app = same.OUT / "simulator/Marble.app"
    name = phone.plistlib.loads((app / "Info.plist").read_bytes())["CFBundleIdentifier"]
    simctl("install", s.id, app)
    home = Path(simctl("get_app_container", s.id, name, "data").stdout.strip()) / "Documents"
    home.mkdir(exist_ok=True)
    for f in home.iterdir(): f.unlink()
    shutil.copyfile(ROOT / "examples/marble/tapes/whole-game.tape", home / "a.tape")
    r = simctl("launch", "--console-pty", "--terminate-running-process", s.id, name, env={"DUNIYA_WORDS": f"window replay=a.tape ticks={PLAYED} pictures={PLAYED // 2}"}, need=False, timeout=180)
    said = (home / "run.txt").read_text() if (home / "run.txt").exists() else ""
    if not said.endswith("ended code=0\n"): bad.append(f"the app in its window did not come to its end: {said[-300:]}{r.stdout[-300:]}"); return
    got, want = {int(t): h for t, h in same.rows((home / "replay.log").read_text())}, dict((int(t), h) for t, h in same.rows((ROOT / "examples/marble/tapes/whole-game.hashes").read_text()))
    off = [t for t, h in want.items() if t <= PLAYED and got.get(t) != h]
    if off or max(got) != PLAYED: bad.append(f"in the window tick {off[0] if off else max(got)} is another than was written down")
    told = json.loads((home / "pace.json").read_text())
    if told["frames"] < PLAYED - 2: bad.append(f"the window took {told['frames']} pictures of {PLAYED}")
    shot = home / f"window-{PLAYED // 2}.png"
    if f"picture {shot.name} check=ok" not in said: bad.append("the picture read back from the window is not lit")
    else:
        w, h, _ = dots.read(shot.read_bytes())
        if f"window={w}x{h} " not in said: bad.append(f"the window's picture is {w}x{h} and its screen is not")
        shutil.copyfile(shot, PICTURES / "marble-window.png")
    print(f"in its window: {told['frames']} pictures, {len([t for t in want if t <= PLAYED])} hashes of {PLAYED} ticks are those written down")


def main(a):
    if "--no-build" not in a:
        for m in ("props", "sounds"): subprocess.run([sys.executable, "-B", str(ROOT / f"examples/pump-house/make/{m}.py")], check=True, capture_output=True)
        made = phone.main(["--simulator", "--mac", *[str(ROOT / f"examples/{g}/app.json") for g in same.GAMES]])
        if made == 3: print("NOT RUN: this Mac has no SDK for an iPhone"); return 3
        if made: print("RED: a program for a phone was not made"); return 1
    bad = []
    PICTURES.mkdir(parents=True, exist_ok=True)
    try:
        with Simulator() as s, ThreadPoolExecutor(2) as several:
            # The simulator and this Mac draw side by side, and one game after the other: both are the same chip.
            for game in TICKS:
                theirs, ours = [f.result() for f in (several.submit(drawn, s, game, "simulator"), several.submit(drawn, None, game, "mac"))]
                if isinstance(theirs, str) or isinstance(ours, str): bad.append(f"{game} was not drawn: {(theirs if isinstance(theirs, str) else ours)[-500:]}"); continue
                for t in TICKS[game]:
                    far = held(theirs / f"tick-{t}.png", ours / f"tick-{t}.png")
                    says = f"{game}, tick {t}: {far['differ']} of {far['dots']} dots differ from the Mac's, by {far['furthest']} of 255 at most and {far['mean']:.4f} in the mean"
                    print(says)
                    if far["mean"] > TICKS[game][t]: bad.append(f"{says}, and {TICKS[game][t]} is what may be")
                    for f, by in ((theirs, "phone"), (ours, "mac")): shutil.copyfile(f / f"tick-{t}.png", PICTURES / f"{game}-{t}-{by}.png")
                first, second, *_ = TICKS[game]
                if held(theirs / f"tick-{first}.png", ours / f"tick-{second}.png")["mean"] <= 2 * max(TICKS[game].values()) + 1: bad.append(f"{game}: two ticks are not told apart")
            played(s, bad)
    except NoSimulator as e: print(f"NOT RUN: {e}"); return 3
    for b in bad: print(f"NO: {b}")
    print("RED: a phone does not show what a Mac shows" if bad else "GREEN: the simulator draws the Mac's pictures, but for the light on rain and sparks, and the app plays in its window to the Mac's hashes")
    return 1 if bad else 0


if __name__ == "__main__": sys.exit(main(sys.argv[1:]))
