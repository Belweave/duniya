#!/usr/bin/env python3
"""Makes a game into an app for an iPhone, from the same Blood code as on a Mac (D-184).

  phone.py APP.json...              makes out/phone/simulator/NAME.app, for the simulator of this Mac
  phone.py --device APP.json...     the same for a phone: out/phone/device/NAME.app, whole but for its signature
  phone.py --both APP.json...       both, side by side
  phone.py --mac APP.json...        (or beside another, `--simulator --mac`) the same program for this Mac, with no window: what a phone's picture is held against
  phone.py --program ENTRY NAME [--device | --both]   a program of this checkout with no game in it, as NAME.app: for the checks
  phone.py --check NAME.app         holds an app against the rules below again
  phone.py --clean                  removes the scratch folder

`--dev` builds sooner what runs slower. `--out DIR` puts it into another folder than out/. APP.json is the one `pkg/ship/tools/ship.py` makes a Mac's app of; nothing in it is of the phone, and no
file of the game is changed. Its workspace is ship's, with `pkg/stage/app/phone` and `pkg/phone` in it.

Blood makes a library for a phone and no program, and will not export a `main`. So Apple's linker is told which of the library's functions is the first
(`duniya_main`). Nothing else is linked but the system's own Objective-C library: no file of C, Objective-C or Swift, and no framework by name, for those are opened while it runs.
The rules are in `faults`. Nothing is sent anywhere.
Exit: 0 made and every rule held; 1 a rule did not hold, and no app is left; 2 a wrong word or a part that is missing; 3 this Mac has no SDK for it."""
import fcntl, hashlib, os, plistlib, re, shutil, subprocess, sys, tempfile, time
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

ROOT = Path(__file__).resolve().parents[3]
sys.dont_write_bytecode = True
sys.path[:0] = [str(ROOT / "pkg/ship/tools"), str(ROOT / "pkg/page/tools")]
import page, ship
from ship import Refused

# Its own, so that an app for a Mac, a page and an app for a phone can be made at once.
SCRATCH = Path(os.environ.get("XDG_CACHE_HOME") or tempfile.gettempdir()).resolve() / ("duniya-phone-" + hashlib.sha256(str(ROOT).encode()).hexdigest()[:10])
ship.SCRATCH = page.SCRATCH = SCRATCH
# What Blood calls it, Apple's name for its SDK, the variable that Blood wants, and the end of the triple.
KINDS = {"simulator": ("ios-sim-arm64", "iphonesimulator", "BLOOD_IOS_SIMULATOR_SDK", "-simulator", "iPhoneSimulator"), "device": ("ios-arm64", "iphoneos", "BLOOD_IOS_SDK", "", "iPhoneOS"),
         # The same program for this Mac, to hold a phone's picture against: with no window, for there is no UIKit.
         "mac": ("", "macosx", "BLOOD_UNUSED_SDK", "", "MacOSX")}
# Blood 0.0.26 builds for 17.4 and later (`minos` of its library). bgpu finds the chip by a function that an iPhone has since 18.0 (`MTLCopyAllDevices`).
OLDEST = "18.0"


def sdk(kind):
    r = subprocess.run(["xcrun", "--sdk", KINDS[kind][1], "--show-sdk-path"], capture_output=True, text=True)
    if r.returncode or not Path(r.stdout.strip()).is_dir(): raise NoSdk(f"this Mac has no SDK for the {kind}: it comes with Xcode")
    return r.stdout.strip()


class NoSdk(Exception): pass


DEV = False


