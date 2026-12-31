#!/usr/bin/env python3
"""Holds a finished page to what a visitor may ask of it, in a real browser with no window (browser.py).

  page_check.py PART... --page DIR/page [--proof DIR]     DIR/page: what page.py made of a game the mouse turns, starters/hop

  load       a first and a second visit: what comes, how long until a picture, that no other server can be asked, and that no picture is held on to
  input      keys, a held mouse, the focus lost, the size changed, the menu: made up, and heard where the page tells the program
  messages   browsers and servers that cannot play the page, a chip that refuses and one that is lost: each is told why, in one sentence
  all        every part

Each line begins HELD, NOT HELD, or is a number nobody judges. Exit: 0 all held; 1 not; 2 a wrong word; 3 there is no browser here."""
import json, sys, time
from pathlib import Path

ROOT = Path(__file__).resolve().parents[3]
sys.dont_write_bytecode = True
sys.path.insert(0, str(ROOT / "pkg/page/tools"))
import trying
from trying import PLAY, WATCH, kept
from browser import Broke, Browser, Gone, Server, Tab, found

PROOF, PAGE = ROOT / "out/page-proof", None
SIZE = (1280, 800)
DENSE = ["--force-device-scale-factor=1.5"]  # then the canvas is 1920x1200, as the window is
# What the page tells the program: each event of the window as [kind, number, down], with when it was told, and how far the held mouse went.
TOLD = """window.told = []; window.went = [0, 0];
(make => { WebAssembly.instantiate = async (m, all, ...more) => {
  let memory; const env = all.env, next = env.bgpu_window_next, pointer = env.duniya_host_pointer, read = (to, n) => [...new Float64Array(memory.buffer, to >>> 0, n)]
  const ours = { ...env, bgpu_window_next: (w, to) => { const r = next(w, to); if (r) told.push([...read(to, 3), performance.now()]); return r },
    duniya_host_pointer: (w, want, to) => { const r = pointer(w, want, to), d = read(to, 2); went[0] += d[0]; went[1] += d[1]; return r } }
  const r = await make(m, { ...all, env: ours }, ...more); memory = (r.instance ?? r).exports.memory; return r } })(WebAssembly.instantiate)
"""
red = []


def held(ok, what):
    print(f"{'HELD' if ok else 'NOT HELD'} {what}", flush=True)
    if not ok: red.append(what)


def testing(words, files=None): return trying.testing(PAGE, words, files)


def load(browser):
    def visit(tab, name, go):
        before = len(tab.events("Network.loadingFinished")); go(); tab.until("window.gaps?.length > 2 && document.querySelector('#says').hidden", 60)
        came = [m["params"]["encodedDataLength"] for m in tab.events("Network.loadingFinished")[before:]]
        took = tab.eval("({ picture: began, page: performance.getEntriesByType('navigation')[0].domInteractive, files: Math.max(...performance.getEntriesByType('resource').map(r => r.responseEnd)) })")
        print(f"     {name}: {sum(came):,} bytes came; the files were there after {took['files']:.0f} ms, the first picture was asked for after {took['picture']:.0f} ms")
        return sum(came)
    with Server(PAGE) as s, Server(PAGE) as other:
        t = Tab(browser, "about:blank", WATCH)
        first = visit(t, "first visit", lambda: t.call("Page.navigate", {"url": s.url}))
        second = visit(t, "second visit", lambda: t.call("Page.navigate", {"url": s.url}))
        held(second < first / 50, f"load: a second visit fetches next to nothing ({second:,} bytes for {first:,})")
        asked = {u for u in t.asked_for() if not u.startswith(("data:", "about:"))}
        held(asked and all(u.startswith(s.url) for u in asked), f"load: only the page's own server was asked ({len(asked)} addresses)")
        refused = t.eval(f"fetch('{other.url}index.html').then(() => 'it came', e => 'refused')")
        held(refused == "refused" and t.eval("fetch('index.html').then(r => r.ok)"), f"load: the browser may ask no other server: {refused}")
        def textures():
            t.call("HeapProfiler.collectGarbage")
            of = t.call("Runtime.evaluate", {"expression": "GPUTexture.prototype"})["result"]["objectId"]
            return t.call("Runtime.callFunctionOn", {"objectId": t.call("Runtime.queryObjects", {"prototypeObjectId": of})["objects"]["objectId"], "functionDeclaration": "function () { return this.length }", "returnByValue": True})["result"]["value"]
        n, before = t.eval("gaps.length"), textures(); time.sleep(3); more, after = t.eval("gaps.length") - n, textures()
        held(more > 100 and after - before < 10, f"load: a picture that was shown is let go of: {before} textures, and {after} after {more} more frames"); t.close()
    with Server(PAGE) as s:  # A new server is a new address: nothing of it is kept.
        t = Tab(browser, "about:blank", WATCH)
        t.call("Network.emulateNetworkConditions", {"offline": False, "latency": 40, "downloadThroughput": 25e6 / 8, "uploadThroughput": 5e6 / 8})
        visit(t, "first visit, held to 25 Mbit/s and 40 ms", lambda: t.call("Page.navigate", {"url": s.url})); t.close()


