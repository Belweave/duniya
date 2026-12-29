#!/usr/bin/env python3
"""Plants one fault at a time in the page's own JavaScript, where the fingers of a phone come in, and shows that `touch.py --page` says so in the words named.

  touch_plant.py KART_PAGE TILES_PAGE     pages of the two trial games that are built already (`duniya page` in a folder that `touch.py` made); they are not changed
Two at a time; each takes half a minute. The last line is `planted=N caught=N survived=0` when every fault was caught, and then the exit is 0."""
import os, shutil, subprocess, sys, tempfile
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

HERE = Path(__file__).resolve().parent
PLANTS = [
    ("kart", "a call takes no finger away", "      on(window, 'blur', lose)\n", "", "a finger that a call took away"),
    ("kart", "Chrome is read as Safari", "apple = made() === 'apple', sign", "apple = !!asks(), sign", "steers to the right"),
    ("kart", "the player is asked before the game wants to know", "      wanted = wants\n", "      wanted = wants; if (!since) { since = 1; asks()?.()?.catch?.(() => {}) }\n", "has the player asked nothing"),
    ("kart", "a phone is told apart only once it was touched", "+fingers.matches]", "0]", "stand there before anything was touched"),
    ("kart", "only one finger is heard", "if (e.pointerType === 'mouse' || does && !touching.has(e.pointerId)) return\n", "if (e.pointerType === 'mouse' || !e.isPrimary || does && !touching.has(e.pointerId)) return\n", "two thumbs at once"),
    ("kart", "a second finger takes the first one's place", "    if (does > 1) touching.delete(e.pointerId); else", "    if (!does && touching.size) lose()\n    if (does > 1) touching.delete(e.pointerId); else", "two thumbs at once"),
    ("tiles", "a finger is taken in every eighth frame", "      const f = fingers.shift()\n", "      const f = (canvas.waits = (canvas.waits ?? 0) + 1) % 8 ? undefined : fingers.shift()\n", "no longer than from a mouse"),
]


def go(plant):
    game, what, find, put, words = plant
    with tempfile.TemporaryDirectory(prefix="duniya-touch-plant-") as at:
        page = Path(at) / "page"; shutil.copytree(sys.argv[1] if game == "kart" else sys.argv[2], page)
        f = next(page.glob("page.*.js")); was = f.read_text()
        if was.count(find) != 1: return what, False, f"its text is there {was.count(find)} times"
        f.write_text(was.replace(find, put))
        r = subprocess.run([sys.executable, "-B", HERE / "touch.py", "--only", game, "--page"], capture_output=True, text=True, env=dict(os.environ, DUNIYA_TOUCH_PAGE=str(page), TMPDIR=at, XDG_CACHE_HOME=""))
        no = [l.strip() for l in r.stdout.splitlines() if l.strip().startswith("NO:")]
        return what, any(words in l for l in no), " | ".join(l[:160] for l in no) or r.stdout[-300:] + r.stderr[-300:]


def main():
    if len(sys.argv) != 3 or not all((Path(p) / "index.html").is_file() for p in sys.argv[1:]): print(__doc__); return 2
    got = 0
    with ThreadPoolExecutor(2) as two:
        for what, caught, said in two.map(go, PLANTS): got += caught; print(f"{'caught  ' if caught else 'SURVIVED'} {what}: {said}", flush=True)
    print(f"planted={len(PLANTS)} caught={got} survived={len(PLANTS) - got}"); return 0 if got == len(PLANTS) else 1


if __name__ == "__main__": sys.exit(main())
