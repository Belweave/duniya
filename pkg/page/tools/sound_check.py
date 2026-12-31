#!/usr/bin/env python3
"""Holds the sound of a page to what a Mac makes and to what an ear would notice, in a real browser with no window and a loudspeaker that is none.

  sound_check.py PART...

  order    numbered samples in uneven pieces through the page's own player: none is lost, doubled or moved, and a gap glides out and in without a click
  tape     Hop's tape: the samples that the page makes are those of `duniya listen` as far as an ear can tell, at its beginning and at its end
  live     a small game with a steady tone, played: silent before the first click, heard after it; a frame that is late; a hidden page; the delay; sounds that come late
  broken   no loudspeaker, one that dies, a sound that does not come: the game plays on and says why
  silent   a game that can ask for no sound has no mixer in its page and opens nothing; one that has only noises mixes nothing until its first one, and that is heard
  visit    loading, hands and messages of the same page: page_check.py
  parts    a long sound that is played out of its file in parts: a minute of a tone that climbs each second, heard at the right second and nine seconds later, with no click between parts, and the page has not unpacked it
  long     25,000 frames with no rate to hold to, and what the page holds has not grown; some three minutes, and not in `all`
  all      every part but `long`; those that do not need one another at the same time

  --hop DIR, --tone DIR, --still DIR, --noise DIR, --air DIR   pages that are made already; without them they are made here (about a minute each, two at a time)
  --keep DIR   leaves the recordings there
  sound_check.py --make-tone DIR   makes only the small game's page, in DIR/tone-page/page

`duniya listen` hears the packed sounds here, as the page does: the game's folder is copied and they are laid over its WAVs. Wants bin/duniya, wasm-ld and a browser. Each line begins HELD or NOT HELD. Exit: 0 all held; 1 not; 2 a wrong word; 3 there is no browser."""
import json, math, os, re, shutil, struct, subprocess, sys, tempfile, time
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

sys.dont_write_bytecode = True
sys.path.insert(0, str(Path(__file__).resolve().parent))
import page, trying
from browser import Broke, Browser, Server, Tab, found

ROOT = page.ROOT
red, given, keep = [], {}, None


def held(ok, what):
    print(f"{'HELD' if ok else 'NOT HELD'} {what}", flush=True)
    if not ok: red.append(what)


AIR = 60
def climbs(second): return 300 + 12 * second    # whole turns in a second, so that no second ends in the middle of a wave


# ---- what is needed ------------------------------------------------------------------------

def run(*a, cwd=ROOT):
    r = subprocess.run([str(x) for x in a], cwd=cwd, capture_output=True, text=True, env=page.ship.ENV)
    if r.returncode: raise Broke(f"{' '.join(str(x) for x in a)[:120]}: {(r.stdout + r.stderr)[-600:]}")
    return r.stdout


