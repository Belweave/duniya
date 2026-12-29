#!/usr/bin/env python3
"""Plants one fault at a time and shows that the check named for it catches it (AGENTS.md rule 3). From the repository's root:

  python3 pkg/page/tools/plant.py                        faults in copies of a folder with a program made by hand, each caught by its rule of page.py; no build, a second
  python3 pkg/page/tools/plant.py --heard TONE MARBLE [WORD]   faults in the sound and the front of two finished pages, each caught in a real browser by its line of
                                                         sound_check.py (its small game, which `--make-tone DIR` leaves) or front_check.py
  python3 pkg/page/tools/plant.py --page DIR --twin PROGRAM [built]   faults in copies of a finished page, each caught in a real browser by its line of
                                                         pkg/walk/tools/page_check.py; and two that want a build of their own (`built`: only these)

Last line: `planted=N caught=N survived=M`; exit 1 if any survived. The copies are removed and the sources put back."""
import json, os, re, shutil, subprocess, sys, tempfile
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

ROOT = Path(__file__).resolve().parents[3]
os.chdir(ROOT); sys.dont_write_bytecode = True
sys.path.insert(0, str(ROOT / "pkg/page/tools"))
import page


def by_hand(asks="duniya_page_now", gives=("duniya_start", "memory", "blood_alloc", "blood_free"), says=b"a word"):
    """A module of WebAssembly that asks for one function and gives what a page calls."""
    s = lambda n: bytes([len(n)]) + n.encode()
    part = lambda kind, body: bytes([kind, len(body) & 127 | 128, len(body) >> 7]) + body
    return (b"\0asm\1\0\0\0" + part(1, b"\1\x60\0\0") + part(2, b"\1" + s("env") + s(asks) + b"\0\0") + part(3, b"\1\0") + part(5, b"\1\0\1")
            + part(7, bytes([len(gives)]) + b"".join(s(n) + (b"\2\0" if n == "memory" else b"\0\1") for n in gives)) + part(10, b"\1\2\0\x0b") + part(0, s("words") + says))


