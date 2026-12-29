#!/usr/bin/env python3
"""What stands on a page before its game begins, in a real browser with no window: the game's own marks while it waits for a click, a front of its own before the first
picture, or nothing; and whether the mouse is taken. What the game draws is looked for in the picture, by pale dots where its words lie.

  front_check.py --mouse DIR/page --none DIR/page [--pictures DIR]
    --mouse   a page whose game the mouse turns: a new game's
    --none    one of a game with `mouse: 0.0`: examples/marble

Each line begins HELD or NOT HELD. Exit: 0 all held; 1 not; 2 a wrong word; 3 there is no browser."""
import base64, re, sys, time
from pathlib import Path

sys.dont_write_bytecode = True
sys.path.insert(0, str(Path(__file__).resolve().parent))
import page, trying
from browser import Broke, Browser, Server, Tab, found

red = []
# One that has nothing in common with the engine's own line: it is there while the page loads, with a bar of its own, and has a button.
OWN = """<style>
  body { background: #f3e9d2; color: #2b1d0e } #says { opacity: 0 }
  #front { display: grid; place-content: center; justify-items: center; gap: 2vh; font: italic 9vmin/1 Georgia, serif; background: #f3e9d2 }
  #front i { width: calc(40vmin * var(--loaded, 0)); height: 3px; background: #b3401f }
  #front button { pointer-events: auto; visibility: hidden; font: inherit; font-size: 4vmin; color: #b3401f; background: none; border: 0; border-bottom: 1px solid }
  body[data-now=ready] #front { background: #f3e9d2aa } body[data-now=ready] #front i { visibility: hidden } body[data-now=ready] #front button { visibility: visible }
</style>A yard at night<i></i><button>go in</button>"""


def held(ok, what):
    print(f"{'HELD' if ok else 'NOT HELD'} {what}", flush=True)
    if not ok: red.append(what)


def fronted(folder, front):
    """The page's own index.html with another front, sealed anew."""
    html = (Path(folder) / "index.html").read_text(); html = html.replace(page.policy(html), "{policy}")
    html = re.sub(r'<div id="front">.*?</div>', lambda _: f'<div id="front">{front}</div>', html, count=1, flags=re.S)
    return html.replace("{policy}", page.policy(html)).encode()


SEEN = "(q => { const e = document.querySelector(q); return !!e && e.checkVisibility({ visibilityProperty: true }) })"
READY = "document.body.dataset.now === 'ready' && window.gaps?.length > 5"


def main(a):
    given = dict(zip(a[::2], map(Path, a[1::2])))
    if len(a) % 2 or not {"--mouse", "--none"} <= set(given) or set(given) - {"--mouse", "--none", "--pictures"}: print(__doc__); return 2
    if not found(): print("NOT TRIED: there is no browser here that can be used with no window"); return 3
    pictures = given.get("--pictures")
    if pictures: pictures.mkdir(parents=True, exist_ok=True)
    def shot(t, name):
        if pictures: (pictures / f"{name}.png").write_bytes(base64.b64decode(t.call("Page.captureScreenshot", {"format": "png"})["data"]))
    def click(t, x=600, y=300): t.mouse("mousePressed", x, y, button="left", clickCount=1); t.mouse("mouseReleased", x, y, button="left", clickCount=1); time.sleep(0.4)
    now = lambda t: t.eval("document.body.dataset.now")
    try:
        with Browser() as b, Server(given["--mouse"], {"own.html": fronted(given["--mouse"], OWN)}) as s, Server(given["--none"]) as other:
            # Where the new game's words lie, at the foot, and Marble's, near the top: x, y, width, height of a page of 1280 by 800.
            FOOT, TOP = (320, 700, 640, 80), (320, 90, 640, 110)
            def pale(t, at):
                png = t.call("Page.captureScreenshot", {"format": "png", "clip": dict(zip(("x", "y", "width", "height"), at), scale=1)})["data"]
                return t.eval("""(async p => { const i = new Image(); i.src = 'data:image/png;base64,' + p; await i.decode(); const c = document.createElement('canvas'); c.width = i.width; c.height = i.height
                  const g = c.getContext('2d'); g.drawImage(i, 0, 0); const d = g.getImageData(0, 0, c.width, c.height).data; let n = 0; for (let k = 0; k < d.length; k += 4) if (d[k] > 205 && d[k + 1] > 200 && d[k + 2] > 180) n++; return n })('%s')""" % png)
            t = Tab(b, s.url, trying.WATCH); t.until(READY); time.sleep(0.5); there = pale(t, FOOT); shot(t, "words-ready")
            held(there > 400 and t.eval("document.body.innerText.trim()") == "Notices" and t.eval("document.elementFromPoint(640, 740).tagName") == "CANVAS", f"front: before the first click the game's own words are in its picture ({there} pale dots), and the page has put nothing over it")
            click(t); gone = pale(t, FOOT); shot(t, "words-playing")
            held(now(t) == "playing" and gone < there / 8 and t.eval("document.pointerLockElement !== null"), f"front: the first click takes the words away ({gone} pale dots), and takes the mouse in a game that it turns")
            t.eval("document.exitPointerLock()"); time.sleep(0.4)
            held(pale(t, FOOT) < there / 8, "front: when the mouse is let go they do not come back over the game"); t.close()
            t = Tab(b, s.url, trying.WATCH); t.until(READY); t.key("w", True); time.sleep(0.4); t.key("w", False)
            held(now(t) == "playing" and pale(t, FOOT) < there / 8, "front: a key begins it too"); t.close()
            t = Tab(b, other.url, trying.WATCH); t.until(READY); time.sleep(0.5); there = pale(t, TOP); shot(t, "marble-ready"); click(t); gone = pale(t, TOP); shot(t, "marble-playing")
            held(now(t) == "playing" and not t.eval("document.pointerLockElement !== null") and gone < there / 2, f"front: a game with `mouse: 0.0` is not asked for the mouse; its words go at the click ({there} and then {gone} pale dots)"); t.close()
            t = Tab(b, s.url + "own.html", trying.WATCH + "document.addEventListener('DOMContentLoaded', () => { window.early = document.querySelector('#front').checkVisibility() })\n")
            t.until(READY); shot(t, "own-ready"); x, y = t.eval("(r => [r.x + r.width / 2, r.y + r.height / 2])(document.querySelector('#front button').getBoundingClientRect())")
            was = t.eval("[early, getComputedStyle(document.body).getPropertyValue('--loaded').trim()]"); held(was == [True, "1.000"], f"front: one of the game's own is there from the first moment, and is told how much has come: {was}")
            click(t, x, y); shot(t, "own-playing")
            held(now(t) == "playing" and t.eval("document.activeElement.tagName") == "CANVAS" and t.eval("document.pointerLockElement !== null") and not t.eval(SEEN + "('#front')"), "front: its own button begins the game")
            held(not [l for l in t.said() if "STOPPED" in l] and not t.events("Runtime.exceptionThrown"), "front: nothing went wrong meanwhile")
    except Broke as e: held(False, f"front: {e}")
    print("RED: " + "; ".join(r[:90] for r in red) if red else "GREEN: front")
    return 1 if red else 0


if __name__ == "__main__": sys.exit(main(sys.argv[1:]))
