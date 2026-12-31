#!/usr/bin/env python3
"""Plants one fault at a time and shows that the check named for it catches it (AGENTS.md rule 3). From the repository's root:

  python3 pkg/ship/tools/plant.py                       faults in the sources, each caught by its test of `blood test pkg/ship`
  python3 pkg/ship/tools/plant.py --bundle NAME.app     faults in copies of a finished bundle, each caught by its rule of ship.py

The second kind also changes what ship.py is given, and wants no build. Last line: `planted=N caught=N survived=M`; exit 1 if any
survived. The sources are put back, and the copies removed."""
import importlib.util, os, plistlib, shutil, subprocess, sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[3]
os.chdir(ROOT); sys.dont_write_bytecode = True
spec = importlib.util.spec_from_file_location("ship", ROOT / "pkg/ship/tools/ship.py")
ship = importlib.util.module_from_spec(spec); spec.loader.exec_module(ship)
HALF, PLACE, SESSION = (f"pkg/ship/src/{n}.blood" for n in ("half", "place", "session"))
T_HALF = "the linked half is taken by the checks a hot image goes through, runs, and has the id of its sources"
T_PLACE = "packs are in the bundle and saves under the player's Library, and nowhere else"
T_WHOLE = "a file of the player's is written whole, a pack that is missing is a failure by its name"
T_LOG = "a log is the room, if it is known, the image, then each tick with its hashes"
T_SAID = "what a program says stays small: its first lines and its last, whole, and how many are left out between them"
T_ASKED = "a double click asks nothing, and a word that is not known is refused"
SOURCES = [
    ("the linked half has no id", HALF, '"${b.half}${live.image_suffix()}"', '""', T_HALF),
    ("saves go beside the program when there is no home", PLACE, 'else { "" }', 'else { "$app.saves" }', T_PLACE),
    ("a home inside the bundle is written to", PLACE, 'if saves.starts_with("$app/") { saves = "" }', "", T_PLACE),
    ("a program that is in no bundle looks for its packs all the same", PLACE, '?? fail NotShipped { why: "$program is not in an .app" }', "?? 0", T_PLACE),
    ("a file is left under its half-written name", PLACE, '        std.sys.Fs.rename("$at.part", at)?\n', "", T_WHOLE),
    ("a missing pack is an empty one", PLACE, 'fail NotShipped { why: "$at could not be read: $kind" }', "{ let _ = kind; [] }", T_WHOLE),
    ("a log's ticks begin at 0", SESSION, "b.push_u64(after + i + 1)", "b.push_u64(after + i)", T_LOG),
    ("what a program says is kept to the last line, however long it runs", SESSION, "while j.last_long > SAID_KEPT &&", "while false &&", T_SAID),
    ("nobody learns that lines were left out", SESSION, 'if j.left_out > 0 {', 'if false {', T_SAID),
    ("an unknown word is let pass", SESSION, "            _ => fail NotUnderstood { word: word.clone() },\n        }\n", "            _ => {},\n        }\n", T_ASKED),
]


def in_sources():
    for what, file, old, new, test in SOURCES:
        f = Path(file); was = f.read_text()
        if was.count(old) != 1: yield what, f"the text to change is there {was.count(old)} times", False; continue
        try:
            f.write_text(was.replace(old, new))
            r = subprocess.run(["blood", "test", "pkg/ship"], capture_output=True, text=True, env=dict(ship.ENV, BLOOD_NO_VERDICT_CACHE="1"))
        finally: f.write_text(was)
        out = r.stdout + r.stderr
        yield what, f"test: {test}", any("FAIL" in l.upper() and test in l for l in out.splitlines())