def in_folder(work):
    (work / "pack.bin").write_bytes(b"what a pack holds")
    # Twenty samples of nothing, packed: one frame of one slice.
    whole = b"qoaf" + (20).to_bytes(4, "big") + b"\1\0\xbb\x80" + (20).to_bytes(2, "big") + (32).to_bytes(2, "big") + bytes(24)
    (work / "bell.qoa").write_bytes(whole)
    app = {"name": "By hand", "identifier": "x.by-hand", "folder": work, "page": {}, "packs": [{"file": "pack.bin"}, {"file": "bell.wav", "sound": True, "later": True, "packed": work / "bell.qoa"}]}
    names = {}
    def lay(program=by_hand()):
        names.update(page.lay(app, program, "the terms", work / "page")); return work / "page"
    def change(what, f):
        def do():
            d = lay(); at = d / names[what]; was = at.read_bytes(); new = f(was); assert new != was, what
            at.write_bytes(new)
            if what not in ("index.html", "notices.txt"):  # under its new hash, so that only the rule meant can speak
                html, right = d / "index.html", page.named(re.sub(r"\.[0-9a-f]{12}\.", ".", at.name), new)
                at.rename(d / right); text = html.read_text().replace(at.name, right)
                if at.name in text or what.startswith(("program", "pack")): text = re.sub(rf'("{re.escape(right)}": )\d+', rf"\g<1>{len(new)}", text)
                html.write_text(sealed(text))
        return do
    def sealed(html): return re.sub(r'(Content-Security-Policy" content=")[^"]*', lambda m: m.group(1) + page.policy(html), html)
    def script(f): return lambda b: sealed(f(b.decode())).encode()
    def other(name, data): return lambda: (lay() / name).write_bytes(data)
    def without(what): return lambda: (lay() / names[what]).unlink()
    def same_name(): f = lay() / names["pack pack.bin"]; f.write_bytes(b"what b pack holds")
    def short(): (work / "bell.qoa").write_bytes(whole[:-8]); lay(); (work / "bell.qoa").write_bytes(whole)
    def linked(): f = lay() / names["pack pack.bin"]; f.unlink(); f.symlink_to(work / "pack.bin")
    PLANTS = [
        ("a file nobody listed", "files", other("left-over.js", b"x")),
        ("a pack that was left out", "files", without("pack pack.bin")),
        ("no licence notices", "files", without("notices.txt")),
        ("a pack that is a link to a file outside", "files", linked),
        ("a file that is of another build than its name", "names", same_name),
        ("the page waits for more bytes than there are", "sizes", change("index.html", script(lambda t: t.replace('"sizes": {', '"sizes": {', 1).replace(': 17,', ': 18,')))),
        ("a sound that is cut short", "sounds", short),
        ("a sound that the level names and nobody brings", "sounds", change("index.html", script(lambda t: t.replace('"sounds": ["bell.wav"]', '"sounds": ["bell.wav", "rain.wav"]')))),
        ("a place of the machine it was made on, in the program", "paths", lambda: lay(by_hand(says=b"/Users/somebody/x"))),
        ("our JavaScript asks another server", "elsewhere", change("our JavaScript", lambda b: b + b"\nfetch('https://cdn.example/x.js')")),
        ("a script is loaded from an address with no scheme", "elsewhere", change("index.html", lambda b: b.replace(b"<style>", b'<script src="//cdn.example/x.js"></script><style>'))),
        ("a font of another server in the style", "elsewhere", change("index.html", lambda b: b.replace(b"<style>", b"<style>@import url(https://fonts.example/a.css);"))),
        ("a picture asked for from the server's root", "root", change("index.html", lambda b: b.replace(b"<style>", b'<link rel="icon" href="/icon.png"><style>'))),
        ("our JavaScript fetches from the server's root", "root", change("our JavaScript", lambda b: b + b"\nfetch('/packs/more.bin')")),
        ("a program that can run a compiler", "making", lambda: lay(by_hand(says=b"--emit"))),
        ("the browser is not told to refuse other servers", "policy", change("index.html", lambda b: b.replace(b"connect-src 'self'", b"connect-src *"))),
        ("a front with a program in it", "front", change("index.html", lambda b: b.replace(b'<div id="front">', b'<div id="front"><script>1</script>'))),
        ("a script that the seal is not of", "policy", change("index.html", lambda b: b.replace(b"play({ Host", b"console.log(1)\nplay({ Host"))),
        ("the program asks for what the page does not give", "asks", lambda: lay(by_hand(asks="duniya_page_touch"))),
        ("the program does not give what the page calls", "asks", lambda: lay(by_hand(gives=("memory", "blood_alloc", "blood_free")))),
        ("the program is no program", "program", lambda: lay(b"<html>404</html>")),
    ]
    clean = page.faults(lay())
    yield "nothing planted: the folder as it is laid", "no rule", not clean
    # Marble brings letters and nothing else, and was not asked for them: its page stopped at the first picture.
    yield "nothing planted: a game with letters of its own is asked for its files, and one with none is not", "names_a_file", page.names_a_file((ROOT / "examples/marble/game/src/words.blood").read_text()) and not page.names_a_file("fn screen() {}")
    for what, rule, do in PLANTS:
        do(); bad = page.faults(work / "page")
        yield what, rule, any(b.startswith(rule + ":") for b in bad)


