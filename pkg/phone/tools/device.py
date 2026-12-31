#!/usr/bin/env python3
"""A game on a phone that hangs on this Mac by its cable: made, signed, put there, played by itself for a minute, and what it took written here (D-184).

  device.py APP.json --team TEAM --phone NAME   all of it; out/play/iphone/NAME-on-MODEL.json is what came of it, and a table is printed
     --only-put                         makes, signs and puts it there, to be played: tap its icon
  device.py --phones                    the phones that this Mac sees, and changes nothing
     --id com.example.game                  another identifier than the app.json's: one that the team may use
     --tape FILE                            what it plays; starters/NAME/tapes/whole-game.tape without it, or the game's tapes/*.tape if there is one

TEAM is the ten letters and digits of an Apple developer team (developer.apple.com, Membership). No key and no password goes through this tool: Xcode must have the account
(Settings, Accounts), and it is Xcode that asks Apple for a development profile, by an empty project that lies in the scratch folder and is thrown away. Our app is then
sealed with that profile and the certificate it names. NOTHING OF THIS HAS RUN ON A PHONE YET: none was at hand on 28 December 2026.

The phone: iOS 18 or later, plugged in, unlocked, trusting this Mac, Developer Mode on (Settings, Privacy & Security). Not in Low Power Mode, or it shows 60 at half the clock.
What it plays: the tape in the window for a minute, a picture for each time the display asks; then twenty seconds in which each picture is waited for and the chip's own
time for it and each of its parts is taken. The hash at the end is held against this Mac's.
Exit: 0 done; 1 the phone played another world, or did not come to the end; 2 a wrong word, or something is missing, and which."""
import json, plistlib, re, shutil, subprocess, sys, time
from pathlib import Path

ROOT = Path(__file__).resolve().parents[3]
sys.dont_write_bytecode = True
sys.path.insert(0, str(Path(__file__).parent))
import phone, same
import dots   # pkg/page/tools
from ship import Refused

PACE, CHIP, STILL = 3600, 1200, 1800
ROOM_MAC = same.ROOM / "device-mac"
RESULTS = ROOT / "out/play/iphone"


def sh(*a, need=True, timeout=900):
    r = subprocess.run([str(x) for x in a], capture_output=True, text=True, timeout=timeout)
    if need and r.returncode: raise Refused(f"`{' '.join(map(str, a[:4]))}` failed:\n{(r.stdout + r.stderr).strip()[-1500:]}")
    return r


def control(*a, need=True, timeout=900):
    """Xcode's `devicectl`, which answers in a file."""
    out = phone.SCRATCH / "devicectl.json"; out.unlink(missing_ok=True)
    r = sh("xcrun", "devicectl", *a, "--json-output", out, need=need, timeout=timeout)
    return json.loads(out.read_text()).get("result", {}) if out.exists() else {}


def phones():
    found = []
    for d in control("list", "devices").get("devices", []):
        h, p, c = d.get("hardwareProperties", {}), d.get("deviceProperties", {}), d.get("connectionProperties", {})
        if h.get("platform") == "iOS" and h.get("reality", "physical") == "physical":
            found.append({"id": d["identifier"], "name": p.get("name", "?"), "model": h.get("productType", "?"), "called": h.get("marketingName", "?"), "system": p.get("osVersionNumber", "?"), "developer": p.get("developerModeStatus", "?"), "cable": c.get("transportType") == "wired"})
    return found


def one_phone(name):
    """The phone that was named, and only on a cable: a Mac also reaches phones over the air that lie in somebody's pocket."""
    if not name: raise Refused("say on which phone: `--phone` and its name; `--phones` lists them. None is taken by itself")
    p = next((p for p in phones() if name in (p["name"], p["id"])), None)
    if not p: raise Refused(f"no phone is called {name}; `--phones` lists what is seen")
    if not p["cable"]: raise Refused(f"{name} is not on a cable. Plug it in, unlock it and say that it trusts this Mac")
    if p["developer"] == "disabled": raise Refused(f"Developer Mode is off on {p['name']}: Settings, Privacy & Security, Developer Mode, and let it start again")
    if int(str(p["system"]).split(".")[0] or 0) < int(phone.OLDEST.split(".")[0]): raise Refused(f"{p['name']} has iOS {p['system']}, and {phone.OLDEST} is the oldest that will do")
    return p