def in_bundle(app):
    work = app.parent / "proof/plant"; shutil.rmtree(work, ignore_errors=True); work.mkdir(parents=True)
    info = plistlib.loads((app / "Contents/Info.plist").read_bytes())
    program, pack = f"Contents/MacOS/{info['CFBundleExecutable']}", f"Contents/Resources/{info['DuniyaPacks'][0]}"
    sign = lambda a: subprocess.run(["codesign", "--force", "--sign", "-", a], capture_output=True)
    def put(name, data):
        def f(a): (a / name).write_bytes((a / name).read_bytes() + data if (a / name).exists() else data)
        return f
    def linked(a): (a / pack).unlink(); (a / pack).symlink_to(app / pack)
    # The program's own words are changed in place, so that it stays a program that can be signed.
    def word(new):
        def f(a):
            d = (a / program).read_bytes(); at = d.find(b"could not be read"); assert at > 0
            (a / program).write_bytes(d[:at] + new + d[at + len(new):])
        return f
    def library(a): subprocess.run(["install_name_tool", "-change", "/usr/lib/libSystem.B.dylib", "/opt/x/libSystem.B.dylib", a / program], capture_output=True)
    PLANTS = [
        ("a pack that names a folder of this Mac's user", "paths", put(pack, b"/Users/somebody/x"), True),
        ("a path into the checkout in the program", "paths", word(b"/Users/a/pkg"), True),
        ("a file nobody listed", "files", put("Contents/Resources/extra.txt", b"x"), True),
        ("a pack that is a link to a file outside", "files", linked, False),
        ("a pack that was left out", "files", lambda a: (a / pack).unlink(), True),
        ("no licence notices", "files", lambda a: (a / "Contents/Resources/Notices.txt").unlink(), True),
        ("a program that can run a compiler", "making", word(b"--emit"), True),
        ("a program with an MCP server in it", "making", word(b"tools/list"), True),
        ("a recording of somebody's hands, and nobody says whose", "credits", word(ship.tapes()["walking"][2].encode()), True),
        ("a program that keeps a project's daemon", "making", word(b".duniya/"), True),
        ("a library that is not the system's", "libraries", library, True),
        ("a bundle changed after it was signed", "signature", put(pack, b"x"), False),
    ]
    clean = ship.faults(app)
    yield "nothing planted: the bundle as it is", "no rule", not clean
    for what, rule, do, again in PLANTS:
        copy = work / app.name; shutil.rmtree(copy, ignore_errors=True); subprocess.run(["cp", "-Rc", app, copy], check=True)
        do(copy)
        if again: sign(copy)
        found = ship.faults(copy)
        # A fault may break the seal too; the rule named for it must be among those that say so, and none but the seal beside it.
        rules = {b.split(":")[0] for b in found}
        yield what, f"rule {rule}: {next((b for b in found if b.startswith(rule)), 'silent')[:110]}", rule in rules and rules <= {rule, "signature"}
    shutil.rmtree(work)

    def refused(f):
        try: f()
        except ship.Refused as e: return str(e)
        return ""
    if (ROOT / "bin/duniya").exists():
        yield "bin/duniya, which is all that is left out", "making", all(w in (ROOT / "bin/duniya").read_bytes() for w in ship.MAKING)
    yield "the program depends on the daemon", "closure", "not shipped" in refused(lambda: ship.closure(["daemon"]))
    yield "a pack without credits", "notices", "names no credits" in refused(lambda: ship.notices({"name": "x", "version": "1", "folder": ROOT, "packs": [{"file": "a.pack"}]}, {}))
    yield "a package without a licence", "notices", "has no licence" in refused(lambda: ship.notices({"name": "x", "version": "1", "folder": ROOT, "packs": []}, {"odd": Path("/usr/share")}))


def main(a):
    if a and (a[0] != "--bundle" or len(a) != 2): print(__doc__); return 2
    n = caught = 0
    for what, check, ok in (in_bundle(Path(a[1]).resolve()) if a else in_sources()):
        n += 1; caught += ok
        print(f"{'caught  ' if ok else 'SURVIVED'} {what} <- {check}", flush=True)
    print(f"planted={n} caught={caught} survived={n - caught}")
    return 0 if n == caught else 1


if __name__ == "__main__": sys.exit(main(sys.argv[1:]))