def leave(t):
    """By the pause menu: Escape, down to its last entry, and take it."""
    for key in ("Escape", "ArrowDown", "ArrowDown", "Enter"): t.key(key, True); time.sleep(0.15); t.key(key, False); time.sleep(0.15)
    t.until("window.done", 20)


def inputs(browser):
    with Server(PAGE, testing("keep")) as s:
        t = Tab(browser, s.url + "test.html", WATCH + TOLD)
        t.until("window.gaps?.length > 20", 60)
        rest = lambda: time.sleep(0.35)
        t.key("w", True); time.sleep(0.5); t.key("w", False); rest()
        t.mouse("mousePressed", 600, 400, button="left", clickCount=1); t.mouse("mouseReleased", 600, 400, button="left", clickCount=1)
        t.until("document.pointerLockElement !== null", 5)
        time.sleep(0.1)  # the page is told of it a moment later
        t.key("w", True); time.sleep(0.1)
        for i in range(1, 11): t.mouse("mouseMoved", 600 + 20 * i, 400 + 5 * i); time.sleep(0.02)
        time.sleep(0.1); t.key("w", False); rest()
        # The focus goes and no key is ever said to be up. Then the key is still held when the focus is back: it is pressed anew only by the hand.
        t.key("d", True); time.sleep(0.3); t.eval("dispatchEvent(new Event('blur'))"); time.sleep(0.6); t.key("d", False); rest()
        t.key("a", True); time.sleep(0.3); t.key("Meta", True, "MetaLeft", modifiers=4); t.key("Meta", False, "MetaLeft"); time.sleep(0.6); t.key("a", False); rest()
        canvas = "(c => [c.width, c.height])(document.querySelector('canvas'))"
        t.key("s", True); time.sleep(0.2); was, n = t.eval(canvas), t.eval("gaps.length")
        t.resize((1000, 700)); time.sleep(0.3); small = t.eval(canvas); t.resize(SIZE); time.sleep(0.3); back, more = t.eval(canvas), t.eval("gaps.length") - n
        t.key("s", False); rest()
        held(was == back == [1920, 1200] and small == [1500, 1050] and more > 15, f"input: the picture has the canvas's dots while its size is changed: {was} {small} {back}, {more} frames meanwhile")
        keys = [(chr(int(n) - 256), int(down), when) for kind, n, down, when in t.eval("told") if kind == 3 and 320 < n < 350]; went = t.eval("went")
        leave(t)
        says, wrong = t.eval("document.querySelector('#says').textContent"), t.eval("done.wrong")
        t.close()
    held("ended" in says and wrong == 0, f"input: the menu that Escape opens ends the game, and the page says so: {says!r}; the chip was told nothing wrong ({wrong})")
    held([k[:2] for k in keys] == [(k, d) for k in "WWDAS" for d in (1, 0)], f"input: W, W, D, A and S go down and up in that order and once each: {' '.join(k + '-+'[d] for k, d, _ in keys)}")
    held(went == [200, 50], f"input: 200 points to the right and 50 down turn the look by {went}")
    if len(keys) == 10:
        stood = lambda i: keys[i + 1][2] - keys[i][2]
        held(200 < stood(4) < 550, f"input: D is let go when the focus goes: after {stood(4):.0f} ms, and 900 and more if it stuck")
        held(200 < stood(6) < 550, f"input: A is let go when Command is, for which no other sign comes: after {stood(6):.0f} ms")


