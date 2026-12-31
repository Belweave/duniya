#!/usr/bin/env python3
"""Makes a game into a folder that any plain web server can serve, to be played in a browser (D-164).

  page.py APP.json [--out DIR] [--half DIR]   makes DIR/page (DIR: out/ of the checkout) and prints a receipt: its size by part
  page.py --twin APP.json                     the same, and then the same sources as a program of this Mac, to hold the page against; says where it is
  page.py --check DIR/page                    holds a folder against the rules below again
  page.py --clean                             removes the scratch folder and its build stores

What stands before the first picture is the game's, and nothing if it brings nothing: `"front": "page/front.html"` in `page` is a piece of HTML of its own with its `<style>`.
README.md says what it can use. Words that a player needs before the first click are the game's own marks (`kit.Frame.waits`).

The sounds that the game's level names go with it, packed to a fifth (`pkg/sound`, QOA), and are fetched when the first picture is there; one that the level wants
`first` is there before. `"whole": ["sounds/rain.wav"]` in `page` sends that one as it is. A WAV that the level does not name stays at home.

APP.json is the one `pkg/ship/tools/ship.py` makes an app of, with a `page` in it: the `folder` of the page's own package beside the
program and its `entry`. One with no package.blood beside it brings no program: the engine's own
is taken (`pkg/stage/app`, and `page` in it), and `page` need say nothing. The scratch workspace is ship's too, with that package
and `pkg/page` in it: what is not there cannot be linked. `"half": null` says that a program of its own has no game in it: a scene to look at.

The folder: index.html; bgpu's JavaScript as it is and ours; the program; each pack; notices.txt. Every name but the first and the last has
the file's own hash in it, so a server may let a browser keep them for ever and none can be of another build than the rest.
The rules are in `faults`. Nothing is sent anywhere.
Exit: 0 made and every rule held; 1 a rule did not hold, and no folder is left; 2 a wrong word or a part that is missing."""
import base64, fcntl, gzip, hashlib, html as text_of, json, os, re, shutil, struct, sys, tempfile, threading, time
from pathlib import Path

ROOT = Path(__file__).resolve().parents[3]
sys.dont_write_bytecode = True
sys.path.insert(0, str(ROOT / "pkg/ship/tools"))
import ship
from ship import Refused

# Its own, so that a page and an app can be made at once.
ship.SCRATCH = SCRATCH = Path(tempfile.gettempdir()).resolve() / ("duniya-page-" + hashlib.sha256(str(ROOT).encode()).hexdigest()[:10])
WEB, BGPU = ROOT / "pkg/page/web", ROOT / "vendor/bgpu/pkg/bgpu-hal/web/bgpu.js"
# See README.md for the linked door and what the choices of --opt weigh and how fast they are.
WASM = ["--release", "--lto", "full", "--opt", "s", "--target", "wasm32-unknown-unknown", "--emit", "cdylib"]


def read(manifest):
    manifest = Path(manifest).resolve()
    app = ship.app_of(manifest)
    if app["program"] == app["folder"]: app.setdefault("page", None)
    else: app["page"] = {"folder": str(ROOT / "pkg/stage/app/page"), "entry": "stage_page.start", **app.get("page", {})}
    if not app["page"]: raise Refused(f"{manifest} says nothing of a `page`")
    for p in app["packs"]:
        if not (app["folder"] / p["file"]).is_file(): raise Refused(f"the pack {p['file']} is not there: {p.get('made_by', 'nobody says what')} makes it")
    return app


