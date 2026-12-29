#!/usr/bin/env python3
"""Holds the grey room's page against the same sources on this machine, in a real browser with no window (pkg/page/tools/browser.py).

  page_check.py PART... [--page DIR] [--twin PROGRAM]     DIR: out/page; PROGRAM: what `page.py --twin` said it made

  tapes      every tape of pkg/walk/out/page-*.tape is played in the page's module: each tick's hashes are those of its .log
  pictures   ticks 45 and 600 of the corner tape through the deferred frame, held against the twin's, dot by dot
  load       a first and a second visit: what comes, how long until a picture, that no other server can be asked, and that no picture is held on to
  input      keys, a held mouse, a pad, the focus lost, the size changed, the menu: made up, and read from the tape that was kept
  messages   browsers and servers that cannot play the page, a chip that refuses and one that is lost: each is told why, in one sentence
  times      the frames' times over the corner tape's hands, at the browser's rate and with no rate
  memory     two minutes and ten seconds of walking round: what the program, the page and the chip's process hold (not in `all`)
  all        every part but `memory`

What it leaves is in out/page-proof, or in what --proof names. Each line begins HELD, NOT HELD, or is a number nobody judges. Exit: 0 all held; 1 not; 2 a wrong word;
3 there is no browser here."""
import base64, json, math, os, re, shutil, struct, subprocess, sys, time
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

ROOT = Path(__file__).resolve().parents[3]
sys.dont_write_bytecode = True
sys.path.insert(0, str(ROOT / "pkg/page/tools"))
import dots, trying
from trying import PLAY, WATCH, kept
from browser import Broke, Browser, Gone, Server, Tab, found

OUT, PROOF, PAGE, TWIN = ROOT / "pkg/walk/out", ROOT / "out/page-proof", ROOT / "out/page", None
SIZE = (1280, 800)
DENSE = ["--force-device-scale-factor=1.5"]  # then the canvas is 1920x1200, as the window is
# A pad that nobody holds. `script` is [looks, left x, left y, right x, right y, right trigger, south]..., sixty looks a second.
PAD = """window.pad = null; navigator.getGamepads = () => [window.pad && { id: 'made up', connected: true, mapping: 'standard', timestamp: 1, axes: pad.axes, buttons: Array.from({ length: 17 }, (_, i) => ({ value: pad.down?.[i] ?? 0, pressed: !!pad.down?.[i] })) }]
window.follow = (script, again) => { const from = performance.now(), all = script.reduce((a, s) => a + s[0], 0); Object.defineProperty(window, 'pad', { get() {
  let n = (performance.now() - from) * 0.06; if (again) n %= all; for (const [looks, x, y, rx, ry, rt, south] of script) { if (n < looks) return { axes: [x, -y, rx, -ry], down: { 7: rt, 0: south } }; n -= looks } return null } }) }
"""
red = []


def held(ok, what):
    print(f"{'HELD' if ok else 'NOT HELD'} {what}", flush=True)
    if not ok: red.append(what)


def testing(words, files=None): return trying.testing(PAGE, words, files)


def differing(got, want):
    a, b = got.splitlines(), want.splitlines()
    first = next((i for i, (x, y) in enumerate(zip(a, b)) if x != y), min(len(a), len(b)) if len(a) != len(b) else None)
    return None if first is None else f"line {first + 1}: {(a[first:first + 1] or ['nothing'])[0]!r} for {(b[first:first + 1] or ['nothing'])[0]!r}"


def tapes(browser):
    def one(at):
        data = at.read_bytes()
        with Server(PAGE, testing("replay=/packs/t.tape", {"t.tape": data})) as s:
            t = Tab(browser, s.url + "test.html")
            try:
                t.until("window.done", 120)
                return at, differing(kept(t, "replay.log").decode(), at.with_suffix(".log").read_text()), [l for l in t.said() if l.startswith("replay") or "STOPPED" in l]
            except Broke as e: return at, str(e), []
            finally: t.close()
    all = sorted(OUT.glob("page-*.tape"))
    held(len(all) == 6, f"tapes: there are {len(all)} of 6")
    with ThreadPoolExecutor(3) as pool:
        for at, off, said in pool.map(one, all): held(off is None and said, f"tape {at.stem[5:]}: {'every tick as in its log; ' if off is None else off + '; '}{' '.join(said)}")


