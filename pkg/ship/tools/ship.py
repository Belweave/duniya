#!/usr/bin/env python3
"""Makes a game into one macOS .app that needs nothing of ours installed (D-148).

  ship.py APP.json [--out DIR] [--half DIR] [--models LIST]   makes DIR/NAME.app (DIR: out/ of the checkout) and prints a receipt: its size by part
  ship.py --check NAME.app                    holds a bundle against the rules below again
  ship.py --needs                             builds nothing: reads what the programs of finished games depend on, and refuses what is only for making one
  ship.py --clean                             removes the scratch folder and its build stores

APP.json lies in the folder of the game's program, a Blood package that provides `ship.Linked`; its paths are from there:
  name, identifier, version   as the player's Mac shows them; the player's folder is Library/Application Support/IDENTIFIER
  entry                       the program's main
  half                        the folder of the game half's sources, the one the hot image is made of
  icon                        a square PNG of 1024 dots, eight bits, red green blue alpha
  icon_small                  another of the same kind, for 32 dots and 16: fewer things, larger. Without it those are the first made small
  A manifest with no package.blood beside it brings no program: the engine's own for a game of one's own is built (`pkg/stage/app`), and
  `half` is the folder `game/src` unless it says another.
  packs                       [{file, credits: [files], made_by}]: each goes into Resources, its credits into Notices.txt
  A model that the level of such a game names (`kit.model`) is carried by itself: the built program says which. `credits.txt` beside it must say whose it is.
  models                      {list, credits: [files]}: a list of a level's lines (`pkg/props`), whose GLB files lie beside it. All go into Resources
`--half` takes the game half from another folder, for planted faults; `--models` another list, whose credits are `credits.txt` beside it.

The program is built in a scratch workspace that holds copies of the packages it depends on, and no others: what is not there
cannot be linked. The rules a bundle is held to are in `faults`. Signed ad hoc, for this Mac. Nothing is sent anywhere.
Exit: 0 made and every rule held; 1 a rule did not hold, and no bundle is left; 2 a wrong word or a part that is missing."""
import fcntl, hashlib, json, os, plistlib, re, shutil, struct, subprocess, sys, tempfile, time, zlib
from pathlib import Path

ROOT = Path(__file__).resolve().parents[3]
HOME = Path.home()
SCRATCH = Path(tempfile.gettempdir()).resolve() / ("duniya-ship-" + hashlib.sha256(str(ROOT).encode()).hexdigest()[:10])
def toolchain(): return re.search(r'toolchain:\s*"([^"]+)"', (ROOT / "workspace.blood").read_text()).group(1)
ENV = dict(os.environ, PATH=f"{HOME}/.blood/bin{os.pathsep}{os.environ.get('PATH', '')}")
# Blood refuses a package that pins an older Blood than the machine's default unless it is named here. Whoever has set it keeps the last word.
ENV["BLOOD_TOOLCHAIN"] = os.environ.get("BLOOD_TOOLCHAIN") or toolchain()
# What a game is made with and never shipped with: the daemon and all that speaks to it, and what reads an FBX, for a game carries the GLB of it.
LEFT_OUT = {"daemon", "cli", "cmd", "mcp", "jsonrpc", "headless", "sense", "fbx", "bring", "forge", "easel", "shelf"}
# Words that are in a program only if it can run a compiler, answer an agent, or be a project's daemon. All three are in bin/duniya.
MAKING = {b"--emit": "a compiler", b"tools/list": "an MCP server", b".duniya/": "the daemon"}


class Refused(Exception): pass


def run(*a, **k): return subprocess.run([str(x) for x in a], capture_output=True, text=True, env=ENV, **k)


# ---- the workspace ------------------------------------------------------------------------

def bare(text): return re.sub(r"//.*", "", text)
def needs(package): return re.findall(r'Dep\s*\{\s*name:\s*"([^"]+)"', bare(package.read_text()))


def of_blood(package):
    """Packages it depends on that come with Blood itself (`source: .Blood`): the lock pins them, and they are under Blood's licence."""
    return re.findall(r'Dep\s*\{\s*name:\s*"([^"]+)",\s*source:\s*\.Blood', re.sub(r"test_deps:\s*\[.*?\]", "", bare(package.read_text()), flags=re.S))