# ---- the profile --------------------------------------------------------------------------

PROJECT = """// !$*UTF8*$!
{{ archiveVersion = 1; objectVersion = 77; rootObject = A1; classes = {{}}; objects = {{
  A1 = {{ isa = PBXProject; buildConfigurationList = B1; mainGroup = C1; targets = (D1); attributes = {{ TargetAttributes = {{ D1 = {{ ProvisioningStyle = Automatic; }}; }}; }}; }};
  B1 = {{ isa = XCConfigurationList; buildConfigurations = (E1); defaultConfigurationName = Debug; }};
  C1 = {{ isa = PBXGroup; children = (F1, G1); sourceTree = "<group>"; }};
  D1 = {{ isa = PBXNativeTarget; name = Empty; productName = Empty; productType = "com.apple.product-type.application"; productReference = G1; buildConfigurationList = B2; buildPhases = (H1); buildRules = (); dependencies = (); }};
  B2 = {{ isa = XCConfigurationList; buildConfigurations = (E2); defaultConfigurationName = Debug; }};
  E1 = {{ isa = XCBuildConfiguration; name = Debug; buildSettings = {{ SDKROOT = iphoneos; }}; }};
  E2 = {{ isa = XCBuildConfiguration; name = Debug; buildSettings = {{ PRODUCT_NAME = Empty; PRODUCT_BUNDLE_IDENTIFIER = "{identifier}"; DEVELOPMENT_TEAM = {team}; CODE_SIGN_STYLE = Automatic; GENERATE_INFOPLIST_FILE = YES; IPHONEOS_DEPLOYMENT_TARGET = {oldest}; TARGETED_DEVICE_FAMILY = "1,2"; }}; }};
  F1 = {{ isa = PBXFileReference; lastKnownFileType = sourcecode.c.c; path = empty.c; sourceTree = "<group>"; }};
  G1 = {{ isa = PBXFileReference; explicitFileType = wrapper.application; path = Empty.app; sourceTree = BUILT_PRODUCTS_DIR; }};
  H1 = {{ isa = PBXSourcesBuildPhase; files = (I1); }};
  I1 = {{ isa = PBXBuildFile; fileRef = F1; }};
}}; }}
"""


def profile(team, identifier, p):
    """A development profile for this identifier and this phone, as Xcode gets it for an empty app. The empty app goes nowhere."""
    at = phone.SCRATCH / "empty"
    shutil.rmtree(at, ignore_errors=True); (at / "Empty.xcodeproj").mkdir(parents=True)
    (at / "Empty.xcodeproj/project.pbxproj").write_text(PROJECT.format(team=team, identifier=identifier, oldest=phone.OLDEST))
    (at / "empty.c").write_text("int main(void) { return 0; }\n")
    where = f"id={p['id']}" if p else "generic/platform=iOS"
    r = sh("xcodebuild", "-project", at / "Empty.xcodeproj", "-target", "Empty", "-configuration", "Debug", "-allowProvisioningUpdates", "-allowProvisioningDeviceRegistration", *(["-destination", where] if p else []), f"SYMROOT={at}/build", "build", need=False)
    got = at / "build/Debug-iphoneos/Empty.app/embedded.mobileprovision"
    if r.returncode or not got.is_file():
        why = [l for l in (r.stdout + r.stderr).splitlines() if "error:" in l]
        raise Refused("Xcode got no profile for it:\n" + "\n".join(dict.fromkeys(why or [r.stdout[-800:]])))
    return got


def said_in(file): return plistlib.loads(subprocess.run(["security", "cms", "-D", "-i", str(file)], capture_output=True, check=True).stdout)


def signed(app, file, identifier):
    """Seals our app with a profile, by the certificate of this Mac's keychain that the profile names."""
    import hashlib
    says = said_in(file)
    known = sh("security", "find-identity", "-v", "-p", "codesigning").stdout
    ours = next((h for h in (hashlib.sha1(c).hexdigest().upper() for c in says["DeveloperCertificates"]) if h in known), None)
    if not ours: raise Refused("the certificate that the profile names is not in this Mac's keychain")
    info = plistlib.loads((app / "Info.plist").read_bytes()); info["CFBundleIdentifier"] = identifier
    (app / "Info.plist").write_bytes(plistlib.dumps(info))
    shutil.copyfile(file, app / "embedded.mobileprovision")
    rights = says["Entitlements"]
    team = rights["com.apple.developer.team-identifier"]
    # A profile for many apps has a star; what is sealed names the one.
    rights = {**rights, "application-identifier": f"{team}.{identifier}"}
    rights.pop("keychain-access-groups", None)
    to = phone.SCRATCH / "rights.plist"; to.write_bytes(plistlib.dumps(rights))
    sh("codesign", "--force", "--sign", ours, "--entitlements", to, "--generate-entitlement-der", app)
    sh("codesign", "--verify", "--strict", app)