def workspace(app, half):
    """Ship's workspace, and in it the page's package and `pkg/page`. Answers it, its packages and the half's id."""
    SCRATCH.mkdir(parents=True, exist_ok=True)
    the_id = ship.half_id_of(app, half) if half else "none"
    ws, used = ship.assemble(app, half, the_id)
    own = app["folder"] / app["page"]["folder"]
    more = {n: f for n, f in ship.closure([n for n in ship.needs(own / "package.blood") if (n not in used and ship.packages().get(n))]).items() if n not in used}
    for n, folder in more.items(): ship.copy_sources(folder, ws / folder.relative_to(ROOT))
    ship.copy_sources(own, ws / "page")
    f = ws / "workspace.blood"
    f.write_text(f.read_text().replace('        "app",\n', '        "app",\n        "page",\n' + "".join(f'        "{d.relative_to(ROOT)}",\n' for d in more.values())))
    return ws, {**used, **more}, the_id


def without_page(ws):
    """The workspace once more, without the page's own package, to build the program itself in: Blood (0.0.26) takes what another package uses for no program."""
    alone = SCRATCH / "alone"
    shutil.rmtree(alone, ignore_errors=True); shutil.copytree(ws, alone, ignore=lambda at, names: ["page"] if Path(at) == ws else [])
    f = alone / "workspace.blood"; f.write_text(f.read_text().replace('        "page",\n', ""))
    return alone


def sounds_of(app, program):
    """Takes out of the packs every sound that the level does not name, and puts the others as they are sent: packed, and whether they are to come first."""
    r = ship.run(program, "models")
    if r.returncode: raise Refused(f"the program does not say which sounds its level has: {r.stderr.strip() or r.stdout.strip()}")
    said = lambda kind: [l[len(kind) + 1:] for l in r.stdout.splitlines() if l.startswith(kind + " ")]
    named, first, whole = dict.fromkeys(said("sound")), said("first"), app["page"].get("whole", [])
    if (left := [w for w in whole if w not in named]): raise Refused(f"`whole` in the app.json names {left[0]}, and the level has no such sound")
    have = {p["file"]: p for p in app["packs"] if p["file"].endswith((".wav", ".qoa"))}
    app["packs"] = [p for p in app["packs"] if p["file"] not in have]
    for name in named:
        if not (app["folder"] / name).is_file(): raise Refused(f"the level names the sound {name}, and it is not in {app['folder']}")
        app["packs"].append({"credits": ["sounds/CREDITS.txt"], **have.get(name, {}), "file": name, "sound": True, "later": name not in first})
    # A long sound is packed already.
    todo = [n for n in named if n not in whole and not n.endswith(".qoa")]
    if todo:
        tool, to = SCRATCH / "sound-tool", SCRATCH / "packed"
        build(ROOT, "host.sound_tool.main", tool, "--release")
        shutil.rmtree(to, ignore_errors=True); to.mkdir()
        r = ship.run(tool, "pack", *[x for i, n in enumerate(todo) for x in (app["folder"] / n, to / f"{i}.qoa")])
        if r.returncode: raise Refused(f"the sounds were not packed:\n{r.stdout}{r.stderr}")
        for i, n in enumerate(todo): next(p for p in app["packs"] if p["file"] == n)["packed"] = to / f"{i}.qoa"
        print(r.stdout.replace(str(app["folder"]) + "/", ""), end="")


# Every word by which a game asks to be heard: its own sounds, a noise it plays, feet, what groans, a lamp that hums. `kit` starts none by itself.
HEARD = re.compile(r"(?i)sound|plays|\bcues?\b|\bCue\b|groan|\bhum\b|(?<!let )\bsteps\s*[:=]")


def can_be_heard(half): return any(HEARD.search(ship.bare(f.read_text())) for f in Path(half).glob("**/*.blood") if not f.name.endswith("_tests.blood"))


def tried(ws, entry, to, *how):
    """Builds, and answers what went wrong: nothing, or one thing."""
    b = ship.run("blood", "build", *how, entry, "-o", to, cwd=ws)
    return [f"it was not built:\n{b.stdout}{b.stderr}"] if b.returncode else []


def build(ws, entry, to, *how):
    for why in tried(ws, entry, to, *how): raise Refused(why)


# ---- the rules ----------------------------------------------------------------------------

def leb(b, i):
    r = s = 0
    while True:
        r |= (b[i] & 127) << s; s += 7; i += 1
        if b[i - 1] < 128: return r, i