def packages():
    """Every package that may be linked: its folder and what it depends on, by its name."""
    found = {}
    for f in [*ROOT.glob("pkg/*/package.blood"), *ROOT.glob("vendor/*/pkg/*/package.blood")]:
        found[re.search(r'^\s*name:\s*"([^"]+)"', bare(f.read_text()), re.M).group(1)] = f.parent
    return found


def closure(first):
    have, todo, got = packages(), list(first), {}
    while todo:
        n = todo.pop()
        if n in got: continue
        if n in LEFT_OUT: raise Refused(f"the program depends on `{n}`, which is for making a game and is not shipped")
        if n not in have: raise Refused(f"no package is called `{n}`")
        f = have[n] / "package.blood"
        got[n] = have[n]; todo += [m for m in needs(f) if m not in of_blood(f)]
    return dict(sorted(got.items()))


# The programs that are given away: the engine's own for a game of one's own, and the grey room's.
GIVEN = ("pkg/stage/app",)


def light():
    """Read in every gate, for the app itself is only made in the full one. That it sees one is asked of it first: `cli` is never shipped."""
    try: closure(["cli"]); print("RED: `cli` was let through"); return 1
    except Refused: pass
    # The app picks up both short and streamed sounds. A hand-named pack goes in only once.
    with tempfile.TemporaryDirectory() as tmp:
        game = Path(tmp)
        manifest = game / "app.json"
        manifest.write_text(json.dumps({"name": "check", "identifier": "test.check", "packs": [{"file": "sounds/own.qoa"}]}))
        (game / "sounds/radio").mkdir(parents=True)
        for name in ["own.qoa", "radio/long.qoa", "tap.wav", "unused.txt"]:
            (game / "sounds" / name).touch()
        packs = app_of(manifest)["packs"]
        if sorted(p["file"] for p in packs) != ["sounds/own.qoa", "sounds/radio/long.qoa", "sounds/tap.wav"]:
            print(f"RED: sounds missing or doubled in app: {packs}")
            return 1
    for at in GIVEN:
        try: n = len(closure([m for m in needs(ROOT / at / "package.blood") if m != "game"]))
        except Refused as e: print(f"RED: {at}: {e}"); return 1
        print(f"{at}: {n} packages, none of them only for making a game")
    return 0


def copy_sources(a, b):
    """The Blood files of one package: no tests, nothing made, and no package that lies inside it."""
    for at, folders, files in os.walk(a):
        folders[:] = [f for f in folders if f not in ("out", "tools") and not (Path(at) / f / "package.blood").exists()]
        for f in files:
            if f.endswith(".blood") and not f.endswith("_tests.blood"):
                to = b / Path(at).relative_to(a) / f
                to.parent.mkdir(parents=True, exist_ok=True); shutil.copyfile(Path(at) / f, to)


# ---- whose hands are in it ----------------------------------------------------------------

# A camera that is carried moves as real ones did, by recordings that are other people's (`pkg/grip`). A game has those that it asks for and no others, and their credits go with it.
RECORDINGS = {"hands": (("standing", "walking", "running"), r"kit\.Held\b|\.(Shoulder|Hip|Stabilizer|Gimbal)\b"), "street": (("street",), r"\.Vehicle\b"), "hover": (("hover",), r"\.Drone\b")}
GRIP = ROOT / "pkg/grip"


def held_by(half):
    """Which recordings the game's half can ask for. Nobody has a camera held who does not say so by one of these words."""
    text = bare("\n".join(f.read_text() for f in sorted(Path(half).rglob("*.blood")))) if half else ""
    if not re.search(r"\bkit\.(shot|Shot|Held)\b", text): return []
    return [name for name, (_, word) in RECORDINGS.items() if re.search(word, text)]


def tapes():
    """Where each recording lies in BloodGrip's sources, and how its first row reads: that is in a program if it is."""
    found = {}
    for f in sorted((GRIP / "src").glob("*.blood")):
        for m in re.finditer(r"^priv fn (\w+)_tape\(\) -> Tape \{\n(.*?)^\}", f.read_text(), re.M | re.S): found[m.group(1)] = (f.name, m.group(0), re.search(r'"([^"]{60,})"', m.group(2)).group(1))
    return found


def leave_out(ws, half):
    """Takes every recording that the game has no use for out of the sources it is built of."""
    kept = {t for name in held_by(half) for t in RECORDINGS[name][0]}
    for tape, (file, text, _) in tapes().items():
        f = ws / "pkg/grip/src" / file
        if tape in kept or not f.exists(): continue
        f.write_text(f.read_text().replace(text, f"priv fn {tape}_tape() -> Tape {{ blank_tape() }}"))