def messages(browser):
    what = json.loads(PLAY.search((PAGE / "index.html").read_text()).group(1)); pack = next(iter(what["packs"]))
    cases = [
        ("a browser with no WebGPU", "Object.defineProperty(Navigator.prototype, 'gpu', { get() {} })", {}, "no WebGPU"),
        ("a browser with no JSPI", "delete WebAssembly.Suspending", {}, "JSPI"),
        ("a browser that may use no chip", "GPU.prototype.requestAdapter = async () => null", {}, "no graphics chip"),
        ("a page that did not come over https", "Object.defineProperty(window, 'isSecureContext', { value: false })", {}, "https"),
        ("a file that is not on the server", "", {pack: None}, "did not come: the server says 404"),
        ("a file that is cut short", "", {pack: (PAGE / pack).read_bytes()[:-5]}, "only in part"),
    ]
    for name, first, files, wants in cases:
        with Server(PAGE, files) as s:
            t = Tab(browser, s.url, first)
            try: t.until("document.querySelector('#says')?.classList.contains('stays')", 20); says = t.eval("document.querySelector('#says').textContent")
            except Broke as e: says = str(e)
            held(wants in says and says.count(". ") <= 1 and t.eval("!document.querySelector('#says').hidden && !document.querySelector('canvas')"), f"messages: {name}: {says!r}")
            t.close()
    # The chip refuses something in the middle of a run: the game ends, what was played is kept, and one sentence says why.
    with Server(PAGE, testing("keep")) as s:
        t = Tab(browser, s.url + "test.html", WATCH + ";(ask => { GPUAdapter.prototype.requestDevice = async function (...a) { return window.chip = await ask.apply(this, a) } })(GPUAdapter.prototype.requestDevice)")
        t.until("window.chip && window.gaps?.length > 20", 60)
        t.eval("chip.createBuffer({ size: 16, usage: GPUBufferUsage.MAP_READ | GPUBufferUsage.STORAGE }), 0")
        try: t.until("window.done", 10)
        except Broke: held(False, "messages: the chip refuses a part of the frame, and the program goes on as if nothing were"); t.close(); return lost_late(browser)
        says, tape = t.eval("document.querySelector('#says').textContent"), kept(t, "session.tape")
        held("refused a part of the picture" in says and says.count(". ") <= 1 and len(tape) > 28, f"messages: the chip refuses a part of the frame: {says!r}, and {len(tape)} bytes of the session are kept"); t.close()
    lost_late(browser)


def lost_late(browser):
    """The same made up, at the worst moment: the page hears of it while a frame that it asked for is on its way."""
    late = """(ask => { GPUAdapter.prototype.requestDevice = async function (...a) { const d = await ask.apply(this, a); Object.defineProperty(d, 'lost', { value: new Promise(r => window.lose = r) }); return d } })(GPUAdapter.prototype.requestDevice);
;(next => { window.requestAnimationFrame = f => { if (window.now) { window.now = false; lose({ reason: 'unknown', message: 'made up' }) } return next(f) } })(requestAnimationFrame.bind(window))
"""
    with Server(PAGE) as s:
        t = Tab(browser, s.url, late + WATCH); t.until("window.gaps?.length > 20", 60)
        t.eval("window.now = true, 0"); time.sleep(0.5)
        says, n = t.eval("document.querySelector('#says').hidden ? '' : document.querySelector('#says').textContent"), t.eval("gaps.length"); time.sleep(0.3)
        held("graphics chip was taken away" in says and t.eval("gaps.length") == n, f"messages: the chip is lost while a frame is on its way: {says!r}"); t.close()


def lost():
    """The chip's process ends, as it does when a driver breaks. A browser whose chip goes may end itself, which was seen once: then once more, with another."""
    try: lost_once()
    except Gone as e: print(f"     {e}; once more with another"); lost_once()


def lost_once():
    """In a browser of its own: the others would lose theirs."""
    with Browser(DENSE) as b, Server(PAGE) as s:
        t = Tab(b, s.url, WATCH); t.until("window.gaps?.length > 20", 60)
        try: b.call("Browser.crashGpuProcess", limit=5)
        except Gone: raise
        except Broke: pass
        try: t.until("document.querySelector('#says')?.classList.contains('stays')", 20)
        except Gone: raise
        except Broke as e: print(e)
        says = t.eval("document.querySelector('#says').hidden ? '' : document.querySelector('#says').textContent")
        time.sleep(0.3); n = t.eval("gaps.length"); time.sleep(0.3)
        held("graphics chip was taken away" in says and t.eval("gaps.length") == n, f"messages: the chip is lost while it runs: {says!r}")


def main(a):
    global PAGE, PROOF
    parts = []
    while a:
        w = a.pop(0)
        if w == "--page": PAGE = Path(a.pop(0)).resolve()
        elif w == "--proof": PROOF = Path(a.pop(0)).resolve()
        elif w == "all": parts += ["load", "input", "messages"]
        elif w in ("load", "input", "messages"): parts.append(w)
        else: print(__doc__); return 2
    if not parts or not PAGE: print(__doc__); return 2
    if not found(): print("NOT RUN: there is no browser here that can be used with no window (DUNIYA_BROWSER names one)"); return 3
    PROOF.mkdir(parents=True, exist_ok=True)
    shared = {"load": load, "input": inputs, "messages": messages}
    with Browser(DENSE) as b:
        print(f"browser: {b.call('Browser.getVersion')['product']}, with no window")
        for p in parts:
            try: shared[p](b)
            except (Broke, AssertionError) as e: held(False, f"{p}: {e}")
    if "messages" in parts:
        try: lost()
        except Broke as e: held(False, f"messages: {e}")
    print(f"{'RED: ' + str(len(red)) + ' did not hold' if red else 'GREEN'}: {' '.join(parts)}")
    return 1 if red else 0


if __name__ == "__main__": sys.exit(main(sys.argv[1:]))
