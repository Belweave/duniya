#!/usr/bin/env python3
"""Tries a page that `page.py` made, in a real browser with no window and no sound, as a visitor of a server that has it in a folder of its own.

  trying.py DIR/page [--picture FILE] [--tape TAPE] [--times]
    --picture FILE   the first picture it draws, as a PNG of the canvas's dots
    --tape TAPE      with --picture: a tape of the same game is played first, held to the hash it was saved with, and the picture is what is seen at its end
    --times          how long one frame follows the other, eight seconds at the browser's rate and eight with none, the player standing where they begin

It opens the page as it is and waits until its first frames are shown and its line of words is gone; then once more for the picture, and for each time.
Exit: 0 it plays; 1 it does not, and why; 2 a wrong word; 3 there is no browser here (DUNIYA_BROWSER names one)."""
import base64, json, re, sys, time
from pathlib import Path

sys.dont_write_bytecode = True
sys.path.insert(0, str(Path(__file__).resolve().parent))
import page
from browser import Broke, Browser, Server, Tab, found

PLAY = re.compile(r"^play\(\{ Host, \.\.\.(\{.*\}) \}\)$", re.M)
# A frame with two views and the sea can take seconds on SwiftShader. A stalled page still has a deadline.
FIRST_FRAMES = 600 if sys.platform == "linux" else 60
# Before anything of the page's own: when each frame was given to it, and how long its own work took.
WATCH = """window.gaps = []; window.busy = []; (() => { const next = requestAnimationFrame.bind(window); let since = 0
window.requestAnimationFrame = f => { const now = performance.now(); if (since) busy.push(now - since); return next(t => { const now = performance.now(); if (since) gaps.push(now - since); else window.began = now; since = now; f(t) }) } })()
"""


def play_for(t, seconds):
    """The game takes at most a tenth of a second from each frame, even on a slow software adapter."""
    if sys.platform == "linux":
        start = t.eval("gaps.length")
        t.until(f"gaps.slice({start}).reduce((s, ms) => s + Math.min(ms, 100), 0) >= {seconds * 1000}", 900)
    else: time.sleep(seconds)


def press(t, key, after=0.2):
    """A slow software frame can outlast a whole press. Let the game see each change before the next one."""
    for down, pause in ((True, 0.12), (False, after)):
        t.key(key, down)
        if not pause: continue
        if sys.platform == "linux": t.until(f"window.done || gaps.length >= {t.eval('gaps.length') + 2}")
        else: time.sleep(pause)


def testing(folder, words, files=None):
    """The page's own index.html, but with words for the program, files that are not in its folder, and what became of it left in `done`.
    Sealed anew, so that the browser forbids it what it forbids the page."""
    html, files = (Path(folder) / "index.html").read_text(), files or {}
    what = json.loads(PLAY.search(html).group(1))
    what["words"] = words
    # A tape waits for no picture, so what would come after the first is there from the start.
    if words.startswith("replay="): what["packs"].update(what.pop("later", {}))
    for n, data in files.items(): what["packs"][n] = n; what["sizes"][n] = len(data)
    html = html.replace(page.policy(html), "{policy}")
    html = PLAY.sub(lambda _: "play({ Host, ..." + json.dumps(what) + " }).then(d => { window.done = d })", html)
    return {"test.html": html.replace("{policy}", page.policy(html)).encode(), **files}


def kept(tab, name):
    text = tab.eval("(b => { let s = ''; for (let i = 0; i < b?.length; i += 8192) s += String.fromCharCode(...b.subarray(i, i + 8192)); return btoa(s) })(done.kept.get(%s))" % json.dumps(name))
    return base64.b64decode(text)


def main(a):
    given = {}
    for word in ("--picture", "--tape"):
        if word in a[1:-1]: at = a.index(word); given[word] = Path(a[at + 1]); del a[at:at + 2]
    times = "--times" in a[1:]
    if times: a.remove("--times")
    picture, tape = given.get("--picture"), given.get("--tape")
    if tape and not (picture and tape.is_file()): print(__doc__); return 2
    extra = {"t.tape": tape.read_bytes()} if tape else {}
    if len(a) != 1 or not (Path(a[0]) / "index.html").is_file(): print(__doc__); return 2
    if not found(): print("NOT TRIED: there is no browser here that can be used with no window"); return 3
    try:
        scale = ["--force-device-scale-factor=1.5"] if sys.platform == "darwin" else []
        with Browser(scale) as b, Server(a[0], testing(a[0], "replay=/packs/t.tape first" if tape else "first", extra) if picture else None, under="demos/this-one/") as s:
            t = Tab(b, s.url, WATCH)
            t.until("window.gaps?.length > 20 && document.querySelector('#says')?.hidden || document.querySelector('#says')?.classList.contains('stays')", FIRST_FRAMES)
            says = t.eval("document.querySelector('#says').hidden ? '' : document.querySelector('#says').textContent")
            if says: print(f"IT DOES NOT PLAY: {says}"); return 1
            print(f"tried {b.call('Browser.getVersion')['product']} first_picture_ms={t.eval('Math.round(began)')} at={'/' + s.url.split('/', 3)[3]}"); t.close()
            if picture:
                # Even without a tape, the first picture settles the light over 28 full-size frames on the software adapter.
                t = Tab(b, s.url + "test.html"); t.until("window.done", 600 if tape or sys.platform == "linux" else 120)
                png = kept(t, "first.png")
                if t.eval("done.code") != 0 or not png: print(f"IT DREW NOTHING: {t.eval('done.why')}"); return 1
                picture.parent.mkdir(parents=True, exist_ok=True); picture.write_bytes(png); print(f"picture {picture}")
                for line in t.said():
                    if "same_as_saved" in line: print(line)
        for rate, flags in (("at the browser's rate", []), ("with no rate", ["--disable-gpu-vsync", "--disable-frame-rate-limit"])) if times else ():
            with Browser([*scale, *flags]) as b, Server(a[0], under="demos/this-one/") as s:
                t = Tab(b, s.url, WATCH); t.until("window.gaps?.length > 60", FIRST_FRAMES)
                t.eval("gaps.length = busy.length = 0"); time.sleep(8); gaps, busy = sorted(t.eval("gaps")), sorted(t.eval("busy"))
                part = lambda all, k: all[int((len(all) - 1) * k)]
                size = t.eval("(c => c.width + 'x' + c.height)(document.querySelector('canvas'))")
                print(f"times {rate}: canvas={size} frames={len(gaps)} ms from one to the next: median={part(gaps, .5):.1f} of_100_the_worst={part(gaps, .99):.1f} longest={gaps[-1]:.1f}; the page's own work: median={part(busy, .5):.1f} of_100_the_worst={part(busy, .99):.1f}")
        return 0
    except Broke as e: print(f"IT DOES NOT PLAY: {e}"); return 1


if __name__ == "__main__": sys.exit(main(sys.argv[1:]))
