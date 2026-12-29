#!/usr/bin/env python3
"""The yard of `yard/` beside this: every word of the look, said from a new game's own files and nothing else. It is made as a stranger makes a game,
loaded, looked at from some places, by day and by night, and its tape is played again; with --page it is made into a page and tried in a browser.

  yard.py [--keep DIR] [--app] [--page] [--times]
    --keep DIR   the pictures go there (else to a scratch folder that is removed when all held)
    --app        also as an app of its own: the tape's hash, and whether the game's picture files are in it
    --page       also in a browser with no window (DUNIYA_BROWSER names one): the tape's hash, and its picture against this machine's
    --times      with --page: how long one frame of the page follows the other. Under tools/quiet.sh run only

DUNIYA_BIN names a program that is built already; without it bin/duniya of this folder is taken. No window, no sound. It wants a Mac.
The last line is GREEN or RED. Exit: 0 all held, 1 not, 2 it could not be begun."""
import json, os, shutil, struct, subprocess, sys, tempfile, zlib
from pathlib import Path

ROOT = Path(__file__).resolve().parents[3]
PROGRAM = Path(os.environ.get("DUNIYA_BIN") or ROOT / "bin/duniya")
VIEWS = {"pool": "from:-1.6,1.7,-1.8:at:0.6,0.6,4.6", "room": "from:8.2,1.6,8.2:at:5.6,1.0,4.0", "glass": "from:0.2,1.6,5.6:at:1.9,1.3,8.5", "paints": "from:4.7,1.7,-0.2:at:5.4,0.55,2.4", "fire": "from:-4.2,1.5,-3.4:at:-6.0,0.9,0.4", "face": "from:1.45,1.62,-2.75:at:1.9,1.55,-1.6"}
red = []


def hold(what, is_so, more=""):
    print(f"   {'ok' if is_so else 'NO'}: {what}{'' if is_so else ' -- ' + str(more)[:900]}", flush=True)
    if not is_so: red.append(what)
    return is_so


def png(path, w, h, at):
    """A picture made by rule, so that nobody's is needed: `at` gives red, green and blue for a dot, from the top left."""
    rows = b"".join(b"\0" + bytes(c for x in range(w) for c in at(x, y)) for y in range(h))
    part = lambda k, d: struct.pack(">I", len(d)) + k + d + struct.pack(">I", zlib.crc32(k + d))
    path.write_bytes(b"\x89PNG\r\n\x1a\n" + part(b"IHDR", struct.pack(">IIBBBBB", w, h, 8, 2, 0, 0, 0)) + part(b"IDAT", zlib.compress(rows)) + part(b"IEND", b""))


def plate(folder):
    """A painted plate with a raised cross: green over red, so that one sees which way up it lies; its lean and its roughness."""
    folder.mkdir(parents=True, exist_ok=True)
    n = 256
    def cross(x, y): return min(max((34 - min(abs(x - n / 2), abs(y - n / 2))) / 8, 0), 1)
    png(folder / "plate.png", n, n, lambda x, y: (225, 225, 215) if cross(x, y) > 0.5 else ((60, 130, 80) if y < n / 2 else (170, 50, 40)))
    def lean(x, y):
        dx, dy = cross(x - 1, y) - cross(x + 1, y), cross(x, y - 1) - cross(x, y + 1)
        k = 1 / (1 + (dx * 3) ** 2 + (dy * 3) ** 2) ** 0.5
        return [int(round(127.5 + 127.5 * c)) for c in (dx * 3 * k, -dy * 3 * k, k)]
    png(folder / "plate-normal.png", n, n, lean)
    png(folder / "plate-rough.png", n, n, lambda x, y: (60,) * 3 if cross(x, y) > 0.5 else (190,) * 3)
    (folder / "credits.txt").write_text("plate.png, plate-normal.png, plate-rough.png: made by a rule in the engine's pkg/looks/tools/yard.py, on the engine's own terms.\n")


def apart(a, b):
    """How far two pictures of one size are apart in the mean, of 255; on small copies."""
    dots = lambda f: subprocess.run(["ffmpeg", "-loglevel", "error", "-i", f, "-vf", "scale=96:60:flags=area", "-f", "rawvideo", "-pix_fmt", "rgb24", "-"], capture_output=True, check=True).stdout
    x, y = dots(a), dots(b)
    return sum(abs(p - q) for p, q in zip(x, y)) / len(x)