def twin(words, home):
    shutil.rmtree(home, ignore_errors=True); home.mkdir(parents=True)
    r = subprocess.run([TWIN, *words], env={"HOME": str(home), "PATH": "/usr/bin:/bin"}, capture_output=True, text=True)
    made = {f.name: f for f in home.rglob("*.png")}
    if r.returncode or not made: raise Broke(f"the twin: {(r.stdout + r.stderr)[-400:]}")
    return made


def pictures(browser):
    if not TWIN: held(False, "pictures: no --twin to hold them against"); return
    tape = OUT / "page-corner.tape"
    with Server(PAGE, testing("replay=/packs/t.tape pictures=45,600 lit", {"t.tape": tape.read_bytes()})) as s:
        t = Tab(browser, s.url + "test.html"); t.until("window.done", 90)
        drawn = {n: kept(t, f"replay-{n}.png") for n in (45, 600)}
        print("\n".join(l for l in t.said() if l.startswith(("picture", "STOPPED")))); wrong = t.eval("done.wrong"); t.close()
    held(wrong == 0, f"pictures: the chip was told nothing wrong ({wrong})")
    same, theirs = (twin([f"replay={tape}", "pictures=45,600", *w], PROOF / f"twin-{'-'.join(w)}") for w in (["lit", "own"], ["lit"]))
    for n, png in drawn.items():
        (PROOF / f"page-{n}.png").write_bytes(png)
        shutil.copyfile(same[f"replay-{n}.png"], PROOF / f"native-own-{n}.png"); shutil.copyfile(theirs[f"replay-{n}.png"], PROOF / f"native-metalfx-{n}.png")
        a, b, c = dots.read(png), *(dots.read(w[f"replay-{n}.png"].read_bytes()) for w in (same, theirs))
        d, e = dots.apart(a, b), dots.apart(a, c)
        dots.beside(PROOF / f"beside-{n}.png", [c, a], (480, 300, 960, 600))
        # One bit of a half-float on the way is a dot that is one of 255 off, and forty frames build on one another: a few hundred dots at
        # edges are further off. The next line of this table shows what another upscale does.
        held(d["by_more_than_2"] < d["dots"] / 1000 and d["mean"] < 0.01, f"picture of tick {n}, the page's against the same frame drawn natively: {d}")
        print(f"     the page's against the native one enlarged by MetalFX, not judged: {e}")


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


def ticks_of(tape):
    """What the simulation was given, tick by tick, from a tape with hands (pkg/sim/src/tape.blood)."""
    assert tape[:7] == b"DUNTAPE" and tape[7:8] in b"34"
    n, at = struct.unpack("<I", tape[8:12])[0], 28 if tape[7:8] == b"4" else 16
    return [struct.unpack("<bbBbBbbBBHHh", tape[at + 15 * i:at + 15 * i + 15]) for i in range(n)]


def stretches(ticks):
    """Each stretch in which the walker is to go one way: which way, how many ticks, and how far the look went in it (radians)."""
    out, last = [], (0, 0)
    for i, t in enumerate(ticks):
        way = tuple((v > 0) - (v < 0) for v in t[:2])
        if way != last and way != (0, 0): out.append([way, 0, i])
        if way != (0, 0): out[-1][1] += 1
        last = way
    angle = lambda a, b: math.remainder((ticks[b][10] - ticks[a][10]) * math.tau / 65536, math.tau)
    return [(w, n, angle(max(i - 1, 0), i + n - 1), (ticks[i + n - 1][11] - ticks[max(i - 1, 0)][11]) * math.tau / 65536) for w, n, i in out]


def leave(t):
    """By the pause menu: Escape, down to its last entry, and take it."""
    for key in ("Escape", "ArrowDown", "Enter"): t.key(key, True); time.sleep(0.15); t.key(key, False); time.sleep(0.15)
    t.until("window.done", 20)


