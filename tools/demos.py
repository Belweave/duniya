#!/usr/bin/env python3
"""Makes the demos of https://duniya.belweave.com/demos/: each a folder that any web server can show, in out/demos/NAME. `site/build.ts` takes them from there.

  demos.py [NAME ...]        makes all of them but the last two, or those that are named, and tries each in a browser with no window
  demos.py --pictures ...    the same, and lays what each draws first at site/demos/NAME.webp and NAME-small.webp, for the page that lists them

ramen-stall     examples/ramen, looked at by hand
marble          examples/marble, a small whole game with no person in it; its tape is played to the end in the browser
pump-house      examples/pump-house, a whole game; its models and sounds are made first, and its tape is played to the end in the browser
street-corner   pkg/kit/tools/corner, put into a new game
first-yard      what `duniya new` gives, as it is
low-tide        a whole game whose code is not in this repository: the folder `lantern-lock` in the folder that DUNIYA_GAMES names
home-by-dinner  the same, `dad-game`. Both are finished, and are brought to a new engine only now and then: they are made only when they are named and
                DUNIYA_GAMES is set. Each needs a tape of this version of the engine in `tapes`, which is played to the end in the browser, and a page
                carries its game's sounds now: they must be free to be given away. Their pictures at site/demos were chosen by hand: --pictures leaves them
Wants bin/duniya, wasm-ld and a browser; for pictures also cwebp. No window, no sound. Exit: 0 made and tried, 1 one does not play, 2 not made."""
import json, os, shutil, subprocess, sys, tempfile
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
OUT, SITE = ROOT / "out/demos", ROOT / "site/demos"
DEMOS = {
    "ramen-stall": ("The ramen stall", None),
    "pump-house": ("The Pump House", None),
    "marble": ("Marble", None),
    "street-corner": ("The street corner", ROOT / "pkg/kit/tools/corner"),
    "first-yard": ("The first yard", None),
    "low-tide": ("Low Tide at the Lantern Lock", None),
    "home-by-dinner": ("Home by Dinner", None),
}
# Those from outside: the folder in DUNIYA_GAMES, the tape in it, and what a player reads before the first click: these two have no mark of their own for that yet (`kit.Frame.waits`).
OUTSIDE = {"low-tide": ("lantern-lock", "tapes/whole.tape", "Click to look around with the mouse. Escape lets it go again."), "home-by-dinner": ("dad-game", "tapes/whole-game.tape", "Click to begin. Escape lets the mouse go again.")}


def run(*a, cwd=ROOT):
    r = subprocess.run([str(x) for x in a], cwd=cwd, capture_output=True, text=True)
    if r.returncode: print(r.stdout + r.stderr); print(f"RED: {' '.join(str(x) for x in a)[:200]}"); sys.exit(2 if "trying.py" not in str(a) else 1)
    return r.stdout


def manifest(name, base):
    """The app.json that `page.py` makes a page of."""
    title, level = DEMOS[name]
    if name == "ramen-stall": return ROOT / "examples/ramen/app.json"
    if name == "marble": return ROOT / "examples/marble/app.json"
    if name == "pump-house":
        for make in ("props", "sounds"): run(sys.executable, "-B", ROOT / f"examples/pump-house/make/{make}.py")
        return ROOT / "examples/pump-house/app.json"
    at = base / name
    if name in OUTSIDE: shutil.copytree(Path(os.environ["DUNIYA_GAMES"]).expanduser() / OUTSIDE[name][0], at, ignore=shutil.ignore_patterns(".*", "out", "duniya"))
    else: run(ROOT / "bin/duniya", "new", name, cwd=base)
    for f in level.glob("*.blood") if level else []: shutil.copy2(f, at / "game/src" / f.name)
    app = json.loads((at / "app.json").read_text())
    if name in OUTSIDE:
        app["page"] = {"front": "front.html"}
        (at / "front.html").write_text(f"<style>body[data-now=loading] #front {{ display: none }} #front p {{ position: absolute; bottom: 2em; width: 100%; text-align: center; text-shadow: 0 0 8px #000 }}</style><p>{OUTSIDE[name][2]}</p>")
    (at / "app.json").write_text(json.dumps({**app, "name": title, "identifier": f"com.belweave.duniya.{name}"}, indent=2))
    return at / "app.json"


def main(a):
    pictures = "--pictures" in a
    names = [n for n in a if n != "--pictures"] or [n for n in DEMOS if n not in OUTSIDE]
    if any(n not in DEMOS for n in names): print(__doc__); return 2
    if "DUNIYA_GAMES" not in os.environ and (left := [n for n in names if n in OUTSIDE]):
        print(f"left as they are, for DUNIYA_GAMES names no folder: {' '.join(left)}"); names = [n for n in names if n not in left]
    OUT.mkdir(parents=True, exist_ok=True)
    with tempfile.TemporaryDirectory(prefix="duniya-demos-") as base:
        base = Path(base).resolve()
        for name in names:
            made = base / f"{name}-page"
            app = manifest(name, base)
            print(next(l for l in run(sys.executable, "-B", ROOT / "pkg/page/tools/page.py", app, "--out", made).splitlines() if l.endswith(" all")).strip(), f"of {name}")
            png = base / f"{name}.png"
            tape = ["--tape", ROOT / f"examples/{name}/tapes/whole-game.tape"] if name in ("pump-house", "marble") else ["--tape", app.parent / OUTSIDE[name][1]] if name in OUTSIDE else []
            tried = run(sys.executable, "-B", ROOT / "pkg/page/tools/trying.py", made / "page", *(["--picture", png, *tape] if pictures or tape else []))
            print(tried.splitlines()[0])
            if tape:
                print(tried.splitlines()[-1])
                if "same_as_saved=true" not in tried: print(f"RED: {name} does not play its tape to the hash it was saved with"); return 1
            shutil.rmtree(OUT / name, ignore_errors=True); shutil.move(made / "page", OUT / name)
            if pictures and name not in OUTSIDE:
                SITE.mkdir(exist_ok=True)
                for wide, end in ((1600, ""), (800, "-small")): run("cwebp", "-quiet", "-q", "84", "-resize", wide, 0, png, "-o", SITE / f"{name}{end}.webp")
    print(f"GREEN: {len(names)} in {OUT}"); return 0


if __name__ == "__main__": sys.exit(main(sys.argv[1:]))