def made(what, work):
    """The folder of a page: the one that was named, or a new one."""
    if what in given: return given[what]
    if what == "tone":
        run(ROOT / "bin/duniya", "new", "tone", cwd=work); app = work / "tone/app.json"; (work / "tone/sounds").mkdir()
        for name, hz, seconds in (("tone", 220, 2), ("under", 110, 1), ("high", 330, 1)): wav(work / f"tone/sounds/{name}.wav", [0.25 * math.sin(math.tau * hz * i / 48000) for i in range(48000 * seconds)])
        (work / "tone/sounds/CREDITS.txt").write_text("Tones, made by pkg/page/tools/sound_check.py.\n")
        level = work / "tone/game/src/level.blood"; text = level.read_text()
        # `high` lies there and the level does not name it.
        level.write_text(text.replace("        steps: 1.0\n", '        sounds: [kit.sound("tone", "sounds/tone.wav").everywhere(), kit.sound("under", "sounds/under.wav").everywhere().loud(0.3).first()]\n')); assert level.read_text() != text
    elif what == "air":
        # A minute, two sides, that is another tone in each second: whoever hears it knows which.
        run(ROOT / "bin/duniya", "new", "air", cwd=work); app = work / "air/app.json"; (work / "air/sounds").mkdir()
        wav(work / "air.wav", [0.25 * math.sin(math.tau * climbs(k // 48000) * (k % 48000) / 48000) for k in range(48000 * AIR) for _ in (0, 1)], 2)
        run(work / "sound-tool", "pack", work / "air.wav", work / "air/sounds/air.qoa")
        (work / "air/sounds/CREDITS.txt").write_text("A tone, made by pkg/page/tools/sound_check.py.\n")
        level = work / "air/game/src/level.blood"
        level.write_text(level.read_text().replace("        steps: 1.0\n", '        sounds: [kit.sound("air", "sounds/air.qoa").everywhere().long()]\n'))
    elif what in ("still", "noise"):
        # The same new game with the words taken out by which it is heard; `noise` says one again, when a key is pressed: its room asks for no sound, its rules for one.
        run(ROOT / "bin/duniya", "new", what, cwd=work); app = work / what / "app.json"; level = work / what / "game/src/level.blood"
        level.write_text(level.read_text().replace("        steps: 1.0\n", "").replace(".goes().groans(0.6)", ".goes()"))
        for f in level.parent.glob("*.blood"): f.write_text(re.sub(r"g\.say\.plays\([^\n]*\)", "()", f.read_text()))
        if what == "noise": rules = level.parent / "game.blood"; rules.write_text(rules.read_text().replace("    moves(mut g)\n", '    moves(mut g)\n    if kit.hand(HANDS, 0).pressed("use") { g.say.plays(.Thud, kit.at(-2.3, 0.2, -3.6), 1.0) }\n'))
        if page.can_be_heard(level.parent) != (what == "noise"): raise Broke("the new game has another word for a sound: take it out here")
    else: app = ROOT / "starters/hop/app.json"
    run(sys.executable, "-B", ROOT / "pkg/page/tools/page.py", app, "--out", work / f"{what}-page")
    return work / f"{what}-page/page"


def sounds(folder):
    """The files of a page that sounds lie in, with what lies in each: those before the first picture, and those after it."""
    what = json.loads(trying.PLAY.search((Path(folder) / "index.html").read_text()).group(1))
    return [{f: v for f, v in what.get(k, {}).items() if not isinstance(v, str)} for k in ("packs", "later")]


def wav(to, samples, sides=1):
    data = b"".join(struct.pack("<h", int(max(-1, min(1, x)) * 32767)) for x in samples)
    Path(to).write_bytes(b"RIFF" + struct.pack("<I", 36 + len(data)) + b"WAVEfmt " + struct.pack("<IHHIIHH", 16, 1, sides, 48000, 96000 * sides, 2 * sides, 16) + b"data" + struct.pack("<I", len(data)) + data)


def clicks(name, samples, work):
    """What the judge of `pkg/sound` says of a recording: where it clicks. `samples`: left and right by turns. It is cut out of a sound that goes on, so its ends
    are faded, or the judge would find the scissors."""
    n = len(samples); samples = [x * min(1, i // 2 / 480, (n - 1 - i) // 2 / 480) for i, x in enumerate(samples)]
    f = (keep or work) / f"{name}.wav"; wav(f, samples, 2)
    said = run(work / "sound-tool", "listen", f, "--out", keep or work)
    return re.findall(r"CLICK[^\n]*", said)


# ---- the player alone ----------------------------------------------------------------------

BARE = "<!doctype html><title>bare</title>"
# `feed`: [at which sample, what is handed over then]...; what comes out, left and right by turns. A word that is no samples is answered by the player, so it has heard all before.
PLAYER = """window.through = async (url, long, feed, record = false) => {
  const c = new OfflineAudioContext(2, long, 48000); await c.audioWorklet.addModule(url)
  const n = new AudioWorkletNode(c, 'duniya-out', { numberOfInputs: 0, outputChannelCount: [2] }); n.connect(c.destination)
  let tap
  if (record) {
    await c.audioWorklet.addModule('recorder.js')
    tap = new AudioWorkletNode(c, 'recorder', { numberOfOutputs: 0 }); n.connect(tap)
  }
  let told; const say = x => new Promise(r => { n.port.onmessage = e => { told = e.data; r() }; for (const p of x) n.port.postMessage(p); n.port.postMessage('?') })
  for (const [at, parts] of feed) if (at === 0) await say(parts); else c.suspend(at / 48000).then(() => say(parts)).then(() => c.resume())
  const b = await c.startRendering(), l = b.getChannelData(0), r = b.getChannelData(1), out = []
  await say([]); for (let i = 0; i < long; i++) out.push(l[i], r[i])
  const raw = []
  if (record) {
    const blocks = await new Promise(resolve => { tap.port.onmessage = e => resolve(e.data); tap.port.postMessage(0) })
    for (const block of blocks) raw.push(...block)
  }
  return { out, told, raw } }
"""


def order(work):
    folder = made("tone", work); player = next(Path(folder).glob("page.*.js")).name
    with Browser() as b, Server(folder, {"bare.html": BARE.encode(), "recorder.js": RECORDER.encode()}) as s:
        t = Tab(b, s.url + "bare.html", PLAYER); t.until("document.title === 'bare'")
        # Check the player's samples exactly on the sound thread. Also compare the rendered buffer with
        # the same numbers played directly. Some browsers change even a constant when reading a buffer.
        got = t.eval("""(async () => { const all = 48000, parts = []; let at = 0, k = 7
          while (at < all) { const n = Math.min(all - at, 1 + (k = k * 48271 % 2147483647) % 1900); const p = new Float32Array(n * 2); for (let i = 0; i < n; i++) { p[i * 2] = (at + i + 1) / 65536; p[i * 2 + 1] = -(at + i + 1) / 65536 } parts.push(p); at += n }
          const { out, told, raw } = await through(%s, all + 1024, [[0, parts]], true)
          const c = new OfflineAudioContext(2, all + 1024, 48000), source = c.createBufferSource()
          source.buffer = c.createBuffer(2, all, 48000)
          for (let side = 0; side < 2; side++) source.buffer.copyToChannel(Float32Array.from({length: all}, (_, i) => (side ? -1 : 1) * (i + 1) / 65536), side)
          source.connect(c.destination); source.start()
          const ref = await c.startRendering(), l = ref.getChannelData(0), r = ref.getChannelData(1)
          let wrong = 0, first = -1, rendered = 0
          for (let i = 128; i < all; i++) {
            if (raw[i * 2] !== (i + 1) / 65536 || raw[i * 2 + 1] !== -(i + 1) / 65536) { if (!wrong++) first = i }
            if (out[i * 2] !== l[i] || out[i * 2 + 1] !== r[i]) rendered++
          }
          const after = Math.max(...out.slice((all + 128) * 2).map(Math.abs), ...raw.slice((all + 128) * 2).map(Math.abs))
          return { pieces: parts.length, wrong, first, rendered, length: raw.length, after, told } })()""".replace("%s", json.dumps("./" + player)))
        held(got["wrong"] == got["rendered"] == 0 and got["length"] == 2 * 49024 and got["after"] == 0 and got["told"][0] == 48000 and got["told"][1] == 1024, f"order: 48,000 numbered samples in {got['pieces']} pieces come out once and in order, then silence, and 1,024 are counted as missed: {got}")
        # A tone, a gap in the middle of a wave at its highest, and the tone from where it was: for each of eight places of the wave.
        for hz, loud in ((220, 0.5), (57, 0.8)):
            out = t.eval("""(async () => { const wave = (from, n) => { const p = new Float32Array(n * 2); for (let i = 0; i < n; i++) p[i * 2] = p[i * 2 + 1] = %f * Math.sin(2 * Math.PI * %d * (from + i) / 48000); return p }
              const feed = []; let at = 0; for (let k = 0; k < 8; k++) { feed.push([k * 6400, [wave(at, 4000 + k * 27)]]); at += 4000 + k * 27 } return (await through(%s, 8 * 6400, feed)).out })()""".replace("%f", str(loud)).replace("%d", str(hz)).replace("%s", json.dumps("./" + player)))
            found_ = clicks(f"gaps-{hz}", out, work); steps = max(abs(out[i] - out[i - 2]) for i in range(2, len(out))); most = loud * math.tau * hz / 48000
            held(not found_ and steps < 0.05, f"order: eight gaps in a tone of {hz} Hz glide out and in: {found_ or 'no click'}; the largest step from sample to sample is {steps:.4f}, and the tone's own {most:.4f}")


# ---- a tape --------------------------------------------------------------------------------

# How far the page may be from the Mac: the whole of what is other in decibels beside what is heard, and any one sample.
TELLS, TELLS_FAR = -60.0, 0.001
def samples_of(b): return [x / 8388608 for x in memoryview(b"".join(b"\0" + b[i:i + 3] for i in range(0, len(b) - 2, 3))).cast("i") for x in (x / 256,)]
def apart(x, y):
    other = [p - q for p, q in zip(x, y)]
    return level(other) - level(x), max(map(abs, other), default=1)
def level(x): return 10 * math.log10(max(sum(v * v for v in x) / max(len(x), 1), 1e-18))


def tape(work):
    folder = made("hop", work); data = (ROOT / "starters/hop/tapes/whole-game.tape").read_bytes()
    def in_page(first):
        with Browser() as b, Server(folder, trying.testing(folder, f"replay=/packs/t.tape listen={first}", {"t.tape": data})) as s:
            t = Tab(b, s.url + "test.html"); t.until("window.done", 120)
            return trying.kept(t, "listen.wav")
    def on_mac():
        game = work / "hop-mac"; shutil.copytree(ROOT / "starters/hop", game, ignore=shutil.ignore_patterns(".duniya", "out"))
        for lies in sounds(folder):
            for file, parts in lies.items():
                data_, at = (Path(folder) / file).read_bytes(), 0
                for name, size in parts: (game / "sounds" / name).write_bytes(data_[at:at + size]); at += size
        program = ROOT / "bin/duniya"; heard = {}
        try:
            run(program, "load", "--replace", cwd=game)
            for to in (900, 2900):  # `listen` goes back to a snapshot, and there is one every 60 ticks
                run(program, "tape-run", "tapes/whole-game.tape", "--anew", "--until", to, "--replace", cwd=game); run(program, "listen", "--ticks", 600, cwd=game)
                heard[to - 599] = (game / f".duniya/looks/listen-t{to}.wav").read_bytes()
        finally: subprocess.run([str(program), "daemon-stop"], cwd=game, capture_output=True)
        return heard
    with ThreadPoolExecutor(3) as pool:
        mac, theirs = pool.submit(on_mac), {n: pool.submit(in_page, n) for n in (301, 2301)}
        for n, p in theirs.items():
            a, b = mac.result()[n], p.result()
            # The page plays to the tape's end; the last hundredth of a second of a recording is faded.
            head = 44; end = len(a); long = (min(len(a), len(b)) - head) // 6
            x, y = samples_of(a[head:end - 3000]), samples_of(b[head:end - 3000]); (part, far), late = apart(x, y), apart(x[2:], y)
            # What a browser's own rounding makes other is under a thousandth of what is heard and nowhere a step: no ear tells it.
            held(far < TELLS_FAR and part < TELLS and long > 470000 and level(x) > -60, f"tape: from tick {n} on the page sounds as `duniya listen` says, {long:,} samples of each side: " + ("the same to the last of 24 bits" if far == 0 else f"what is other is {-part:.0f} dB under it, at most {far:.6f}"))
            # The fault that is planted each time: all of it a single sample later.
            held(late[0] > TELLS + 10 and late[1] > TELLS_FAR, f"tape: and that measure tells a sound that comes one sample late, {-late[0]:.0f} dB under it")
            if keep: (keep / f"page-from-{n}.wav").write_bytes(b)


# ---- played --------------------------------------------------------------------------------

# Writes down what goes to the loudspeaker, on the sound's own thread, so that a page that stands still loses none of it. Counts what is handed over, and when what was asked for.
RECORDER = """registerProcessor('recorder', class extends AudioWorkletProcessor { constructor() { super(); this.all = []; this.port.onmessage = () => { this.port.postMessage(this.all); this.all = [] } }
  process([[l, r]]) { if (l) { const x = new Float32Array(256); for (let i = 0; i < 128; i++) { x[i * 2] = l[i]; x[i * 2 + 1] = r[i] } this.all.push(x) } return true } })"""
RECORDS = trying.WATCH + """window.pushed = 0; { const post = MessagePort.prototype.postMessage; MessagePort.prototype.postMessage = function (x, ...more) { if (x instanceof Float32Array) pushed += x.length / 2; return post.call(this, x, ...more) }
const connect = AudioNode.prototype.connect; AudioNode.prototype.connect = function (to, ...more) { if (to instanceof AudioDestinationNode) this.context.audioWorklet.addModule('recorder.js').then(() => { window.recorder = new AudioWorkletNode(this.context, 'recorder', { numberOfOutputs: 0 }); connect.call(this, recorder) }); return connect.call(this, to, ...more) } }
window.heard = () => new Promise(r => { recorder.port.onmessage = e => { const all = []; for (const p of e.data) all.push(...p); r(all) }; recorder.port.postMessage(0) })
window.hold = ms => new Promise(r => { const next = requestAnimationFrame; next(() => { const end = performance.now() + ms; while (performance.now() < end); r() }) })
window.away = false; window.kept = []; { const next = requestAnimationFrame.bind(window); window.requestAnimationFrame = f => away ? kept.push(f) : next(f) }
Object.defineProperty(document, 'hidden', { get: () => away }); window.hide = on => { away = on; document.dispatchEvent(new Event('visibilitychange')); if (!on) for (const f of kept.splice(0)) requestAnimationFrame(f) }
"""
begun = "window.gaps?.length > 20 && document.querySelector('#says').hidden"


def click(t): t.mouse("mousePressed", 600, 400, button="left", clickCount=1); t.mouse("mouseReleased", 600, 400, button="left", clickCount=1)
def told(t): return [tuple(map(int, m)) for l in t.said() for m in re.findall(r"^sound missed=(\d+) ahead=(\d+)", l)]
def loudest(x): return max(map(abs, x), default=0)


def live(work, goes=6):
    folder = made("tone", work)
    with Browser() as b, Server(folder, {"recorder.js": RECORDER.encode()}) as s:
        t = Tab(b, s.url, RECORDS); t.until(begun, 60); time.sleep(1)
        # What is heard of a frame that is 40 ms late says something only when none was later than that. Beside other work a browser is late by itself:
        # then the same is asked of a new page, and one that never had a fair go is not held.
        began = t.eval("began"); asked = {n: at for n, at in t.eval("performance.getEntriesByType('resource').map(r => [r.name.split('/').pop(), r.startTime]).reverse()")}
        first, later = sounds(folder); (a, one), (z, two) = *first.items(), *later.items()
        held([n for n, _ in one] == ["under.wav"] and [n for n, _ in two] == ["tone.wav"] and asked[a] < began <= asked[z], f"live: of the two sounds that the level names the one it wants `first` was asked for before the first picture, and the other after it: {asked[a]:.0f}, {began:.0f}, {asked[z]:.0f} ms")
        state = t.eval("[loud.length, loud[0]?.state, pushed]")
        held(state == [1, "suspended", 0], f"live: before the first click the loudspeaker waits and nothing is handed over: {state}")
        click(t); t.until("loud[0].state === 'running'", 5); time.sleep(1.5)
        first = t.eval("heard()"); tail = first[-48000:]
        held(0.2 < loudest(tail) < 0.6 and not clicks("click", first, work), f"live: after it the tones are heard, {loudest(tail):.2f} at their loudest, and begin without a click")
        base, n = told(t), t.eval("gaps.length")
        for _ in range(3): t.eval("hold(40)"); time.sleep(0.4)
        late = t.eval("heard()"); longest = t.eval(f"Math.max(...gaps.slice({n}))"); well = told(t) == base and not clicks("late-40", late, work)
        if not well and longest > 40 + 25 and goes > 1: print(f"AGAIN live: a frame came {longest:.0f} ms after the one before, so this machine was late by itself"); return live(work, goes - 1)
        held(well, f"live: three frames that are 40 ms late are not heard: {told(t)[len(base):] or 'nothing missed'}, the longest wait {longest:.0f} ms")
        t.eval("hold(300)"); time.sleep(1); gone = t.eval("heard()"); now = told(t)
        found_ = clicks("late-300", gone, work)
        held(now != base and now[-1][1] == 85 * 48 and not found_, f"live: a frame that is 300 ms late is heard as a gap that glides, and more is kept ready then: {now[len(base):]}, {found_ or 'no click'}")
        t.eval("hide(true)"); time.sleep(0.5); rests = t.eval("loud[0].state"); t.eval("hide(false)"); time.sleep(1); back = t.eval("heard()")
        found_ = clicks("hidden", back, work)
        held(rests == "suspended" and told(t) == now and loudest(back[-20000:]) > 0.2 and not found_, f"live: hidden, the page falls silent and lets the loudspeaker rest; it comes back, and nothing was missed: {rests}, {told(t)[len(now):] or 'nothing missed'}, {found_ or 'no click'}")
        held(t.eval("document.querySelector('#says').hidden") and not t.events("Runtime.exceptionThrown"), "live: the game plays on")


def broken(work):
    folder = made("tone", work); lost = next(iter(sounds(folder)[1]))
    says = lambda t: [l for l in t.said() if "silent" in l or "sound" in l and "NOTE" in l or "goes on without" in l]
    plays = lambda t, n: t.eval("gaps.length") - n > 10
    with Browser() as b, Server(folder, {"recorder.js": RECORDER.encode()}) as s, Server(folder, {lost: None, "recorder.js": RECORDER.encode()}) as less:
        t = Tab(b, s.url, trying.WATCH + "window.AudioContext = class { constructor() { throw new Error('there is none') } }\n"); t.until(begun, 60); click(t); time.sleep(0.5); n = t.eval("gaps.length"); time.sleep(0.5)
        held(plays(t, n) and any("there is none" in l for l in says(t)), f"broken: with no loudspeaker the game plays and says so: {says(t)}"); t.close()
        t = Tab(b, s.url, RECORDS); t.until(begun, 60); time.sleep(0.5); click(t); t.until("loud[0].state === 'running'", 5); time.sleep(0.5)
        t.eval("loud[0].dispatchEvent(new Event('error'))"); time.sleep(0.5); n = t.eval("gaps.length"); time.sleep(0.5)
        held(plays(t, n) and any("was lost" in l for l in says(t)), f"broken: a loudspeaker that dies ends nothing: {says(t)}")
        time.sleep(9); click(t); t.until("loud.length === 2 && loud[1].state === 'running'", 5); time.sleep(0.8)
        held(loudest(t.eval("heard()")[-20000:]) > 0.2, "broken: at a click some seconds later it is opened again, and heard"); t.close()
        t = Tab(b, less.url, RECORDS); t.until(begun, 60); time.sleep(0.5); click(t); time.sleep(7); n = t.eval("gaps.length"); time.sleep(0.5)
        held(plays(t, n) and any("goes on without" in l for l in says(t)) and 0.03 < loudest(t.eval("heard()")[-20000:]) < 0.2, f"broken: a sound that does not come is done without, and the other is heard: {says(t)}")


def long(work):
    folder = made("tone", work)
    with Browser(["--disable-gpu-vsync", "--disable-frame-rate-limit"]) as b, Server(folder) as s:
        t = Tab(b, s.url, "{ const make = WebAssembly.instantiate; WebAssembly.instantiate = async (...a) => window.program = await make(...a) } window.frames = 0; { const next = requestAnimationFrame.bind(window); window.requestAnimationFrame = f => next(t => { frames++; f(t) }) }\n")
        t.until("window.frames > 100", 60); click(t); t.until("loud[0].state === 'running'", 5)
        def holds():
            t.call("HeapProfiler.collectGarbage"); time.sleep(0.5)
            page_of = [p["id"] for p in b.call("SystemInfo.getProcessInfo")["processInfo"] if p["type"] == "renderer"]
            rss = sum(int(x) for x in subprocess.run(["ps", "-o", "rss=", "-p", ",".join(map(str, page_of))], capture_output=True, text=True).stdout.split()) / 1024
            return t.call("Runtime.getHeapUsage")["usedSize"] / 1e6, t.eval("program.exports.memory.buffer.byteLength") / 1048576, rss
        t.until("frames > 3000", 120); (n, at), a = t.eval("[frames, performance.now()]"), holds(); t.until("frames > 28000", 400); (m, end), z = t.eval("[frames, performance.now()]"), holds()
        # The program itself keeps some 450 bytes of each tick, natively too (pkg/page/README.md, Memory), and grows by steps. A second of sound that nobody lets go of
        # would be 0.4 MB, so two minutes of it 45.
        held(z[0] - a[0] < 1 and z[1] - a[1] <= 8 and a[1] > 10 and z[2] - a[2] < 25 and m - n >= 24000, f"long: {m - n:,} frames in {(end - at) / 1000:.0f} s with sound: JavaScript holds {a[0]:.1f} and then {z[0]:.1f} MB, the program {a[1]:.1f} and then {z[1]:.1f}, the browser's process of the page {a[2]:.0f} and then {z[2]:.0f}; missed: {told(t) or 'nothing'}")


def parts(work):
    folder = made("air", work); file, [[name, size]] = next(iter(sounds(folder)[1].items()))
    held(name == "air.qoa" and (Path(folder) / file).read_bytes()[:4] == b"qoaf", f"parts: the long sound goes over packed as it was, {size / 1e6:.1f} MB")
    def second(x):
        l = x[-96000::2][:24000]; turns = sum(1 for a, b in zip(l, l[1:]) if a < 0 <= b); return (turns * 2 - 300) / 12
    # By a tape, with no picture: the samples of the page beside those of `duniya listen`, from the eleventh second to the twentieth.
    game, program = work / "air", ROOT / "bin/duniya"
    try:
        run(program, "load", "--replace", cwd=game); run(program, "step", 1200, cwd=game); run(program, "tape-save", "air.tape", cwd=game); run(program, "listen", "--ticks", 600, cwd=game)
        there = (game / ".duniya/looks/listen-t1200.wav").read_bytes()
    finally: subprocess.run([str(program), "daemon-stop"], cwd=game, capture_output=True)
    with Browser() as b, Server(folder, trying.testing(folder, "replay=/packs/t.tape listen=601", {"t.tape": (game / "air.tape").read_bytes()})) as s:
        t = Tab(b, s.url + "test.html", "{ const make = WebAssembly.instantiate; WebAssembly.instantiate = async (...a) => window.program = await make(...a) }"); t.until("window.done", 200)
        here, memory = trying.kept(t, "listen.wav"), t.eval("program.exports.memory.buffer.byteLength") / 1048576
        if keep: (keep / "air-page.wav").write_bytes(here); (keep / "air-listen.wav").write_bytes(there)
    n = min(len(here), len(there)); x, y = samples_of(there[44:n - 3000]), samples_of(here[44:n - 3000]); (part, far), late = apart(x, y), apart(x[2:], y)
    held(len(x) > 900000 and level(x) > -30 and far < TELLS_FAR and part < TELLS, f"parts: read out of its file in parts it is in the page what it is in `duniya listen`: {len(x) // 2:,} samples of each side, {part:.0f} dB, the furthest {far:.6f}")
    held(late[0] > TELLS + 10 and late[1] > TELLS_FAR, "parts: and that measure tells one that comes a sample late")
    # Who begins to listen at the eleventh second hears a loop from its beginning.
    held(abs(second(y[-96000:]) - 9.0) < 0.6, f"parts: after ten seconds it is in its second {second(y[-96000:]):.1f} of 60")
    print(f"SAID parts: the program holds {memory:.0f} MB; the sound is {size / 1048576:.1f} packed and would be {AIR * 48000 * 2 * 4 / 1048576:.0f} unpacked")
    # Played, where the machine draws fast enough that a page can feed its loudspeaker: it mixes once a picture.
    with Browser() as b, Server(folder, {"recorder.js": RECORDER.encode()}) as s:
        t = Tab(b, s.url, RECORDS); t.until(begun, 120); time.sleep(1); wait = sorted(t.eval("gaps"))[len(t.eval("gaps")) // 2]
        if wait > 60: print(f"LEFT OUT parts: played by hand: this machine draws a picture in {wait:.0f} ms, and a loudspeaker would starve"); return
        click(t); t.until("loud[0].state === 'running'", 5); time.sleep(2.5)
        one, at = t.eval("heard()"), time.monotonic(); time.sleep(8); two, passed = t.eval("heard()"), time.monotonic() - at; a, z = second(one), second(two)
        held(loudest(one[-48000:]) > 0.1 and abs(z - a - passed) < 1.6, f"parts: played, it is heard at its second {a:.1f}, and {passed:.1f} s later at its second {z:.1f}")
        found_, missed = clicks("parts", two[-96000 * 6:], work), told(t)
        held(not found_ or bool(missed), f"parts: no click between its parts: {found_ or 'none'}{f'; this machine was late: {missed[-1]}' if missed else ''}")
        held(not any("not heard" in l for l in t.said()), "parts: the page has nothing to complain of")


def silent(work):
    still, noise = made("still", work), made("noise", work)
    asks = lambda folder: [n for _, n, _ in page.door(next(Path(folder).glob("*.wasm")).read_bytes())[0] if "sound" in n]
    push = "duniya_host_sound_push"
    held(push not in asks(still) and push in asks(noise), f"silent: the program of a game that can ask for no sound has nothing in it that could hand over a sample ({asks(still)}), and one with noises has")
    with Browser() as b, Server(still, {"recorder.js": RECORDER.encode()}) as s, Server(noise, {"recorder.js": RECORDER.encode()}) as other:
        t = Tab(b, s.url, RECORDS); t.until(begun, 60); click(t); time.sleep(1); once = [u.split("/")[-1] for u in t.asked_for() if "/page." in u]
        got = t.eval("[loud.length, pushed]"); held(got == [0, 0] and len(once) == 1, f"silent: it opens none, and its page's program is read once: {got}, {len(once)}"); t.close()
        t = Tab(b, other.url, RECORDS); t.until(begun, 60); time.sleep(0.5); click(t); time.sleep(0.3)
        got = t.eval("[loud.length, loud[0]?.state, pushed]"); t.eval("heard().then(() => 0)")
        t.key("e", True); time.sleep(0.1); t.key("e", False); time.sleep(1.2); x = t.eval("heard()")
        held(got == [1, "running", 0] and loudest(x) > 0.02 and not clicks("first-noise", x, work), f"silent: with noises only the loudspeaker is open and gets nothing ({got}) until the first, a thud, which is heard: {loudest(x):.2f} at its loudest")


def visit(work):
    out = subprocess.run([sys.executable, "-B", ROOT / "pkg/page/tools/page_check.py", "all", "--page", made("hop", work), "--proof", work / "visit"], capture_output=True, text=True).stdout
    for line in out.splitlines():
        if line.startswith(("HELD", "NOT HELD")): held(line.startswith("HELD"), line.split("HELD ", 1)[1])
    if "GREEN" not in out: held(False, f"visit: {out[-300:]}")


PARTS = {"order": order, "tape": tape, "live": live, "broken": broken, "silent": silent, "visit": visit, "parts": parts, "long": long}


def main(a):
    global keep
    for word in ("hop", "tone", "still", "noise", "air", "keep"):
        if f"--{word}" in a[:-1]:
            at = a.index(f"--{word}"); value = Path(a[at + 1]).resolve(); del a[at:at + 2]
            if word == "keep": keep = value; keep.mkdir(parents=True, exist_ok=True)
            else: given[word] = value
    if a[:1] == ["--make-tone"] and len(a) == 2:
        work = Path(a[1]).resolve(); shutil.rmtree(work / "tone", ignore_errors=True); work.mkdir(parents=True, exist_ok=True); print(made("tone", work)); return 0
    parts = [p for p in PARTS if p != "long"] if a == ["all"] else a
    if not parts or any(p not in PARTS for p in parts): print(__doc__); return 2
    if not found(): print("NOT TRIED: there is no browser here that can be used with no window"); return 3
    with tempfile.TemporaryDirectory(prefix="duniya-page-sound-") as work:
        work = Path(work).resolve()
        page.build(ROOT, "host.sound_tool.main", work / "sound-tool", "--release")
        wanted = [w for w, of in (("tone", {"order", "live", "broken", "long"}), ("hop", {"tape", "visit"}), ("still", {"silent"}), ("noise", {"silent"}), ("air", {"parts"})) if of & set(parts)]
        with ThreadPoolExecutor(2) as pool: given.update(zip(wanted, pool.map(lambda w: made(w, work), wanted)))
        def one(p):
            try: PARTS[p](work)
            except (Broke, OSError, StopIteration) as e: held(False, f"{p}: {type(e).__name__} {e}")
        # `live` judges times, so it has the machine to itself.
        with ThreadPoolExecutor(2) as pool: list(pool.map(one, [p for p in parts if p not in ("live", "parts", "long")]))
        for p in ("live", "parts", "long"):
            if p in parts: one(p)
    print("RED: " + "; ".join(r[:90] for r in red) if red else f"GREEN: {' '.join(parts)}")
    return 1 if red else 0


if __name__ == "__main__": sys.exit(main(sys.argv[1:]))