def door(module):
    """What a module of WebAssembly asks for, and what it gives."""
    if module[:8] != b"\0asm\1\0\0\0": raise Refused("the program is no module of WebAssembly")
    i, asks, gives = 8, [], []
    def word(i):
        n, i = leb(module, i); return module[i:i + n].decode(), i + n
    while i < len(module):
        kind = module[i]; size, i = leb(module, i + 1); end = i + size
        if kind in (2, 7):
            n, i = leb(module, i)
            for _ in range(n):
                name, i = word(i)
                if kind == 2:
                    under = name; name, i = word(i); what = module[i]; asks.append((under, name, what)); i += 1
                    if what != 0: raise Refused(f"the program asks for {under}.{name}, which is no function")
                    _, i = leb(module, i)
                else: gives.append(name); _, i = leb(module, i + 1)
        i = end
    return asks, gives


# A word that is in a file only if something is to be fetched, sent or opened elsewhere. `//` alone is a comment.
ELSEWHERE = re.compile(rb"""(?:https?|wss?|ftp):(?://|\\/\\/)[^\s"'`<>)]*|["'`(]//[a-z0-9.-]+\.[a-z]{2,}""", re.I)


def policy(html):
    """What the browser is told to refuse: every address but this page's own server's, and every script but these."""
    script = re.search(r'<script type="module">(.*?)</script>', html, re.S).group(1)
    seal = base64.b64encode(hashlib.sha256(script.encode()).digest()).decode()
    return f"default-src 'none'; script-src 'self' 'wasm-unsafe-eval' 'sha256-{seal}'; connect-src 'self'; style-src 'unsafe-inline'; img-src data:; font-src data:; base-uri 'none'; form-action 'none'"


RULES = "files names sizes sounds front paths root elsewhere making credits policy asks"


# What a front may not be: a program, or something that is fetched. The browser would refuse both, and nobody would be told.
NO_FRONT = re.compile(r"""<\s*(script|iframe|object|embed|link|meta|base|form)\b|\son\w+\s*=|javascript:|(?:src|srcset|href)\s*=\s*["']?(?!data:|\#|["'\s])|url\(\s*["']?(?!data:)|@import""", re.I)


def front_of(app):
    """What stands before the first picture: the game's own piece of HTML, or nothing."""
    if "hint" in app["page"]: raise Refused("the app.json has a `hint` for the page. Those words are the game's own now, like all others: in words.blood, `if f.waits { .. }` (WORDS.md)")
    front = app["page"].get("front")
    if not front: return ""
    if not (app["folder"] / front).is_file(): raise Refused(f"the front of the page, {front}, is not in {app['folder']}")
    text = (app["folder"] / front).read_text()
    if (bad := NO_FRONT.search(text)): raise Refused(f"the front of the page, {front}, has {bad.group(0).strip()!r} in it: it is HTML and style, no program, and what it shows is inside it (`data:`)")
    return text


def cut_short(data):
    """Why a sound of a page is not whole, or nothing. The program reads it by the same rule; here it is told before anybody visits."""
    if data[:4] == b"RIFF":
        at = 12
        while at + 8 <= len(data):
            n = struct.unpack("<I", data[at + 4:at + 8])[0]
            if data[at:at + 4] == b"data": return None if n >= 0xFFFFFF00 or at + 8 + n <= len(data) else f"it says {n} bytes of sound and has {len(data) - at - 8}"
            at += 8 + n + (n & 1)
        return "it has no sound in it"
    if data[:4] != b"qoaf" or len(data) < 16: return "it is no sound file"
    want, had, at = struct.unpack(">I", data[4:8])[0], 0, 8
    while had < want:
        if at + 8 > len(data): return f"it has {had} of {want} samples"
        n, size = struct.unpack(">HH", data[at + 4:at + 8])
        if not n or size < 16 or at + size > len(data): return f"it has {had} of {want} samples"
        had += n; at += size
    return None


