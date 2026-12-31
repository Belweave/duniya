#!/usr/bin/env python3
"""What stands on a page before its game begins, in a real browser with no window: nothing, or a front of its own before the first picture; what
begins it; and whether the mouse is taken.

  front_check.py --mouse DIR/page --none DIR/page [--pictures DIR]
    --mouse   a page whose game the mouse turns: starters/hop
    --none    one of a game that it does not: starters/cards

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
            t = Tab(b, s.url, trying.WATCH); t.until(READY); time.sleep(0.5); shot(t, "ready")
            held(t.eval("document.body.innerText.trim()") == "Notices" and t.eval("document.elementFromPoint(640, 740).tagName") == "CANVAS" and not t.eval("document.pointerLockElement !== null"), "front: before the first click the page has put nothing over the game's own picture, and has not taken the mouse")
            click(t); shot(t, "playing"); held(now(t) == "playing" and t.eval("document.pointerLockElement !== null"), "front: the first click begins it, and takes the mouse in a game that it turns"); t.close()
            t = Tab(b, s.url, trying.WATCH); t.until(READY); t.key("w", True); time.sleep(0.4); t.key("w", False)
            held(now(t) == "playing", "front: a key begins it too"); t.close()
            t = Tab(b, other.url, trying.WATCH); t.until(READY); time.sleep(0.5); click(t); shot(t, "no-mouse")
            held(now(t) == "playing" and not t.eval("document.pointerLockElement !== null"), "front: a game that the mouse does not turn is not asked for the mouse"); t.close()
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