def uncredited(program, notices):
    """What is wrong when a program has a recording in it and its notices do not say whose it is."""
    bad = []
    for name, (all_of_it, _) in RECORDINGS.items():
        there = [t for t in all_of_it if tapes()[t][2].encode() in program]
        if there and (GRIP / f"credits/{name}.txt").read_text().strip() not in notices: bad.append(f"credits: the program has the recording {', '.join(there)} in it, and the notices do not say whose it is")
    return bad


def beside(app):
    """The engine packages the game half uses besides `api`: what the package.blood beside its sources lists, in the order of their names."""
    if app["half"] is None: return []
    f = (app["folder"] / app["half"]).resolve().parent / "package.blood"
    names = set(needs(f)) - {"api"} if f.exists() else set()
    # An image has one manifest, so what `kit` is written with is listed too: as `pkg/daemon/src/stage.blood` does (`OF_KIT`), or the id would be another.
    return sorted(names | (set(needs(packages()["kit"] / "package.blood")) - {"api"} | {"core"} if "kit" in names else set()))


def assemble(app, half, half_id):
    ws = SCRATCH / "workspace"
    shutil.rmtree(ws, ignore_errors=True)
    used = closure([n for n in needs(app["program"] / "package.blood") if n != "game"] + (["api"] if half else []) + beside(app))
    for n, folder in used.items(): copy_sources(folder, ws / folder.relative_to(ROOT))
    copy_sources(app["program"], ws / "app")
    leave_out(ws, half)
    app["held_by"] = held_by(half)
    # A program with no game in it, a scene to look at, has no half and nothing that asks for its id.
    if half: put_half(app, half, half_id, ws)
    members = "".join(f'        "{p}",\n' for p in [*(str(f.relative_to(ROOT)) for f in used.values()), *(["half"] if half else []), "app"])
    (ws / "workspace.blood").write_text(f'Workspace {{\n    members: [\n{members}    ]\n    toolchain: "{toolchain()}"\n}}\n')
    # What comes with Blood is fetched by the lock's own lines, and a lock that names what nobody uses is refused.
    names = sorted({m for f in used.values() for m in of_blood(f / "package.blood")})
    entries = [re.search(r'    LockedDep \{\n      name: "' + re.escape(m) + r'"\n.*?\n    \}\n', (ROOT / "package.lock").read_text(), re.S)[0] for m in names]
    (ws / "package.lock").unlink(missing_ok=True)
    if entries: (ws / "package.lock").write_text("Lock {\n  deps: [\n" + "".join(entries) + "  ]\n}\n")
    return ws, used


def put_half(app, half, half_id, ws):
    copy_sources(half, ws / "half/src")
    more = "".join(f', Dep {{ name: "{n}" }}' for n in beside(app))
    (ws / "half/package.blood").write_text(f'Package {{\n    name: "game"\n    deps: [Dep {{ name: "api", allow_ffi: true }}{more}]\n' + '    caps: []\n    ffi: Ffi { symbols: ["duniya_image", "@indirect"] }\n}\n')
    text = lambda s: json.dumps(s, ensure_ascii=False).replace("$", "\\$")
    (ws / "app/src/built.blood").write_text(f'namespace built\n\npub const APP: ship.Built = ship.Built {{ name: {text(app["name"])}, identifier: {text(app["identifier"])}, version: {text(app["version"])}, half: "{half_id}", models: {str(bool(app.get("models"))).lower()} }}\n')


def half_id_of(app, half):
    """The id `pkg/live` gives an image of these sources: its own code says it."""
    tool = SCRATCH / "id"
    b = run("blood", "build", "--release", "ship.id.main", "-o", tool, cwd=ROOT)
    if b.returncode: raise Refused(f"ship.id was not built:\n{b.stdout}{b.stderr}")
    r = run(tool, ROOT / "pkg/api/src", half, SCRATCH / "id-of", toolchain(), *[f"{n}={packages()[n] / 'src'}" for n in beside(app)])
    if r.returncode: raise Refused(r.stderr.strip())
    return r.stdout.strip()


# ---- the icon -----------------------------------------------------------------------------