def faults(folder):
    """What is wrong with a page: nothing, if it may be served."""
    folder, bad = Path(folder).absolute(), []
    try:
        html = (folder / "index.html").read_text()
        what = json.loads(re.search(r"^play\(\{ Host, \.\.\.(\{.*\}) \}\)$", html, re.M).group(1))
        ours = re.findall(r"^import \{ \w+ \} from '\./([^']+)'$", html, re.M)
        packs = {**what["packs"], **what.get("later", {})}
        named, brought = {what["module"], *packs}, {n for v in packs.values() for n in ([v] if isinstance(v, str) else [n for n, _ in v])}
    except (OSError, AttributeError, KeyError, ValueError) as e: return [f"index: index.html could not be read: {e!r}"]
    there = {}
    for f in sorted(folder.rglob("*")):
        name = str(f.relative_to(folder))
        if f.is_symlink(): bad.append(f"files: {name} is a link to {os.readlink(f)}")
        elif f.is_file(): there[name] = f.read_bytes()
    listed = {"index.html", "notices.txt", *ours, *named}
    if set(there) != listed: bad.append(f"files: not listed {sorted(set(there) - listed)}, missing {sorted(listed - set(there))}")
    for name, data in there.items():
        if name in ours or name in named:
            if hashlib.sha256(data).hexdigest()[:12] not in name.split("."): bad.append(f"names: {name} does not have its own hash in its name")
        if name in packs and not isinstance(packs[name], str):
            at = 0
            for n, size in packs[name]:
                if (why := cut_short(data[at:at + size])): bad.append(f"sounds: {n} is cut short: {why}")
                at += size
            if at != len(data): bad.append(f"sounds: {name} has {len(data)} bytes, and what lies in it {at}")
        if name in named and what["sizes"].get(name) != len(data): bad.append(f"sizes: {name} has {len(data)} bytes and the page waits for {what['sizes'].get(name)}")
        for w in {b"/Users/", b"/home/", b"/.blood", b"/private/", b"/Volumes/", os.fsencode(ROOT), os.fsencode(Path.home())}:
            at = data.find(w)
            if at >= 0: bad.append(f"paths: {name} names a place outside: {data[at:at + 90].split(chr(0).encode())[0].decode(errors='replace')!r}")
        # The notices name where things are from, for a person. In the program they are words of bgpu's shader reader: it can fetch
        # nothing, for `asks` below is all it can do.
        if name == "index.html" or name in ours:
            for m in ELSEWHERE.findall(data): bad.append(f"elsewhere: {name} names another server: {m[:90].decode(errors='replace')!r}")
        # The page may lie in any folder of a server: `/demos/one/`.
        if name == "index.html" or name in ours:
            for m in re.findall(rb"""(?:src=|href=|from |import |import\(|fetch\(|url\()\s*["'`]?(/[\w.-][^"'`\s)]*)""", data): bad.append(f"root: {name} asks for {m[:90].decode(errors='replace')!r}, from the server's root and not from beside itself")
        for w, making in ship.MAKING.items():
            if w in data: bad.append(f"making: {name} has {making} in it ({w.decode()!r})")
    for s in what.get("sounds", []):
        if s not in brought: bad.append(f"sounds: the level names {s}, and the page does not bring it")
    if len(re.findall(r"<script\b", html, re.I)) != 1: bad.append("front: there is a second program in index.html")
    if policy(html) not in html: bad.append("policy: index.html does not forbid the browser every server but its own")
    if what["module"] not in there or not set(ours) <= set(there): return bad
    bad += ship.uncredited(there[what["module"]], there.get("notices.txt", b"").decode())
    try: asks, gives = door(there[what["module"]])
    except (Refused, IndexError, UnicodeDecodeError) as e: return [*bad, f"program: {e}"]
    offered = set(re.findall(r"\b((?:bgpu|duniya)_\w+):", b"".join(there[o] for o in ours).decode()))
    for under, name, _ in asks:
        if under != "env" or name not in offered: bad.append(f"asks: the program asks for {under}.{name}, which the page does not give")
    for name in ("duniya_start", "memory", "blood_alloc", "blood_free"):
        if name not in gives: bad.append(f"asks: the program does not give {name}, which the page calls")
    return bad


