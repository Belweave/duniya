#!/usr/bin/env python3
"""Makes a game into one macOS .app that needs nothing of ours installed (D-148).

  ship.py APP.json [--out DIR] [--half DIR]   makes DIR/NAME.app (DIR: out/ of the checkout) and prints a receipt: its size by part
  ship.py --check NAME.app                    holds a bundle against the rules below again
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
`--half` takes the game half from another folder, for planted faults.

The program is built in a scratch workspace that holds copies of the packages it depends on, and no others: what is not there
cannot be linked. The rules a bundle is held to are in `faults`. Signed ad hoc, for this Mac. Nothing is sent anywhere.
Exit: 0 made and every rule held; 1 a rule did not hold, and no bundle is left; 2 a wrong word or a part that is missing."""
import hashlib, json, os, plistlib, re, shutil, struct, subprocess, sys, tempfile, time, zlib
from pathlib import Path

ROOT = Path(__file__).resolve().parents[3]
HOME = Path.home()
SCRATCH = Path(tempfile.gettempdir()).resolve() / ("duniya-ship-" + hashlib.sha256(str(ROOT).encode()).hexdigest()[:10])
ENV = dict(os.environ, PATH=f"{HOME}/.blood/bin{os.pathsep}{os.environ.get('PATH', '')}")
# What a game is made with and never shipped with: the daemon and all that speaks to it.
LEFT_OUT = {"daemon", "cli", "cmd", "mcp", "jsonrpc", "headless", "sense"}
# Words that are in a program only if it can run a compiler, answer an agent, or be a project's daemon. All three are in bin/duniya.
MAKING = {b"--emit": "a compiler", b"tools/list": "an MCP server", b".duniya/": "the daemon"}


class Refused(Exception): pass


def run(*a, **k): return subprocess.run([str(x) for x in a], capture_output=True, text=True, env=ENV, **k)


# ---- the workspace ------------------------------------------------------------------------

def bare(text): return re.sub(r"//.*", "", text)
def needs(package): return re.findall(r'Dep\s*\{\s*name:\s*"([^"]+)"', bare(package.read_text()))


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
        got[n] = have[n]; todo += needs(have[n] / "package.blood")
    return dict(sorted(got.items()))


def copy_sources(a, b):
    """The Blood files of one package: no tests, nothing made, and no package that lies inside it."""
    for at, folders, files in os.walk(a):
        folders[:] = [f for f in folders if f not in ("out", "tools") and not (Path(at) / f / "package.blood").exists()]
        for f in files:
            if f.endswith(".blood") and not f.endswith("_tests.blood"):
                to = b / Path(at).relative_to(a) / f
                to.parent.mkdir(parents=True, exist_ok=True); shutil.copyfile(Path(at) / f, to)


def beside(app):
    """The engine packages the game half uses besides `api`: what the package.blood beside its sources lists, in the order of their names."""
    f = (app["folder"] / app["half"]).resolve().parent / "package.blood"
    return sorted(set(needs(f)) - {"api"}) if f.exists() else []


def assemble(app, half, half_id):
    ws = SCRATCH / "workspace"
    shutil.rmtree(ws, ignore_errors=True)
    used = closure([n for n in needs(app["program"] / "package.blood") if n != "game"] + ["api"] + beside(app))
    for n, folder in used.items(): copy_sources(folder, ws / folder.relative_to(ROOT))
    copy_sources(app["program"], ws / "app"); copy_sources(half, ws / "half/src")
    more = "".join(f', Dep {{ name: "{n}" }}' for n in beside(app))
    (ws / "half/package.blood").write_text(f'Package {{\n    name: "game"\n    deps: [Dep {{ name: "api", allow_ffi: true }}{more}]\n' + '    caps: []\n    ffi: Ffi { symbols: ["duniya_image", "@indirect"] }\n}\n')
    text = lambda s: json.dumps(s, ensure_ascii=False).replace("$", "\\$")
    (ws / "app/src/built.blood").write_text(f'namespace built\n\npub const APP: ship.Built = ship.Built {{ name: {text(app["name"])}, identifier: {text(app["identifier"])}, version: {text(app["version"])}, half: "{half_id}" }}\n')
    members = "".join(f'        "{p}",\n' for p in [*(str(f.relative_to(ROOT)) for f in used.values()), "half", "app"])
    (ws / "workspace.blood").write_text(f'Workspace {{\n    members: [\n{members}    ]\n    toolchain: "{toolchain()}"\n}}\n')
    return ws, used


def toolchain(): return re.search(r'toolchain:\s*"([^"]+)"', (ROOT / "workspace.blood").read_text()).group(1)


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
    blood = HOME / f".blood/toolchains/v{toolchain()}"
    if not (blood / "LICENSE").exists(): raise Refused(f"Blood's licence is not at {blood}")
    for f in sorted(blood.iterdir()):
        if NOTICE.match(f.name): add(f"Blood {toolchain()}, its runtime and library: {f.name}", f)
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