# ---- on the phone -------------------------------------------------------------------------

def play(p, identifier, words, seconds):
    """Starts it with these words and waits until it ends by itself."""
    r = sh("xcrun", "devicectl", "device", "process", "launch", "--console", "--terminate-existing", "--device", p["id"], "--environment-variables", json.dumps({"DUNIYA_WORDS": words}), identifier, need=False, timeout=seconds + 120)
    return r.stdout + r.stderr


def fetched(p, identifier, name, to):
    r = sh("xcrun", "devicectl", "device", "copy", "from", "--device", p["id"], "--domain-type", "appDataContainer", "--domain-identifier", identifier, "--source", f"Documents/{name}", "--destination", to, need=False)
    return to if r.returncode == 0 and Path(to).is_file() else None


def row(what, s): return f"  {what:<34} {s['median']:7.2f} {s['p95']:7.2f} {s['p99']:7.2f} {s['worst']:7.2f}"


def table(d):
    a, c, w = d["pace"], d["chip"], d["pace"]["warmth"]
    lines = [f"{d['game']} on {d['phone']['called']} ({a['model']}), iOS {d['phone']['system']}, {a['chip']}, Apple{a['family']}; {a['reckoned']} reckoned, {a['shown']} shown, enlarged by {a['enlarged_by']}",
             "  milliseconds                        median     95th     99th    worst", row("from picture to picture", a["apart_ms"]), row("the processor, all of a picture", a["processor_ms"]), row("of it the tick, words and the list", a["making_ms"]), row("the chip (each picture waited for)", c["chip_ms"]) if c["passes_ms"] else "  the chip has no clock that can be asked: look at it with Xcode's Instruments",
             f"  late pictures {a['late']} of {a['frames']}; heat {' '.join(str(x['heat']) for x in w)} (0 cool, 1 fair, 2 serious, 3 critical); on the chip {w[-1]['chip_bytes'] / 1e6:.0f} MB, left {w[-1]['memory_left'] / 1e6:.0f} MB",
             "  the chip by part (they overlap): " + ", ".join(f"{x['name']} {x['ms']:.2f}" for x in c["passes_ms"]),
             f"  smooths 32-bit floats (our shadow maps want it): {'yes' if a['smooths_floats'] else 'NO'}", f"  the world: {d['world']}", f"  the picture: {d['still']}"]
    return "\n".join(lines)


def last_hash(program, tape, ticks, still):
    """What this Mac comes to at that tick, by the same program, which also draws the still."""
    to = same.fresh("device-mac", tape)
    subprocess.run([program], capture_output=True, text=True, timeout=600, env=dict(DUNIYA_WORDS=f"replay=a.tape own pictures={still},{ticks}", DUNIYA_SAVES=str(to), HOME=str(to)))
    return next((h for t, h in same.rows((to / "replay.log").read_text()) if int(t) == ticks), None)