def built(ws, entry, to, kind):
    """A program for the phone or the simulator: Blood's library, and Apple's linker over it."""
    triple, name, variable, end, _ = KINDS[kind]
    where, library = sdk(kind), to.with_suffix(".a")
    r = subprocess.run(["blood", "build", "--dev" if DEV else "--release", "--emit", "staticlib", *(["--target", triple] if triple else []), entry, "-o", str(library)], cwd=ws, capture_output=True, text=True, env=dict(ship.ENV, **{variable: where}))
    if r.returncode: raise Refused(f"it was not built:\n{r.stdout}{r.stderr}")
    r = subprocess.run(["xcrun", "--sdk", name, "clang", "-target", f"arm64-apple-ios{OLDEST}{end}" if triple else "arm64-apple-macos26.0", str(library), "-Wl,-e,_duniya_main", "-Wl,-dead_strip", "-Wl,-x",
                        # Blood catches what Objective-C throws (a pad's motors that have stopped: `pkg/host/src/gamepad.blood`), and that wants this. A program that never asks goes without it.
                        "-lobjc", "-Wl,-dead_strip_dylibs",
                        # What stopped it, if something did: `pkg/host/src/phone.blood` asks for this by its name.
                        "-Wl,-u,_blood_last_trap_msg", "-Wl,-exported_symbol,_blood_last_trap_msg", "-Wl,-exported_symbol,_duniya_main", "-o", str(to)], capture_output=True, text=True)
    # Set flush left: the check shows no line that begins with a space, and the names of what is missing did.
    if r.returncode or "warning" in r.stderr: raise Refused("it was not linked:\n" + re.sub(r"(?m)^ +", "", r.stdout + r.stderr))


TURNS = [f"UIInterfaceOrientation{w}" for w in ("LandscapeRight", "LandscapeLeft", "Portrait", "PortraitUpsideDown")]


def info(name, identifier, version, program, packs, half, kind, motion=""):
    return {
        # Apple ends an app that asks how it is held and has not said why. Without it our host does not ask, and the game is told that it may not know.
        **({"NSMotionUsageDescription": motion} if motion else {}),
        "CFBundleName": name, "CFBundleDisplayName": name, "CFBundleIdentifier": identifier, "CFBundleExecutable": program, "CFBundleShortVersionString": version, "CFBundleVersion": version,
        "CFBundlePackageType": "APPL", "CFBundleInfoDictionaryVersion": "6.0", "CFBundleSupportedPlatforms": [KINDS[kind][4]], "LSRequiresIPhoneOS": True, "MinimumOSVersion": OLDEST, "UIDeviceFamily": [1, 2],
        "UIRequiredDeviceCapabilities": ["arm64", "metal"],
        # The whole screen at its own size, in whatever way it is held, and one window, whose delegate is a class that `pkg/host/src/phone.blood` makes when the program begins.
        "UILaunchScreen": {}, "UIStatusBarHidden": True, "UISupportedInterfaceOrientations": TURNS, "CADisableMinimumFrameDurationOnPhone": True,
        "UIApplicationSceneManifest": {"UIApplicationSupportsMultipleScenes": False, "UISceneConfigurations": {"UIWindowSceneSessionRoleApplication": [{"UISceneConfigurationName": "Game", "UISceneDelegateClassName": "DuniyaPhoneScene"}]}},
        "DuniyaPacks": packs, "DuniyaHalf": half}


def lay(new, program, name, identifier, version, packs, notices, half, kind, motion=""):
    """The bundle, flat as a phone has it. `packs` are pairs: a file, and its path in the bundle."""
    shutil.rmtree(new, ignore_errors=True); new.mkdir(parents=True)
    shutil.copy(program, new / identifier.split(".")[-1])
    for f, at in packs: (new / at).parent.mkdir(parents=True, exist_ok=True); shutil.copyfile(f, new / at)
    (new / "Notices.txt").write_text(notices)
    (new / "Info.plist").write_bytes(plistlib.dumps(info(name, identifier, version, identifier.split(".")[-1], sorted(at for _, at in packs), half, kind, motion)))


def program_of(app): return plistlib.loads((Path(app) / "Info.plist").read_bytes())["CFBundleExecutable"]


RULES = "files paths making credits libraries program"