# ---- making it ----------------------------------------------------------------------------

def named(name, data):
    stem, dot, end = name.rpartition("."); return f"{stem}.{hashlib.sha256(data).hexdigest()[:12]}.{end}"


def lay(app, program, notices, new):
    """Writes the folder. Answers its parts: what each is, and its name there."""
    shutil.rmtree(new, ignore_errors=True); new.mkdir(parents=True)
    parts = {}
    def put(what, name, data): name = named(name, data); (new / name).write_bytes(data); parts[what] = name; return name
    module = put("program", app["identifier"].split(".")[-1] + ".wasm", program)
    packs, later = {}, {}
    for p in app["packs"]:
        if not p.get("sound"): packs[put(f"pack {ship.in_bundle(p)}", Path(p["file"]).name, (app["folder"] / p["file"]).read_bytes())] = ship.in_bundle(p)
    # All sounds lie in one file, one behind the other, and those that are to come first in another: one question to the server and not forty-eight, and no sound lies on
    # the server by itself for others to take, which some terms forbid.
    for into, when in ((packs, "before the first picture"), (later, "after it")):
        of = [(ship.in_bundle(p), (p.get("packed") or app["folder"] / p["file"]).read_bytes()) for p in app["packs"] if p.get("sound") and bool(p["later"]) == (into is later)]
        if of: into[put(f"sounds, {when}: {' '.join(n for n, _ in of)}", "sounds.pack", b"".join(b for _, b in of))] = [[n, len(b)] for n, b in of]
    what = {"module": module, "packs": packs, "sizes": {n: (new / n).stat().st_size for n in (module, *packs, *later)}}
    if later: what["later"] = later
    if (sounds := [ship.in_bundle(p) for p in app["packs"] if p.get("sound")]): what["sounds"] = sounds
    fill = {"title": text_of.escape(app["name"]), "front": front_of(app), "notices": "notices.txt", "bgpu": put("bgpu's JavaScript", "bgpu.js", BGPU.read_bytes()), "page": put("our JavaScript", "page.js", (WEB / "page.js").read_bytes()), "what": json.dumps(what)}
    html = re.sub(r"\{(title|front|notices|bgpu|page|what)\}", lambda m: fill[m.group(1)], (WEB / "index.html").read_text())
    (new / "index.html").write_text(html.replace("{policy}", policy(html)))
    (new / "notices.txt").write_text(notices)
    return {**parts, "index.html": "index.html", "notices.txt": "notices.txt"}


def names_a_file(source):
    """Whether a game's source names a file that the page has to carry: a model, a picture, a sky, a sound, or a face for its words."""
    return bool(re.search(r"kit\.(model|sound)\(|\.(glb|fbx|png|hdr|ttf|otf)\b", source))