def png_of(rows, n):
    part = lambda kind, data: struct.pack(">I", len(data)) + kind + data + struct.pack(">I", zlib.crc32(kind + data))
    return b"\x89PNG\r\n\x1a\n" + part(b"IHDR", struct.pack(">IIBBBBB", n, n, 8, 6, 0, 0, 0)) + part(b"IDAT", zlib.compress(b"".join(b"\0" + bytes(r) for r in rows), 9)) + part(b"IEND", b"")


def dots_of(png, name):
    """The rows of a square PNG of 1024 dots, eight bits, four colours, each row written plain (no filter), as `png_of` makes them."""
    if png[:8] != b"\x89PNG\r\n\x1a\n" or struct.unpack(">IIBBBBB", png[16:29]) != (1024, 1024, 8, 6, 0, 0, 0): raise Refused(f"{name} is not a PNG of 1024 by 1024 dots, eight bits, with alpha")
    at, data = 8, b""
    while at < len(png):
        size, kind = struct.unpack(">I4s", png[at:at + 8])
        if kind == b"IDAT": data += png[at + 8:at + 8 + size]
        at += 12 + size
    raw = zlib.decompress(data)
    if any(raw[y * 4097] for y in range(1024)): raise Refused(f"{name} has filtered rows: write it with `png_of` of ship.py")
    return [raw[y * 4097 + 1:(y + 1) * 4097] for y in range(1024)]