def faults(app):
    """What is wrong with an app: nothing, if it may go on a phone. The signature is held where it is given."""
    app, bad = Path(app).absolute(), []
    try: said = plistlib.loads((app / "Info.plist").read_bytes()); program = said["CFBundleExecutable"]; packs = said["DuniyaPacks"]
    except Exception as e: return [f"plist: Info.plist could not be read: {e!r}"]
    listed, there = {"Info.plist", "Notices.txt", program, *packs}, {}
    for f in sorted(app.rglob("*")):
        name = str(f.relative_to(app))
        if f.is_symlink(): bad.append(f"files: {name} is a link to {os.readlink(f)}")
        elif f.is_file() and not name.startswith("_CodeSignature/") and name != "embedded.mobileprovision": there[name] = f.read_bytes()
    if set(there) != listed: bad.append(f"files: not listed {sorted(set(there) - listed)}, missing {sorted(listed - set(there))}")
    for name, data in there.items():
        for w in {b"/Users/", b"/home/", b"/.blood", b"/private/", b"/Volumes/", os.fsencode(ROOT), os.fsencode(Path.home())}:
            at = data.find(w)
            if at >= 0: bad.append(f"paths: {name} names a place outside: {data[at:at + 90].split(chr(0).encode())[0].decode(errors='replace')!r}")
    if program not in there: return bad
    for w, what in ship.MAKING.items():
        if w in there[program]: bad.append(f"making: the program has {what} in it ({w.decode()!r})")
    bad += ship.uncredited(there[program], there.get("Notices.txt", b"").decode())
    libraries = [l.split(" (")[0].strip() for l in ship.run("otool", "-L", app / program).stdout.splitlines()[1:]]
    system, thrown = "/usr/lib/libSystem.B.dylib", "/usr/lib/libobjc.A.dylib"
    if system not in libraries or set(libraries) - {system, thrown}: bad.append(f"libraries: it is linked to {libraries}, and not to the system's own and Objective-C's alone")
    told = ship.run("otool", "-l", app / program).stdout
    platform = {"1": "MacOSX", "2": "iPhoneOS", "7": "iPhoneSimulator"}.get((re.search(r"platform (\S+)", told) or [0, "?"])[1])
    if ship.run("lipo", "-archs", app / program).stdout.strip() != "arm64" or [platform] != said["CFBundleSupportedPlatforms"]: bad.append(f"program: it is for {platform} and Info.plist says {said['CFBundleSupportedPlatforms']}")
    return bad


def sealed(app):
    r = ship.run("codesign", "--force", "--sign", "-", app)
    if r.returncode: raise Refused(f"it could not be signed: {r.stderr}")


def put(new, final, kind):
    bad = faults(new)
    if bad:
        shutil.rmtree(new)
        for b in bad: print(f"NOT HELD {b}")
        return 1
    if kind != "device": sealed(new)
    if final.exists():
        if b"DuniyaHalf" not in ((final / "Info.plist").read_bytes() if (final / "Info.plist").exists() else b""): raise Refused(f"{final} is there and was not made by this tool")
        shutil.rmtree(final)
    final.parent.mkdir(parents=True, exist_ok=True); new.rename(final)
    return 0


def side_by_side(*works):
    """Does all of it at once, and fails with the first that failed."""
    with ThreadPoolExecutor(len(works)) as several: return [f.result() for f in [several.submit(w) for w in works]]