CHECK = ["python3", "pkg/walk/tools/page_check.py"]
# Of sound and of the front, each with the check that must catch it: what the fault is, text of page.js to find, text to put, the check and its part, words of its line.
HEARD = [
    ("sound stops where it is when there is no more of it", "const GLIDE = 128", "const GLIDE = 1", "sound_check.py order", "eight gaps in a tone"),
    ("it glides from nothing and not from where it was", "2 * past[kept - 2 + side & mask] - past[back + side & mask]", "0 * past[back + side & mask]", "sound_check.py order", "eight gaps in a tone"),
    ("a piece begins with its second sample", "this.parts.shift(); this.at = 0 }\n        if", "this.parts.shift(); this.at = 1 }\n        if", "sound_check.py order", "numbered samples"),
    ("a stretch that was missed is not counted", "&& !this.ends) this.missed++", "&& !this.ends) this.missed += 0", "sound_check.py live", "300 ms late"),
    ("a page keeps too little ready for one late frame", "this.parts.push(data); return", "let n = -2 * this.at; for (const p of this.parts) n += p.length; const most = Math.max(0, 3000 - n); this.played += Math.max(0, data.length - most) / 2; if (most) this.parts.push(data.slice(0, most)); return", "sound_check.py live", "40 ms late"),
    ("a page that is hidden runs dry", "document.hidden ? 'rest' : 'go on'", "'go on'", "sound_check.py live", "hidden, the page falls silent"),
    ("the loudspeaker is not woken by a click", "['mousedown', 'pointerup', 'keydown']", "['keydown']", "sound_check.py live", "did not come to be"),
    ("a loudspeaker that died is not told of", "lose('the loudspeaker was lost')", "0", "sound_check.py broken", "a loudspeaker that dies"),
    ("all sounds are waited for", "[module, ...Object.keys(packs)]", "[module, ...Object.keys(packs), ...Object.keys(later)]", "sound_check.py live", "of the two sounds that the level names"),
    ("the mouse is asked for by every game", "if (wants && !locked())", "if (!locked())", "front_check.py", "is not asked for the mouse"),
    ("the words stay over the game", "=== 'ready') now('playing')", "=== 'ready') now('ready')", "front_check.py", "takes the words away"),
]


def heard_in_browser(tone, none, work, only=""):
    def go(case):
        n, (what, old, new, check, words) = case; copies = []
        for name, at in (("tone", tone), ("none", none)):
            copy = work / f"{name}-{n}"; shutil.copytree(at, copy); f = next(copy.glob("page.*.js")); was = f.read_text()
            if was.count(old) != 1: return what, f"the text to change is there {was.count(old)} times", False
            f.write_text(was.replace(old, new)); copies.append(copy)
        script, *part = check.split()
        how = ["--mouse", copies[0], "--none", copies[1]] if script == "front_check.py" else [*part, "--tone", copies[0]]
        r = subprocess.run([sys.executable, "-B", ROOT / "pkg/page/tools" / script, *how], capture_output=True, text=True)
        return what, words, any(l.startswith("NOT HELD") and words in l for l in r.stdout.splitlines())
    with ThreadPoolExecutor(2) as pool: yield from pool.map(go, enumerate(c for c in HEARD if only in c[0]))


# What the fault is, text of page.js to find, text to put, the part of the check, words of the line that must not hold.
SCRIPT = [
    ("a key stays down when the focus goes", "on(window, 'blur', release)", "", "input", "D is let go when the focus goes"),
    ("a key stays down when Command was held", "if (e.key === 'Meta') release(); else lift(e.code)", "lift(e.code)", "input", "A is let go when Command is"),
    ("the mouse turns the wrong way", "went[0] += e.movementX", "went[0] -= e.movementX", "input", "turn the look by"),
    ("the mouse is never held", "canvas.requestPointerLock()?.catch?.(() => {})", "0", "input", "input:"),
    ("the pad's axes are changed over", "[p.axes[0], -p.axes[1]", "[-p.axes[1], p.axes[0]", "input", "in that order and once each"),
    ("the canvas keeps the size it had first", "watch.observe(canvas, { box: 'device-pixel-content-box' })", "0", "input", "the picture has the canvas's dots"),
    ("nobody is told what the browser lacks", "if (lacks) throw new Missing(lacks)", "", "messages", "a browser with no WebGPU"),
    ("a file that came in part is played with", "if (at !== size) throw", "if (0) throw", "messages", "a file that is cut short"),
    ("an error of the chip is kept from the program", "done.wrong++;", "", "messages", "the chip refuses a part of the frame"),
    ("nobody is told that the chip is gone", "if (reason !== 'destroyed')", "if (0)", "messages", "the chip is lost"),
    ("the sentence is wiped away by a frame that was on its way", "if (lost) return; ", "", "messages", "while a frame is on its way"),
    ("a file is asked for anew at each visit", "await fetch(name)", "await fetch(name, { cache: 'no-store' })", "load", "a second visit fetches next to nothing"),
    ("the pictures that were shown are held on to", "if (frame) theirs.bgpu_web_drop(frame)", "", "load", "a picture that was shown is let go of"),
]