def halved(rows, n):
    """Four dots into one, each counted by its alpha."""
    out = []
    for y in range(0, n, 2):
        a, b, row = rows[y], rows[y + 1], bytearray(n * 2)
        for x in range(0, n * 4, 8):
            four = (a[x:x + 4], a[x + 4:x + 8], b[x:x + 4], b[x + 4:x + 8]); alpha = sum(d[3] for d in four)
            if alpha:
                for c in range(3): row[x // 2 + c] = (sum(d[c] * d[3] for d in four) + alpha // 2) // alpha
            row[x // 2 + 3] = (alpha + 2) // 4
        out.append(bytes(row))
    return out


def argb(rows, n):
    """A picture of 16 or 32 dots as macOS wants it at one dot a point: alpha, red, green and blue one after another, each in runs of
    at most 128 bytes that are written as they are."""
    out = b"ARGB"
    for c in (3, 0, 1, 2):
        plane = b"".join(bytes(row[c::4]) for row in rows)
        for i in range(0, n * n, 128): out += bytes([len(plane[i:i + 128]) - 1]) + plane[i:i + 128]
    return out


def icns(png, name, small=None, small_name=""):
    """Every size macOS asks for, 1024 dots to 16. `small` is the drawing for 32 and 16."""
    rows, n, parts = dots_of(png, name), 1024, b""
    little = dots_of(small, small_name) if small else rows
    kinds = {1024: [b"ic10"], 512: [b"ic09", b"ic14"], 256: [b"ic08", b"ic13"], 128: [b"ic07"], 64: [b"ic12"], 32: [b"ic11", b"ic05"], 16: [b"ic04"]}
    while True:
        of = little if n <= 32 else rows
        for k in kinds[n]:
            data = argb(of, n) if k in (b"ic04", b"ic05") else png_of(of, n)
            parts += k + struct.pack(">I", len(data) + 8) + data
        if n == 16: return b"icns" + struct.pack(">I", len(parts) + 8) + parts
        little = halved(little, n)
        if n > 64: rows = halved(rows, n)
        n //= 2


def icon_of(app):
    small = app.get("icon_small", "")
    return icns((app["folder"] / app["icon"]).read_bytes(), app["icon"], (app["folder"] / small).read_bytes() if small else None, small)


# ---- the notices --------------------------------------------------------------------------

NOTICE = re.compile(r"^(UNICODE-)?(LICEN[SC]E|NOTICE|THIRD-PARTY-NOTICES)", re.I)


def notices(app, used):
    """The licence of everything inside: of each package that was linked, of Blood's own library, and the credits of each pack."""
    texts = {}  # each text once, under the names of all it is for
    def add(title, f):
        text = f.read_text().strip()
        if not text: raise Refused(f"{f} is empty")
        if title not in texts.setdefault(text, []): texts[text].append(title)
    for n, folder in used.items():
        up = [folder, *[p for p in folder.parents if p == ROOT or (ROOT in p.parents and (p / "LICENSE").exists())]]
        # The nearest folder with a licence is the package's project; what a package keeps deeper inside is its own too.
        home = next((p for p in up if (p / "LICENSE").exists()), None)
        if home is None: raise Refused(f"the package `{n}` has no licence")
        project = "Duniya" if home == ROOT else home.name
        for f in sorted(home.iterdir()):
            if NOTICE.match(f.name): add(f"{project}: {f.name}", f)
        for f in sorted(folder.rglob("*")):
            if f.is_file() and NOTICE.match(f.name): add(f"{n}: {f.name}", f)
    blood = ROOT / "compiler"                                                          # a kit brings its own (tools/install/package.sh)
    if not blood.is_dir(): blood = HOME / f".blood/toolchains/v{toolchain()}"
    if not (blood / "LICENSE").exists(): raise Refused(f"Blood's licence is not at {blood}")
    for f in sorted(blood.iterdir()):
        if NOTICE.match(f.name): add(f"Blood {toolchain()}, its runtime and library: {f.name}", f)
    for name in app.get("held_by", []): add(f"BloodGrip's recordings: {name}.txt", GRIP / f"credits/{name}.txt")
    for p in app["packs"]:
        if not p.get("credits"): raise Refused(f"the pack {p['file']} names no credits: say where it is from and its terms")
        for c in p["credits"]: add(f"{Path(p['file']).name}: {Path(c).name}", app["folder"] / c)
    line = "=" * 78
    return f"{app['name']} {app['version']}\n\nWhat is inside, and the terms it came under.\n" + "".join(f"\n{line}\n{', '.join(titles)}\n{line}\n\n{text}\n" for text, titles in texts.items())


# ---- the rules ----------------------------------------------------------------------------

def faults(app):
    """What is wrong with a bundle: nothing, if it may be handed over."""
    app, bad = Path(app).absolute(), []
    try: info = plistlib.loads((app / "Contents/Info.plist").read_bytes())
    except Exception as e: return [f"plist: Info.plist could not be read: {e}"]
    program = f"Contents/MacOS/{info['CFBundleExecutable']}"
    listed = {"Contents/Info.plist", program, "Contents/Resources/Icon.icns", "Contents/Resources/Notices.txt", "Contents/_CodeSignature/CodeResources", *(f"Contents/Resources/{p}" for p in info["DuniyaPacks"])}
    there = set()
    for f in sorted(app.rglob("*")):
        name = str(f.relative_to(app))
        if f.is_symlink(): bad.append(f"files: {name} is a link to {os.readlink(f)}"); continue
        if not f.is_file(): continue
        there.add(name)
        data = f.read_bytes()
        for word in {b"/Users/", b"/home/", b"/.blood", b"/private/", b"/Volumes/", os.fsencode(ROOT), os.fsencode(HOME)}:
            at = data.find(word)
            if at >= 0: bad.append(f"paths: {name} names a place outside: {data[at:at + 90].split(chr(0).encode())[0].decode(errors='replace')!r}")
    if there != listed: bad.append(f"files: not listed {sorted(there - listed)}, missing {sorted(listed - there)}")
    if program not in there: return bad
    data = (app / program).read_bytes()
    for word, what in MAKING.items():
        if word in data: bad.append(f"making: the program has {what} in it ({word.decode()!r})")
    bad += uncredited(data, (app / "Contents/Resources/Notices.txt").read_text() if (app / "Contents/Resources/Notices.txt").is_file() else "")
    if (kind := run("lipo", "-archs", app / program).stdout.strip()) != "arm64": bad.append(f"program: it is for {kind!r} and not arm64")
    libraries = [l.split(" (")[0].strip() for l in run("otool", "-L", app / program).stdout.splitlines()[1:]]
    for l in libraries:
        if not l.startswith(("/usr/lib/", "/System/Library/")): bad.append(f"libraries: it needs {l}, which is not the system's")
    if not libraries: bad.append("libraries: otool named none, so nothing was seen")
    s = run("codesign", "--verify", "--strict", "--deep", app)
    if s.returncode: bad.append(f"signature: {s.stderr.strip()}")
    return bad


def minimum(program):
    got = re.search(r"minos (\S+)", run("otool", "-l", program).stdout)
    if not got: raise Refused("the program does not say which macOS it is for")
    return got.group(1)


def size(folder): return sum(f.stat().st_size for f in Path(folder).rglob("*") if f.is_file())


def parts(app, program, packs):
    """The bytes of a finished bundle by part; together they are all of it. In the program `tables` say where a stop happened."""
    whole = (app / "Contents/MacOS" / program).stat().st_size
    said = dict(re.findall(r"Section (\w+): (\d+)", run("size", "-m", app / "Contents/MacOS" / program).stdout))
    code, tables = int(said["__text"]), int(said["__blood_loc"]) + int(said["__blood_blame"])
    in_folder = {p: (app / "Contents/Resources" / p).stat().st_size for p in packs}
    icon, notices = ((app / "Contents/Resources" / n).stat().st_size for n in ("Icon.icns", "Notices.txt"))
    rest = size(app) - whole - sum(in_folder.values()) - icon - notices
    return [("program", whole), ("of it code", code), ("of it tables", tables), *((f"pack {p}", n) for p, n in in_folder.items()), ("icon", icon), ("notices", notices), ("seal and Info.plist", rest), ("all", size(app))]


def with_models(app):
    """The models of a level among the packs: the list, with plain names, and each file once. Gives what the list is to say."""
    m = app.get("models")
    if not m: return None
    at = app["folder"] / m["list"]
    if not at.is_file(): raise Refused(f"the list of models {at} is not there")
    lines, files = [], {}
    for line in at.read_text().splitlines():
        if not line.strip() or line.strip().startswith("#"): continue
        name, place = line.strip().split(" at=", 1) if " at=" in line else (line.strip(), None)
        if place is None: raise Refused(f"{at.name}: the line '{line}' has no place: FILE.glb at=X,Y,Z")
        file = (at.parent / name).resolve()
        if not file.is_file(): raise Refused(f"the model {name} of {at.name} is not there")
        if files.setdefault(file.name, file) != file: raise Refused(f"two models are called {file.name}: give one another name")
        lines.append(f"{file.name} at={place}")
    if not m.get("credits"): raise Refused(f"the models of {at.name} name no credits: say where they are from and their terms")
    for file in files.values(): app["packs"].append({"file": str(file), "credits": [str(app["folder"] / c) for c in m["credits"]], "made_by": "whoever made the level"})
    return "\n".join(lines) + "\n"


def models_of_level(app, program):
    """The models, the pictures and the skies from files that the level and the light of a game of one's own name, as the program that was built says them,
    among the packs: each under the path it has in the game's folder, with the `credits.txt` beside it."""
    r = run(program, "models")
    if r.returncode: raise Refused(f"the program does not say which files its level has: {r.stderr.strip() or r.stdout.strip()}")
    for name in [l[6:] for l in r.stdout.splitlines() if l.startswith("model ")]:
        file = app["folder"] / name
        if not file.is_file(): raise Refused(f"the game names the file {name}, and it is not in {app['folder']}")
        if not (file.parent / "credits.txt").is_file():
            raise Refused(f"nobody says where {name} is from: write {Path(name).parent / 'credits.txt'} beside it, a line for each file there with who made it and on which terms it may be given away. It goes into the app's Notices.txt")
        app["packs"].append({"file": as_glb(app["folder"], name) if name.lower().endswith(".fbx") else name, "as": name, "credits": [str(Path(name).parent / "credits.txt")], "made_by": "whoever made the level"})


def as_glb(folder, name):
    """The GLB that a level is given for an FBX of its game's folder (`pkg/bring`), in a file under the same name: so the level is the same to the last bit, and its tapes play."""
    tool, to = SCRATCH / "fbx-to-glb", SCRATCH / "models" / name
    if not (tool.is_file() and tool in as_glb.built):
        b = run("blood", "build", "--release", "bring.convert.main", "-o", tool, cwd=ROOT)
        if b.returncode: raise Refused(f"what makes a GLB of an FBX was not built:\n{b.stdout}{b.stderr}")
        as_glb.built.add(tool)
    to.parent.mkdir(parents=True, exist_ok=True)
    r = run(tool, name, to, cwd=folder)
    if r.returncode: raise Refused(f"the model {name}: {r.stdout.strip()}")
    return str(to)
as_glb.built = set()


def in_bundle(pack): return pack.get("as") or Path(pack["file"]).name


def app_of(manifest):
    """What an app.json says, and where its program is: beside it, or the engine's own for a game that brings none. `pkg/page` reads it here too."""
    app = json.loads(manifest.read_text()); app["folder"] = manifest.parent
    own = (manifest.parent / "package.blood").exists()
    app["program"] = manifest.parent if own else ROOT / "pkg/stage/app"
    if not own:
        app.setdefault("entry", "stage_app.main"); app.setdefault("half", "game/src"); app.setdefault("packs", [])
        # The sounds of the game's own go in by themselves: the level names them, and the program reads them by their file names.
        have = {p["file"] for p in app["packs"]}
        for p in sorted((manifest.parent / "sounds").rglob("*")):
            if p.suffix not in (".wav", ".qoa") or not p.is_file(): continue
            f = str(p.relative_to(manifest.parent))
            if f not in have:
                app["packs"].append({"file": f, "credits": ["sounds/CREDITS.txt"], "made_by": "whoever made the game"})
    if not re.fullmatch(r"[A-Za-z0-9-]+(\.[A-Za-z0-9-]+)+", app["identifier"]): raise Refused(f"{app['identifier']!r} is not a bundle identifier")
    if "/" in app["name"]: raise Refused("a name has no / in it")
    return app


def metal_libraries(saved):
    """Pair the compiler's libraries with bgpu's key for the exact Metal source. Runtime compilation remains the fallback."""
    sources = sorted(saved.glob("*.metal"))
    if not sources or run("xcrun", "--find", "metal").returncode: return
    libraries = bytearray()
    for source in sources:
        if not source.stem.isdecimal(): continue
        compiled = run("xcrun", "metal", "-fmetal-math-mode=relaxed", "-fpreserve-invariance",
                       source.name, "-o", "library.metallib", cwd=saved)
        if compiled.returncode:
            print("Metal will compile at launch:", compiled.stderr[:240], file=sys.stderr)
            return
        data = (saved / "library.metallib").read_bytes()
        libraries.extend(struct.pack("<QQ", int(source.stem), len(data)))
        libraries.extend(data)
    if libraries: (saved / "opening.air").write_bytes(libraries)


def make(manifest, out, half=None, models=None):
    began = time.time()
    manifest = Path(manifest).resolve()
    app = app_of(manifest)
    if models: app["models"] = {"list": str(Path(models).resolve()), "credits": [str(Path(models).resolve().parent / "credits.txt")]}
    listed = with_models(app)
    half = Path(half).resolve() if half else (app["folder"] / app["half"]).resolve()
    for p in app["packs"]:
        if p.get("credits") == ["sounds/CREDITS.txt"] and not (app["folder"] / "sounds/CREDITS.txt").is_file(): raise Refused("the game has sounds of its own and no sounds/CREDITS.txt: write there where each is from and on what terms, for it goes into the app's notices")
        if not (app["folder"] / p["file"]).is_file(): raise Refused(f"the pack {p['file']} is not there: {p.get('made_by', 'nobody says what')} makes it")
    SCRATCH.mkdir(parents=True, exist_ok=True)
    the_id = half_id_of(app, half)
    ws, used = assemble(app, half, the_id)
    b = run("blood", "build", "--release", app["entry"], "-o", SCRATCH / "program", cwd=ws)
    if b.returncode: raise Refused(f"it was not built:\n{b.stdout}{b.stderr}")
    if app["program"] == ROOT / "pkg/stage/app": models_of_level(app, SCRATCH / "program")
    text = notices(app, used)
    # Made whole beside where it goes, and moved there only when every rule held.
    new, final = Path(out) / ".making" / f"{app['name']}.app", Path(out) / f"{app['name']}.app"
    shutil.rmtree(new.parent, ignore_errors=True)
    (new / "Contents/MacOS").mkdir(parents=True); (new / "Contents/Resources").mkdir()
    program = app["identifier"].split(".")[-1]
    shutil.copy(SCRATCH / "program", new / "Contents/MacOS" / program)
    for p in app["packs"]:
        to = new / "Contents/Resources" / in_bundle(p)
        to.parent.mkdir(parents=True, exist_ok=True); shutil.copyfile(app["folder"] / p["file"], to)
    if listed is not None: (new / "Contents/Resources/models.txt").write_text(listed)
    (new / "Contents/Resources/Notices.txt").write_text(text)
    (new / "Contents/Resources/Icon.icns").write_bytes(icon_of(app))
    packs = [in_bundle(p) for p in app["packs"]]
    if listed is not None: packs.append("models.txt")
    if app["program"] == ROOT / "pkg/stage/app":
        # Ask the actual executable to draw frame zero without opening a window or a sound device.
        with tempfile.TemporaryDirectory(dir=SCRATCH) as home:
            def prepare(step):
                result = subprocess.run([str((new / "Contents/MacOS" / program).resolve()), step], cwd="/",
                                        env={"HOME": home, "PATH": "/usr/bin:/bin"}, capture_output=True, text=True)
                if result.returncode: raise Refused(f"the first place could not be prepared: {result.stderr or result.stdout[-800:]}")
            prepare("bake")
            saved = Path(home) / "Library/Application Support" / app["identifier"]
            metal_libraries(saved)
            for name in ("opening.bin", "opening.air", "opening.png", "opening.metallib"):
                if name in packs: raise Refused(f"{name} is reserved for the first place")
                # The driver's archive and frame zero must come from the very same libraries as play.
                if name == "opening.png" and "opening.air" in packs:
                    prepare("seal")
                    (saved / "live.png").replace(saved / name)
                if name in ("opening.metallib", "opening.air") and not (saved / name).is_file(): continue
                if not (saved / name).is_file(): raise Refused(f"the first place lacks {name}")
                shutil.copyfile(saved / name, new / "Contents/Resources" / name)
                packs.append(name)
    (new / "Contents/Info.plist").write_bytes(plistlib.dumps({
        "CFBundleName": app["name"], "CFBundleDisplayName": app["name"], "CFBundleIdentifier": app["identifier"], "CFBundleExecutable": program,
        "CFBundleShortVersionString": app["version"], "CFBundleVersion": app["version"], "CFBundlePackageType": "APPL", "CFBundleInfoDictionaryVersion": "6.0",
        "CFBundleIconFile": "Icon", "LSMinimumSystemVersion": minimum(SCRATCH / "program"), "LSApplicationCategoryType": "public.app-category.games",
        "NSHighResolutionCapable": True, "NSPrincipalClass": "NSApplication",
        "DuniyaPacks": sorted(packs), "DuniyaHalf": the_id}))
    s = run("codesign", "--force", "--sign", "-", "--identifier", app["identifier"], new)
    if s.returncode: raise Refused(f"it could not be signed: {s.stderr}")
    bad = faults(new)
    if bad:
        shutil.rmtree(new.parent)
        for b in bad: print(f"NOT HELD {b}")
        return 1
    if final.exists():
        if not (final / "Contents/Info.plist").exists() or b"DuniyaHalf" not in (final / "Contents/Info.plist").read_bytes(): raise Refused(f"{final} is there and was not made by this tool")
        shutil.rmtree(final)
    new.rename(final); shutil.rmtree(new.parent)
    print(f"shipped {final}\n  half={the_id}")
    for what, n in parts(final, program, packs): print(f"  {n:>10,} bytes  {what}")
    print(f"  packages: {' '.join(used)}\n  held: files paths making credits libraries program signature; seconds={time.time() - began:.0f}")
    return 0


def clean():
    for o in (HOME / ".cache/blood/v1/ws").glob("*/origin"):
        if f'"physical_path":"{SCRATCH}/' in o.read_text(errors="replace"): shutil.rmtree(o.parent)
    shutil.rmtree(SCRATCH, ignore_errors=True); print(f"cleaned {SCRATCH} and its build stores")


def main(a):
    if a == ["--clean"]: clean(); return 0
    if a == ["--needs"]: return light()
    if len(a) == 2 and a[0] == "--check":
        bad = faults(a[1])
        for b in bad: print(f"NOT HELD {b}")
        if not bad: print("held: files paths making credits libraries program signature")
        return 1 if bad else 0
    out, half, models = ROOT / "out", None, None
    while len(a) > 2 and a[-2] in ("--out", "--half", "--models"):
        if a[-2] == "--out": out = Path(a[-1])
        elif a[-2] == "--models": models = a[-1]
        else: half = a[-1]
        a = a[:-2]
    if len(a) != 1 or a[0].startswith("-"): print(__doc__); return 2
    try:
        # One at a time in the scratch folder: of two at once Blood gives up the older build, and one app could be made with the other's program.
        SCRATCH.mkdir(parents=True, exist_ok=True)
        with open(SCRATCH / "turn", "w") as turn:
            fcntl.flock(turn, fcntl.LOCK_EX)
            return make(a[0], out, half, models)
    except (Refused, OSError, KeyError, ValueError) as e: print(f"REFUSED: {e}"); return 2


if __name__ == "__main__": sys.exit(main(sys.argv[1:]))