def make(manifest, out, kinds, half=None):
    began = time.time()
    for k in kinds: sdk(k)
    app = page.read(manifest)
    if app["program"] == app["folder"]: raise Refused(f"{manifest} brings a program of its own, and only the engine's (`pkg/stage/app`) is made for a phone yet")
    motion = app.get("motion", "")
    if not isinstance(motion, str) or len(motion) > 200: raise Refused("`motion` in the manifest is one sentence for the player: why the game wants to know how the phone is held")
    app["page"] = {"folder": str(ROOT / "pkg/stage/app/phone")}
    half = Path(half).resolve() if half else (app["folder"] / app["half"]).resolve()
    if not motion and any("wants_tilt(" in f.read_text() for f in half.glob("*.blood")): print(f"NOTE the game wants to know how the phone is held, and {manifest} does not say why: the player's phone will not tell it. Add \"motion\": \"one sentence\"")
    ws, used, the_id = page.workspace(app, half)
    works = [lambda k=k: built(ws, "stage_phone.start", SCRATCH / f"program-{k}", k) for k in kinds]
    # A level says which files it has only when it runs: the same program is made for this Mac and asked.
    asks = any(page.names_a_file(f.read_text()) for f in half.glob("*.blood"))
    if asks:
        alone = page.without_page(ws)
        works.append(lambda: page.build(alone, app["entry"], SCRATCH / "asked"))
    # Blood makes no library of a package that names what else is to be linked, as `host` does for a Mac's program. `built` links it here, so this copy of the sources says nothing of it.
    f, says = ws / "pkg/host/package.blood", '        macos: Link { libs: ["objc"] }\n'
    if f.read_text().count(says) != 1: raise Refused("pkg/host/package.blood names other libraries for a Mac than `built` links: hold the two against each other")
    f.write_text(f.read_text().replace(says, ""))
    side_by_side(*works)
    if asks: ship.models_of_level(app, SCRATCH / "asked")
    notices = ship.notices(app, used)
    for k in kinds:
        new, final = SCRATCH / f"new-{k}.app", Path(out) / "phone" / k / f"{app['name']}.app"
        lay(new, SCRATCH / f"program-{k}", app["name"], app["identifier"], app["version"], [(app["folder"] / p["file"], ship.in_bundle(p)) for p in app["packs"]], notices, the_id, k, motion)
        if put(new, final, k): return 1
        print(f"made {final}\n  half={the_id}\n  {(final / app['identifier'].split('.')[-1]).stat().st_size:>10,} bytes  program\n  {ship.size(final):>10,} bytes  all\n  held: {RULES}; seconds={time.time() - began:.0f}", flush=True)
    return 0


def bare(entry, name, out, kinds):
    """A program of this checkout's own workspace: no game, no packs."""
    for k in kinds: sdk(k)
    SCRATCH.mkdir(parents=True, exist_ok=True)
    side_by_side(*[lambda k=k: built(ROOT, entry, SCRATCH / f"{name}-{k}", k) for k in kinds])
    for k in kinds:
        new, final = SCRATCH / f"new-{name}-{k}.app", Path(out) / "phone" / k / f"{name}.app"
        lay(new, SCRATCH / f"{name}-{k}", name, f"com.belweave.duniya.{name}", "0", [], "Duniya's own check. It goes to nobody.\n", "none", k)
        if put(new, final, k): return 1
        print(f"made {final}", flush=True)
    return 0


def main(a):
    kinds, out = ["simulator"], ROOT / "out"
    a = list(a)
    said = [k for k in KINDS if f"--{k}" in a]
    if "--both" in a: said = ["simulator", "device", *said]
    a = [x for x in a if x != "--both" and x[2:] not in KINDS]
    kinds = said or kinds
    global DEV
    if "--dev" in a: a.remove("--dev"); DEV = True
    if "--out" in a: i = a.index("--out"); out = Path(a[i + 1]); del a[i:i + 2]
    try:
        if a == ["--clean"]: ship.clean(); return 0
        if len(a) == 2 and a[0] == "--check":
            bad = faults(a[1])
            for b in bad: print(f"NOT HELD {b}")
            if not bad: print(f"held: {RULES}")
            return 1 if bad else 0
        if len(a) == 3 and a[0] == "--program": return bare(a[1], a[2], out, kinds)
        if not a or any(x.startswith("-") for x in a): print(__doc__); return 2
        # One at a time in the scratch folder.
        SCRATCH.mkdir(parents=True, exist_ok=True)
        with open(SCRATCH / "turn", "w") as turn:
            fcntl.flock(turn, fcntl.LOCK_EX)
            return max(make(m, out, kinds) for m in a)
    except NoSdk as e: print(f"NOT MADE: {e}"); return 3
    except (Refused, OSError, KeyError, ValueError) as e: print(f"REFUSED: {e}"); return 2


if __name__ == "__main__": sys.exit(main(sys.argv[1:]))