def inputs(browser):
    with Server(PAGE, testing("keep")) as s:
        t = Tab(browser, s.url + "test.html", WATCH + PAD)
        t.until("window.gaps?.length > 20", 60)
        rest = lambda: time.sleep(0.35)
        front = t.eval("document.querySelector('#front p').checkVisibility()")
        t.key("w", True); time.sleep(0.5); t.key("w", False); rest()
        gone = not t.eval("document.querySelector('#front p').checkVisibility()")
        t.mouse("mousePressed", 600, 400, button="left", clickCount=1); t.mouse("mouseReleased", 600, 400, button="left", clickCount=1)
        t.until("document.pointerLockElement !== null", 5)
        time.sleep(0.1)  # the page is told of it a moment later
        held(front and gone, "input: the page's front is there until the first key, and then not")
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
        t.eval("pad = { axes: [1, 0, 0, 0], down: { 0: 1 } }, 0"); time.sleep(0.4); t.eval("pad = null"); rest()
        leave(t)
        says, wrong, tape, log = t.eval("document.querySelector('#says').textContent"), t.eval("done.wrong"), kept(t, "session.tape"), kept(t, "session.log")
        t.close()
    held("ended" in says and wrong == 0, f"input: the menu that Escape opens ends the game, and the page says so: {says!r}; the chip was told nothing wrong ({wrong})")
    ticks = ticks_of(tape); went = stretches(ticks)
    held([w for w, *_ in went] == [(0, 1), (0, 1), (1, 0), (-1, 0), (0, -1), (1, 0)], f"input: W, W, D, A, S and the stick, in that order and once each: {[w for w, *_ in went]}")
    if len(went) == 6:
        held(abs(went[1][2] + 200 * 0.0032) < 0.0005 and abs(went[1][3] + 50 * 0.0032) < 0.0005 and went[0][2] == 0, f"input: 200 points to the right and 50 down turn the look by {went[1][2]:.4f} and {went[1][3]:.4f}")
        held(12 <= went[2][1] <= 32, f"input: D is let go when the focus goes: {went[2][1]} ticks, and 54 and more if it stuck")
        held(12 <= went[3][1] <= 32, f"input: A is let go when Command is, for which no other sign comes: {went[3][1]} ticks")
        south = {t[9] for t in ticks if t[0] == 127 and t[1] == 0}
        held(any(b for b in south), f"input: the pad's stick goes all the way with its button down: {sorted(south)}")
    (PROOF / "session.tape").write_bytes(tape); (PROOF / "session.log").write_bytes(log)
    native([PROOF / "session.tape"], log.decode())


def native(at, log):
    """The session a page kept, played by the program on this machine."""
    if not TWIN: return
    home = PROOF / "twin-session"; shutil.rmtree(home, ignore_errors=True); home.mkdir(parents=True)
    subprocess.run([TWIN, f"replay={at[0]}"], env={"HOME": str(home), "PATH": "/usr/bin:/bin"}, capture_output=True)
    other = next(iter(home.rglob("replay.log")), None)
    off = differing(log, other.read_text()) if other else "it was not played"
    held(off is None and len(log.splitlines()) > 200, f"input: the session that was played in the page, played natively: {off or f'every tick the same, {len(log.splitlines()) - 2} of them'}")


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
    # The chip refuses something in the middle of a run: the small renderer goes on, in the same session.
    with Server(PAGE, testing("keep")) as s:
        t = Tab(browser, s.url + "test.html", WATCH + PAD + "(ask => { GPUAdapter.prototype.requestDevice = async function (...a) { return window.chip = await ask.apply(this, a) } })(GPUAdapter.prototype.requestDevice)")
        t.until("window.gaps?.length > 20", 60)
        t.eval("chip.createBuffer({ size: 16, usage: GPUBufferUsage.MAP_READ | GPUBufferUsage.STORAGE }), 0")
        time.sleep(1.5); n = t.eval("gaps.length"); time.sleep(0.5); more = t.eval("gaps.length") - n
        note = [l for l in t.said() if l.startswith("NOTE")]
        leave(t)
        held(len(note) == 1 and "small renderer" in note[0] and more > 10 and t.eval("done.code") == 0, f"messages: the chip refuses a part of the frame: {note}, and {more} frames in the half second after"); t.close()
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


def pad_script(name):
    """A script of `host.PadScript` as `follow` takes it."""
    out = []
    for line in (ROOT / f"pkg/walk/tapes/{name}.pad").read_text().splitlines():
        words = line.split("#")[0].split()
        if not words: continue
        pair = lambda w: next(([float(v) for v in x.split("=")[1].split(",")] for x in words if x.startswith(w + "=")), [0, 0])
        out.append([int(words[0]), *pair("left"), *pair("right"), pair("rt")[0], int("south" in words)])
    return out