def main(a):
    if sys.platform != "darwin": print("NOT RUN: a lit picture wants a Mac"); return 0
    if not PROGRAM.is_file(): print(f"RED: there is no {PROGRAM}: build it, or name one in DUNIYA_BIN"); return 2
    base = Path(tempfile.mkdtemp(prefix="duniya-looks-", dir=os.environ.get("XDG_CACHE_HOME") or None)).resolve()
    kept = Path(a[a.index("--keep") + 1]).resolve() if "--keep" in a else base / "pictures"
    kept.mkdir(parents=True, exist_ok=True)
    env, at = dict(os.environ, DUNIYA_QUIET_S="120"), base / "yard"

    def do(line):
        r = subprocess.run(["./duniya", *line.split(), "--json"], cwd=at, env=env, capture_output=True, text=True)
        try: q = json.loads(r.stdout)
        except ValueError: q = {"ok": False, "error": r.stdout + r.stderr}
        hold(line, q.get("ok"), q)
        return q.get("result") or {}

    def looked(line, name):
        lit = do(line).get("lit") or {}
        hold(f"{name}: {lit.get('says', '').split(';')[0]}", 8 < lit.get("mean", 0) < 190 and lit.get("burnt", 1) < (0.3 if name == "print" else 0.05), lit)
        if lit.get("full"): shutil.copy2(lit["full"], kept / f"yard-{name}.png")

    try:
        r = subprocess.run([PROGRAM, "new", "yard", "--json"], cwd=base, env=env, capture_output=True, text=True)
        if not hold("new `yard`", r.returncode == 0, r.stdout + r.stderr): return 1
        shutil.copytree(ROOT / "pkg/looks/tools/yard", at / "game/src", dirs_exist_ok=True)
        # Its state is another than the starter's, and it puts nothing on the screen: only the look is looked at.
        (at / "game/src/words.blood").unlink()
        plate(at / "pictures")
        do("load"); do("step 60")
        if red: return 1
        looked("look", "player")
        for name, view in VIEWS.items(): looked(f"look --view {view}", name)
        do("step 2 --press print"); do("step 20"); looked(f"look --view {VIEWS['pool']}", "print"); do("step 2 --press print"); do("step 20")
        do("step 2 --press day"); do("step 240"); looked("look", "night"); looked(f"look --view {VIEWS['pool']}", "night-pool")
        do("tape-save tapes/looks.tape")
        do("session-new again"); r = do("tape-run tapes/looks.tape --session again --replace")
        hold("the tape plays again to the same hash", r.get("same_as_saved") is True, r)
        if "--app" in a:
            app = do("app --tape tapes/looks.tape"); hold("the app plays the tape to the hash it was saved with", "the same hash" in app.get("tape", ""), app)
            for name in ("plate.png", "plate-normal.png", "plate-rough.png"): hold(f"the app has {name} in it", list(Path(app.get("app", "none")).rglob(name)), app)
        if "--page" in a:
            page = do("page")
            print(f"   {page.get('bytes')} bytes, {page.get('packed')} packed; {page.get('tried')}")
            r = subprocess.run([sys.executable, "-B", ROOT / "pkg/page/tools/trying.py", page.get("page", "none"), "--picture", kept / "yard-night-in-a-browser.png", "--tape", at / "tapes/looks.tape", *(["--times"] if "--times" in a else [])], capture_output=True, text=True)
            print("   " + r.stdout.strip().replace("\n", "\n   "))
            if hold("the page plays the tape to the hash it was saved with", r.returncode == 0 and "same_as_saved=true" in r.stdout, r.stdout + r.stderr):
                off = apart(kept / "yard-night.png", kept / "yard-night-in-a-browser.png")
                hold(f"its picture is this machine's: {off:.1f} of 255 apart in the mean", off < 5, off)
    finally:
        if at.exists(): subprocess.run(["./duniya", "daemon-stop"], cwd=at, env=env, capture_output=True)
        if red: print(f"kept: {base}\nRED: {len(red)} did not hold: {red[0]}")
    if red: return 1
    shutil.rmtree(base)
    print(f"GREEN: the yard has every word of the look{f', pictures in {kept}' if '--keep' in a else ''}"); return 0


if __name__ == "__main__": sys.exit(main(sys.argv[1:]))