def make(manifest, out, half=None):
    # Two at a time, each in a scratch folder of its own: a third one of this checkout waits here, and until this process ends.
    global turn, SCRATCH
    first = SCRATCH
    for at, how in ((first, fcntl.LOCK_EX | fcntl.LOCK_NB), (first.with_name(first.name + "-2"), fcntl.LOCK_EX | fcntl.LOCK_NB), (first, fcntl.LOCK_EX)):
        at.mkdir(parents=True, exist_ok=True); turn = open(at / "turn", "w")
        try: fcntl.flock(turn, how)
        except BlockingIOError: continue
        ship.SCRATCH = SCRATCH = at; break
    began = time.time()
    app = read(manifest)
    half = Path(half).resolve() if half else app["half"] and (app["folder"] / app["half"]).resolve()
    ws, used, the_id = workspace(app, half)
    said = ws / "page/src/heard.blood"
    if half and said.is_file() and not can_be_heard(half): said.write_text(said.read_text().replace("CAN_BE: bool = true", "CAN_BE: bool = false"))
    pages = threading.Thread(target=lambda: failed.extend(tried(ws, app["page"]["entry"], SCRATCH / "page.wasm", *WASM)))
    failed = []; pages.start()
    # A level says which files it has only when it runs: the same program is made for this machine and asked. Only a game that names one waits for that.
    asks = app["program"] != app["folder"] and any(names_a_file(f.read_text()) for f in half.glob("*.blood"))
    if asks: failed.extend(tried(without_page(ws), app["entry"], SCRATCH / "asked"))
    pages.join()
    if failed: raise Refused(failed[0])
    if asks:
        ship.models_of_level(app, SCRATCH / "asked")
        sounds_of(app, SCRATCH / "asked")
    elif app["program"] != app["folder"]: app["packs"] = [p for p in app["packs"] if not p["file"].endswith((".wav", ".qoa"))]
    notices = ship.notices(app, used)
    new, final = Path(out) / ".making-page", Path(out) / "page"
    parts = lay(app, (SCRATCH / "page.wasm").read_bytes(), notices, new)
    bad = faults(new)
    if bad:
        shutil.rmtree(new)
        for b in bad: print(f"NOT HELD {b}")
        return 1
    if final.exists():
        if not (final / "index.html").exists() or "play({ Host" not in (final / "index.html").read_text(): raise Refused(f"{final} is there and was not made by this tool")
        shutil.rmtree(final)
    new.rename(final)
    print(f"made {final}\n  half={the_id}")
    raw = {w: (final / n).read_bytes() for w, n in parts.items()}
    for w, data in {**raw, "all": None}.items():
        a, b = (len(data), len(gzip.compress(data, 9))) if data is not None else (sum(map(len, raw.values())), sum(len(gzip.compress(d, 9)) for d in raw.values()))
        print(f"  {a:>10,} bytes  {b:>10,} gzipped  {w}")
    print(f"  packages: {' '.join(used)}\n  held: {RULES}; seconds={time.time() - began:.0f}")
    return 0


def twin(manifest):
    """The program itself, for this Mac, laid out as an app so that it finds its packs, and nothing more: for the check only. From the workspace
    that `make` left."""
    app, ws = read(manifest), SCRATCH / "workspace"
    at = SCRATCH / "twin.app/Contents"
    shutil.rmtree(SCRATCH / "twin.app", ignore_errors=True); (at / "MacOS").mkdir(parents=True); (at / "Resources").mkdir()
    build(without_page(ws), app["entry"], at / "MacOS/twin", "--release")
    for p in app["packs"]: shutil.copyfile(app["folder"] / p["file"], at / "Resources" / Path(p["file"]).name)
    print(f"twin {at / 'MacOS/twin'}")
    return 0


def main(a):
    if a == ["--clean"]:
        ship.clean(); ship.SCRATCH = SCRATCH.with_name(SCRATCH.name + "-2"); ship.clean(); return 0
    try:
        if len(a) == 2 and a[0] == "--twin": return make(a[1], ROOT / "out") or twin(a[1])
        if len(a) == 2 and a[0] == "--check":
            bad = faults(a[1])
            for b in bad: print(f"NOT HELD {b}")
            if not bad: print(f"held: {RULES}")
            return 1 if bad else 0
        out, half = ROOT / "out", None
        while len(a) > 2 and a[-2] in ("--out", "--half"):
            if a[-2] == "--out": out = Path(a[-1])
            else: half = a[-1]
            a = a[:-2]
        if len(a) != 1 or a[0].startswith("-"): print(__doc__); return 2
        return make(a[0], out, half)
    except (Refused, OSError, KeyError, ValueError) as e: print(f"REFUSED: {e}"); return 2


if __name__ == "__main__": sys.exit(main(sys.argv[1:]))