def times():
    script = pad_script("corner"); long = sum(s[0] for s in script) / 60
    middle = lambda a, p: sorted(a)[min(len(a) - 1, int(len(a) * p))]
    for name, flags in (("at the browser's rate", []), ("with no rate", ["--disable-gpu-vsync", "--disable-frame-rate-limit"])):
        with Browser(DENSE + flags) as b, Server(PAGE) as s:
            t = Tab(b, s.url, WATCH + PAD); t.until("window.gaps?.length > 60", 60)
            t.eval(f"gaps.length = busy.length = 0, follow({json.dumps(script)})"); time.sleep(long)
            gaps, busy = t.eval("gaps"), t.eval("busy"); t.close()
        print(f"     times, {name}: {len(gaps)} frames in {long:.0f} s; from one to the next, ms: median {middle(gaps, .5):.1f}, 95 of 100 {middle(gaps, .95):.1f}, 99 of 100 {middle(gaps, .99):.1f}, worst {max(gaps):.1f}; "
              f"over 20 ms: {sum(g > 20 for g in gaps)}; the page's own work in each: median {middle(busy, .5):.1f}, 99 of 100 {middle(busy, .99):.1f}")
        if not flags: held(len(gaps) > 50 * long, f"times: more than 50 frames a second at the browser's rate ({len(gaps) / long:.0f})")


def memory(seconds=130):
    grab = "(make => { WebAssembly.instantiate = async (...a) => { const r = await make(...a); window.program = r.instance ?? r; return r } })(WebAssembly.instantiate)\n"
    with Browser(DENSE) as b, Server(PAGE) as s:
        t = Tab(b, s.url, WATCH.replace("gaps.push(now - since)", "gaps[0] = (gaps[0] || 0) + 1").replace("busy.push(now - since)", "0") + PAD + grab)
        t.until("window.gaps?.[0] > 60", 60); t.eval(f"follow({json.dumps(pad_script('round'))}, true)")
        began, rows = time.monotonic(), []
        while True:
            t.call("HeapProfiler.collectGarbage")
            ps = {p["type"]: p["id"] for p in b.call("SystemInfo.getProcessInfo")["processInfo"] if p["type"] == "GPU"}
            rss = int(subprocess.run(["ps", "-o", "rss=", "-p", str(ps["GPU"])], capture_output=True, text=True).stdout) / 1024
            rows.append((time.monotonic() - began, t.eval("program.exports.memory.buffer.byteLength") / 1048576, t.call("Runtime.getHeapUsage")["usedSize"] / 1048576, rss, t.eval("gaps[0]")))
            print("     memory after %3.0f s: the program's %.1f MB, the page's objects %.2f MB, the chip's process %.0f MB; %d frames" % rows[-1], flush=True)
            if rows[-1][0] > seconds: break
            time.sleep(10)
        t.close()
    settled = next(r for r in rows if r[0] > 20); last = rows[-1]
    held(last[1] - settled[1] <= 4 and last[2] - settled[2] < 1 and last[3] - settled[3] < 40 and last[4] > seconds * 40,
         f"memory: from {settled[0]:.0f} s to {last[0]:.0f} s the program's grew by {last[1] - settled[1]:.1f} MB (it keeps some 450 bytes a tick, natively too), the page's objects by {last[2] - settled[2]:.2f} MB, the chip's process by {last[3] - settled[3]:.0f} MB")


def main(a):
    global PAGE, TWIN, PROOF
    parts = []
    while a:
        w = a.pop(0)
        if w == "--page": PAGE = Path(a.pop(0)).resolve()
        elif w == "--twin": TWIN = a.pop(0)
        elif w == "--proof": PROOF = Path(a.pop(0)).resolve()
        elif w == "all": parts += ["tapes", "pictures", "load", "input", "messages", "times"]
        elif w in ("tapes", "pictures", "load", "input", "messages", "times", "memory"): parts.append(w)
        else: print(__doc__); return 2
    if not parts: print(__doc__); return 2
    if not found(): print("NOT RUN: there is no browser here that can be used with no window (DUNIYA_BROWSER names one)"); return 3
    PROOF.mkdir(parents=True, exist_ok=True)
    shared = {"tapes": tapes, "pictures": pictures, "load": load, "input": inputs, "messages": messages}
    if any(p in shared for p in parts):
        with Browser(DENSE) as b:
            print(f"browser: {b.call('Browser.getVersion')['product']}, with no window")
            for p in parts:
                if p not in shared: continue
                try: shared[p](b)
                except (Broke, AssertionError) as e: held(False, f"{p}: {e}")
    for p, f in (("messages", lost), ("times", times), ("memory", memory)):
        if p in parts:
            try: f()
            except Broke as e: held(False, f"{p}: {e}")
    print(f"{'RED: ' + str(len(red)) + ' did not hold' if red else 'GREEN'}: {' '.join(parts)}")
    return 1 if red else 0


if __name__ == "__main__": sys.exit(main(sys.argv[1:]))