def main(a):
    def option(name):
        if name not in a: return None
        i = a.index(name); v = a[i + 1]; del a[i:i + 2]; return v
    try:
        phone.SCRATCH.mkdir(parents=True, exist_ok=True)
        if a == ["--phones"]:
            seen = phones()
            for p in seen: print(f"{p['name']}: {p['called']} ({p['model']}), iOS {p['system']}, Developer Mode {p['developer']}{', on a cable' if p['cable'] else ', NOT on a cable'}")
            if not seen: print("no phone is seen")
            return 0
        team, name, own, tape = option("--team"), option("--phone"), option("--id"), option("--tape")
        only_put = "--only-put" in a
        a = [x for x in a if x != "--only-put"]
        if len(a) != 1 or a[0].startswith("-"): print(__doc__); return 2
        if not team or not re.fullmatch(r"[A-Z0-9]{10}", team): raise Refused("say whose app it is: `--team` and the ten letters and digits of an Apple developer team")
        manifest = Path(a[0]).resolve()
        said = json.loads(manifest.read_text())
        identifier = own or said["identifier"]
        tape = Path(tape) if tape else next(iter(sorted((manifest.parent / "tapes").glob("*.tape"))), None)
        if not only_put and not (tape and tape.is_file()): raise Refused("what is it to play? `--tape FILE`: `duniya tape-save` writes one")
        p = one_phone(name)
        print(f"on {p['name']}: {p['called']}, iOS {p['system']}")
        if (code := phone.main([*(["--device"] if only_put else ["--device", "--mac"]), str(manifest)])): return 2 if code == 3 else code
        made = phone.ROOT / "out/phone/device" / f"{said['name']}.app"
        app = phone.SCRATCH / "signed" / made.name
        shutil.rmtree(app.parent, ignore_errors=True); shutil.copytree(made, app)
        signed(app, profile(team, identifier, p), identifier)
        control("device", "install", "app", "--device", p["id"], app)
        print(f"{said['name']} is on the phone")
        if only_put: return 0
        control("device", "copy", "to", "--device", p["id"], "--domain-type", "appDataContainer", "--domain-identifier", identifier, "--source", tape, "--destination", "Documents/a.tape")
        out = {"game": said["name"], "phone": {k: p[k] for k in ("called", "model", "system")}, "day": time.strftime("%Y-%m-%d")}
        for what, words, seconds in (("pace", f"window replay=a.tape ticks={PACE} pictures={PACE // 2}", PACE // 60), ("chip", f"window timed replay=a.tape ticks={CHIP}", 60)):
            print(f"it plays: {what}, about {seconds} s. Leave it be, unlocked")
            heard = play(p, identifier, words, seconds)
            if "ended code=0" not in heard: raise Refused(f"it did not come to its end:\n{heard[-1500:]}")
            got = fetched(p, identifier, f"{what}.json", phone.SCRATCH / f"{what}.json")
            if not got: raise Refused(f"{what}.json could not be fetched from the phone")
            out[what] = json.loads(got.read_text())
        # A short tape ends before the tick that is drawn for a long one.
        ticks = out["pace"]["tick"]; tick = min(STILL, ticks - 1)
        print("it draws one tick with no window")
        heard = play(p, identifier, f"replay=a.tape own pictures={tick}", 30)
        still = fetched(p, identifier, f"tick-{tick}.png", phone.SCRATCH / "still.png")
        mac = last_hash(ROOT / f"out/phone/mac/{said['name']}.app" / identifier_of(said), tape, ticks, tick)
        good = mac == out["pace"]["hash"]
        out["world"] = f"tick {out['pace']['tick']} is {out['pace']['hash']}, {'as on this Mac' if good else f'AND {mac} ON THIS MAC'}"
        RESULTS.mkdir(parents=True, exist_ok=True)
        stem = f"{said['name']}-on-{out['pace']['model']}".replace(" ", "-").replace(",", ".")
        fetched(p, identifier, f"window-{PACE // 2}.png", RESULTS / f"{stem}.png")
        # Another chip rounds otherwise: that is told and not judged. What is to be looked for is a part that is dark or missing.
        out["still"] = f"tick {tick} was not drawn: {heard[-200:]}"
        if still:
            shutil.copyfile(still, RESULTS / f"{stem}-tick-{tick}.png"); shutil.copyfile(ROOM_MAC / f"tick-{tick}.png", RESULTS / f"{said['name'].replace(' ', '-')}-on-the-Mac-tick-{tick}.png")
            far = dots.apart(dots.read(still.read_bytes()), dots.read((ROOM_MAC / f"tick-{tick}.png").read_bytes()))
            out["still"] = f"tick {tick} beside this Mac's: {far['by_more_than_2']} of {far['dots']} dots are more than 2 of 255 apart, {far['furthest']} at most, {far['mean']:.3f} in the mean"
        (RESULTS / f"{stem}.json").write_text(json.dumps(out, indent=1))
        print(table(out)); print(f"written: {RESULTS / stem}.json, and its picture beside it")
        return 0 if good else 1
    except (Refused, OSError, KeyError, ValueError, subprocess.SubprocessError) as e: print(f"REFUSED: {e}"); return 2


def identifier_of(said): return said["identifier"].split(".")[-1]


if __name__ == "__main__": sys.exit(main(sys.argv[1:]))