def app_of(manifest):
    """What an app.json says, and where its program is: beside it, or the engine's own for a game that brings none. `pkg/page` reads it here too."""
    app = json.loads(manifest.read_text()); app["folder"] = manifest.parent
    own = (manifest.parent / "package.blood").exists()
    app["program"] = manifest.parent if own else ROOT / "pkg/stage/app"
    if not own: app.setdefault("entry", "stage_app.main"); app.setdefault("half", "game/src"); app.setdefault("packs", [])
    if not re.fullmatch(r"[A-Za-z0-9-]+(\.[A-Za-z0-9-]+)+", app["identifier"]): raise Refused(f"{app['identifier']!r} is not a bundle identifier")
    if "/" in app["name"]: raise Refused("a name has no / in it")
    return app


def make(manifest, out, half=None):
    began = time.time()
    manifest = Path(manifest).resolve()
    app = app_of(manifest)
    half = Path(half).resolve() if half else (app["folder"] / app["half"]).resolve()
    for p in app["packs"]:
        if not (app["folder"] / p["file"]).is_file(): raise Refused(f"the pack {p['file']} is not there: {p.get('made_by', 'nobody says what')} makes it")
    SCRATCH.mkdir(parents=True, exist_ok=True)
    the_id = half_id_of(app, half)
    ws, used = assemble(app, half, the_id)
    text = notices(app, used)
    b = run("blood", "build", "--release", app["entry"], "-o", SCRATCH / "program", cwd=ws)
    if b.returncode: raise Refused(f"it was not built:\n{b.stdout}{b.stderr}")
    # Made whole beside where it goes, and moved there only when every rule held.
    new, final = Path(out) / ".making" / f"{app['name']}.app", Path(out) / f"{app['name']}.app"
    shutil.rmtree(new.parent, ignore_errors=True)
    (new / "Contents/MacOS").mkdir(parents=True); (new / "Contents/Resources").mkdir()
    program = app["identifier"].split(".")[-1]
    shutil.copy(SCRATCH / "program", new / "Contents/MacOS" / program)
    for p in app["packs"]: shutil.copyfile(app["folder"] / p["file"], new / "Contents/Resources" / Path(p["file"]).name)
    (new / "Contents/Resources/Notices.txt").write_text(text)
    (new / "Contents/Resources/Icon.icns").write_bytes(icon_of(app))
    (new / "Contents/Info.plist").write_bytes(plistlib.dumps({
        "CFBundleName": app["name"], "CFBundleDisplayName": app["name"], "CFBundleIdentifier": app["identifier"], "CFBundleExecutable": program,
        "CFBundleShortVersionString": app["version"], "CFBundleVersion": app["version"], "CFBundlePackageType": "APPL", "CFBundleInfoDictionaryVersion": "6.0",
        "CFBundleIconFile": "Icon", "LSMinimumSystemVersion": minimum(SCRATCH / "program"), "LSApplicationCategoryType": "public.app-category.games",
        "NSHighResolutionCapable": True, "NSPrincipalClass": "NSApplication",
        "DuniyaPacks": sorted(Path(p["file"]).name for p in app["packs"]), "DuniyaHalf": the_id}))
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
    for what, n in parts(final, program, [Path(p["file"]).name for p in app["packs"]]): print(f"  {n:>10,} bytes  {what}")
    print(f"  packages: {' '.join(used)}\n  held: files paths making libraries program signature; seconds={time.time() - began:.0f}")
    return 0


def clean():
    for o in (HOME / ".cache/blood/v1/ws").glob("*/origin"):
        if f'"physical_path":"{SCRATCH}/' in o.read_text(errors="replace"): shutil.rmtree(o.parent)
    shutil.rmtree(SCRATCH, ignore_errors=True); print(f"cleaned {SCRATCH} and its build stores")


def main(a):
    if a == ["--clean"]: clean(); return 0
    if len(a) == 2 and a[0] == "--check":
        bad = faults(a[1])
        for b in bad: print(f"NOT HELD {b}")
        if not bad: print("held: files paths making libraries program signature")
        return 1 if bad else 0
    out, half = ROOT / "out", None
    while len(a) > 2 and a[-2] in ("--out", "--half"):
        if a[-2] == "--out": out = Path(a[-1])
        else: half = a[-1]
        a = a[:-2]
    if len(a) != 1 or a[0].startswith("-"): print(__doc__); return 2
    try: return make(a[0], out, half)
    except (Refused, OSError, KeyError, ValueError) as e: print(f"REFUSED: {e}"); return 2


if __name__ == "__main__": sys.exit(main(sys.argv[1:]))