def in_browser(at, twin, work, only_built):
    ours = next(at.glob("page.*.js")).name
    def go(case):
        n, (what, old, new, part, words) = case
        copy = work / f"page-{n}"; shutil.copytree(at, copy); f = copy / ours; was = f.read_text()
        if was.count(old) != 1: return what, f"the text to change is there {was.count(old)} times", False
        f.write_text(was.replace(old, new))
        r = subprocess.run([*CHECK, part, "--page", copy, "--proof", work / f"proof-{n}"], capture_output=True, text=True)
        return what, words, any(l.startswith("NOT HELD") and words in l for l in r.stdout.splitlines())
    with ThreadPoolExecutor(2) as pool: yield from pool.map(go, enumerate([] if only_built else SCRIPT))
    def built(name, *more):
        r = subprocess.run(["python3", "pkg/page/tools/page.py", "pkg/walk/app/app.json", "--out", work / name, *more], capture_output=True, text=True)
        return work / name / "page" if not r.returncode else print(r.stdout[-600:], r.stderr[-600:])
    def caught(folder, part, words, name):
        if not folder: return False
        r = subprocess.run([*CHECK, part, "--page", folder, "--proof", work / f"proof-{name}", "--twin", twin], capture_output=True, text=True)
        return any(l.startswith("NOT HELD") and words in l for l in r.stdout.splitlines())
    half = work / "half"; half.mkdir()
    for f in (ROOT / "pkg/walk/game/src").glob("*.blood"): shutil.copy(f, half)
    g = half / "game.blood"; was = g.read_text(); g.write_text(was.replace("pub const WALK: f32 = 1.5", "pub const WALK: f32 = 1.6")); assert g.read_text() != was
    yield "a game half with one other number", "tape tour", caught(built("other-half", "--half", half), "tapes", "tape tour", "half")
    f = ROOT / "pkg/gfx/src/frames_bgpu.blood"; was = f.read_text(); wait, take = "    s.wait_for_room(g)?\n    let shot = ", "    let drawn = try { s.draw_to(mut g, f, s.device.create_view(shot"
    if was.count(wait) != 1 or was.count(take) != 1: yield "a wait after the canvas's picture was taken", "the text to change is not there once", False; return
    try:
        f.write_text(was.replace(wait, "    let shot = ").replace(take, "    let _ = try { s.wait_for_room(g)? }\n" + take)); there = built("late-wait")
    finally: f.write_text(was)
    yield "a wait after the canvas's picture was taken, which the browser takes back", "the chip was told nothing wrong", caught(there, "input", "the chip was told nothing wrong", "wait")


def main(a):
    work = Path(tempfile.mkdtemp(prefix="duniya-page-plant-")).resolve(); n = got = 0
    try:
        for what, by, ok in (heard_in_browser(Path(a[1]).resolve(), Path(a[2]).resolve(), work, *a[3:]) if a[:1] == ["--heard"] and len(a) in (3, 4) else in_browser(Path(a[1]).resolve(), a[3], work, a[4:] == ["built"]) if a[:1] == ["--page"] and a[2:3] == ["--twin"] else in_folder(work)):
            if not what.startswith("nothing"): n += 1; got += ok
            elif not ok: n += 1  # a check that is never content catches nothing
            print(f"{'caught  ' if ok else 'SURVIVED'} {what} [{by}]", flush=True)
    finally: shutil.rmtree(work)
    print(f"planted={n} caught={got} survived={n - got}")
    return 1 if n != got else 0


if __name__ == "__main__": sys.exit(main(sys.argv[1:]))
