#!/usr/bin/env python3
"""Plants one fault at a time and shows that the check named for it catches it (AGENTS.md rule 3). From the repository's root:

  python3 pkg/phone/tools/plant.py     in copies of the smallest app there is (`phone_same`, built if it is not there), in lists of hashes, in a picture, and in what
                                       `device.py` is told of phones. No phone and no simulator is asked for anything.

Faults of the world and of the picture themselves are planted at each run of `same.py` and `seen.py`.
Last line: `planted=N caught=N survived=M`; exit 1 if any survived."""
import os, plistlib, shutil, subprocess, sys, tempfile
from pathlib import Path

ROOT = Path(__file__).resolve().parents[3]
os.chdir(ROOT); sys.dont_write_bytecode = True
sys.path.insert(0, str(ROOT / "pkg/phone/tools"))
import device, phone, same
import dots


def apps(work):
    """What is done to an app, and the rule that must speak and no other."""
    whole = ROOT / "out/phone/simulator/same.app"
    if not whole.exists() and phone.main(["--program", "phone_same.start", "same"]): sys.exit("the smallest app was not made")
    def info(**of):
        def do(a): f = a / "Info.plist"; f.write_bytes(plistlib.dumps({**plistlib.loads(f.read_bytes()), **of}))
        return do
    def link(a): (a / "Notices.txt").unlink(); (a / "Notices.txt").symlink_to(whole / "Notices.txt")
    def says(name, b): return lambda a: (a / name).write_bytes((a / name).read_bytes() + b)
    def other_library(a): subprocess.run(["install_name_tool", "-change", "/usr/lib/libSystem.B.dylib", "/usr/lib/libsqlite3.dylib", str(a / "same")], check=True, capture_output=True)
    def did(do):
        def go():
            a = work / "planted.app"; shutil.rmtree(a, ignore_errors=True); shutil.copytree(whole, a); do(a)
            return {b.split(":")[0] for b in phone.faults(a)}
        return go
    if did(lambda a: None)(): sys.exit(f"the app itself is not held: {phone.faults(whole)}")
    return [("a file nobody listed", did(lambda a: (a / "left-over").write_bytes(b"x")), {"files"}), ("no notices", did(lambda a: (a / "Notices.txt").unlink()), {"files"}),
            ("notices that are a link", did(link), {"files"}), ("a place of the Mac it was made on", did(says("Notices.txt", b"/Users/somebody/x")), {"paths"}),
            ("an MCP server in the program", did(says("same", b"tools/list")), {"making"}), ("a program of the simulator in an app for a phone", did(info(CFBundleSupportedPlatforms=["iPhoneOS"])), {"program"}),
            ("a library that is linked", did(other_library), {"libraries"})]


def words(work):
    """The rest: each gives what the check says, and it must have the word in it."""
    text = (ROOT / "examples/marble/tapes/whole-game.hashes").read_text(); want = same.rows(text)
    def refused(a, **of):
        was = device.phones
        device.phones = lambda: [{"id": "1", "name": "Mine", "model": "iPhone16,1", "called": "a phone", "system": "27.3", "developer": "enabled", "cable": True, **of}]
        try: device.one_phone(a); return "taken"
        except phone.Refused as e: return str(e)
        finally: device.phones = was
    row = bytes([10, 20, 30, 255] * 8)
    picture = (8, 2, [row, row]); one = (8, 2, [row, row[:4] + bytes([11]) + row[5:]])
    return [("one digit of one hash", lambda: same.apart(want, [(t, h if i != 40 else h[:-1] + ("0" if h[-1] != "0" else "1")) for i, (t, h) in enumerate(want)]) or "", f"tick {want[40][0]} is"),
            ("a game that ended early", lambda: same.apart(want, want[:-1]) or "", "hashes, and"), ("one dot of a picture, by one", lambda: f"differ {dots.apart(picture, one)['differ']}", "differ 1"),
            ("no phone was named", lambda: refused(None), "say on which phone"), ("a phone in somebody's pocket", lambda: refused("Mine", cable=False), "not on a cable"),
            ("Developer Mode is off", lambda: refused("Mine", developer="disabled"), "Developer Mode is off"), ("an iPhone that is too old", lambda: refused("Mine", system="17.6"), "the oldest that will do")]


def main():
    caught = total = 0
    with tempfile.TemporaryDirectory(dir=os.environ.get("XDG_CACHE_HOME")) as t:
        for name, go, want in [*apps(Path(t)), *words(Path(t))]:
            got = go(); good = got == want if isinstance(want, set) else want in got
            total += 1; caught += good
            print(f"{'caught' if good else 'SURVIVED'}: {name}{'' if good else f': {got!r}'}")
    print(f"planted={total} caught={caught} survived={total - caught}")
    return 1 if caught < total else 0


if __name__ == "__main__": sys.exit(main())
