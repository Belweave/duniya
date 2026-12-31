"""The one runner behind pkg/cli, pkg/daemon and pkg/mcp's tools/plant.py (AGENTS.md rule 3).

A plant is (what the fault is, file, text to find, text to put, kind, what must catch it).
The file is a name under the package's src folder, or a path from the repository's root.
Each plant edits one file, runs the check it names, and puts the file back. The kinds:
  test   `blood test <package>`; the named test must be among the failures
  check  `blood check <package>`; the compiler must refuse, and say the named thing
  drive  builds the program with the fault and runs pkg/cli/tools/drive.sh against it; a
         MISMATCH line of that script must hold the named text
  rough  the same with pkg/cli/tools/rough.sh; the named check of that script must fail
  rebuilt  the same with pkg/cli/tools/rebuilt.sh; its last line must be RED and hold the named text
  same   builds the program with the fault, optimised as the real one is, and runs
         pkg/cli/tools/same.sh against it beside a copy of this machine's own hashes file
         standing in for another machine; the script's last line must be RED and hold the
         named text. This machine's file is put back afterwards.
  lint   runs a built program's `lint` in the repository, which reads the fronts' sources as
         they stand, the fault included; it must be refused and say the named text. The program
         is this run's own: built once from the sources as they are, before the first plant of
         this kind is put in, and it must find them sound. bin/duniya is not used: it may be old.
  one    runs pkg/cli/tools/one.sh, which copies the workspace, the fault included; its last
         line must be RED and hold the named text
The word given on the command line may be several, parted by `|`: a plant runs if its name holds any.
Set PLANT_KIND to kinds parted by commas (PLANT_KIND=test,check) to run only plants of those kinds.
Set PLANT_NOT to words parted by `|` to leave out the plants whose names hold one of them.
Set PLANT_STALE=1 to run nothing and only say which plants no longer find their text.
Scratch goes under XDG_CACHE_HOME when set, else TMPDIR, else the system's temporary folder.
The last line printed is `planted=N caught=N survived=0`; a survivor makes the exit status 1.
Nothing is left running: drive.sh and rough.sh each end with their own pgrep.
"""
import os, re, subprocess, sys, tempfile

ENV = dict(os.environ, BLOOD_NO_VERDICT_CACHE="1")
ENV["PATH"] = os.path.expanduser("~/.blood/bin") + ":" + ENV["PATH"]


def scratch(package):
    """A folder of this run's own for a planted program. Never under ~/.cache by itself."""
    root = os.environ.get("XDG_CACHE_HOME") or os.environ.get("TMPDIR") or tempfile.gettempdir()
    folder = os.path.join(root, "duniya-planted-" + package)
    os.makedirs(folder, exist_ok=True)
    return folder


def blood(args):
    p = subprocess.run(["blood"] + args, env=ENV, capture_output=True, text=True)
    return p.returncode, p.stdout + p.stderr


def script(name, exe):
    p = subprocess.run(["pkg/cli/tools/" + name], env=dict(ENV, DUNIYA_BIN=exe), capture_output=True, text=True)
    return p.returncode, p.stdout + p.stderr


def same(package, catcher):
    """same.sh against a planted program. The true hashes of this machine stand in for another's."""
    host = subprocess.run(["tools/host.sh"], capture_output=True, text=True).stdout.strip()
    mine = f"pkg/cli/out/hashes-{host}.txt"
    other = "pkg/cli/out/hashes-planted.txt"
    if not os.path.exists(mine):
        return False, 0, f"{mine} is not there: run pkg/cli/tools/same.sh first"
    true = open(mine).read()
    folder = scratch(package)
    exe = os.path.join(folder, "duniya")
    try:
        open(other, "w").write(true)
        code, out = blood(["build", "--release", "--export-rt", "duniya.main", "-o", exe])
        if code != 0:
            return False, 0, out
        code, out = script("same.sh", exe)
    finally:
        open(mine, "w").write(true)
        if os.path.exists(other):
            os.remove(other)
        if os.path.exists(exe):
            os.remove(exe)
        os.rmdir(folder)
    last = out.strip().splitlines()[-1] if out.strip() else ""
    return code != 0 and last.startswith("RED:") and catcher in last, 0, out


SOUND = {}


def sound_program(package):
    """The program of the sources with no fault in them, for the `lint` plants: its path, or why there is none.
    It is built once, before any fault is planted, in a folder of its own that `main` removes."""
    if not SOUND:
        exe = os.path.join(scratch(package + "-sound"), "duniya")
        code, out = blood(["build", "--export-rt", "duniya.main", "-o", exe])
        if code == 0:
            p = subprocess.run([exe, "lint"], env=ENV, capture_output=True, text=True)
            code, out = p.returncode, "lint refuses the sources before any fault is planted:\n" + p.stdout + p.stderr
        SOUND.update(exe=exe, why="" if code == 0 else out)
    return SOUND


def drop_sound():
    if SOUND:
        if os.path.exists(SOUND["exe"]):
            os.remove(SOUND["exe"])
        os.rmdir(os.path.dirname(SOUND["exe"]))
        SOUND.clear()


def one(package, kind, catcher):
    """Runs the check of this kind. Returns (caught, how many other things failed, output)."""
    if kind == "check":
        code, out = blood(["check", "pkg/" + package])
        return code != 0 and catcher in out, 0, out
    if kind == "same":
        return same(package, catcher)
    if kind == "lint":
        sound = sound_program(package)
        if sound["why"]:
            return False, 0, sound["why"]
        p = subprocess.run([sound["exe"], "lint"], env=ENV, capture_output=True, text=True)
        out = p.stdout + p.stderr
        return p.returncode != 0 and "refused lint: lint_failed" in out and catcher in out, 0, out
    if kind == "one":
        p = subprocess.run(["pkg/cli/tools/one.sh"], env=ENV, capture_output=True, text=True)
        out = p.stdout + p.stderr
        last = out.strip().splitlines()[-1] if out.strip() else ""
        return p.returncode != 0 and last.startswith("RED:") and catcher in last, 0, out
    if kind in ("drive", "rough", "rebuilt"):
        # The planted program is called `duniya` like the real one, in a folder of its own.
        folder = scratch(package)
        exe = os.path.join(folder, "duniya")
        # --export-rt: the program hosts the game's image, which finds the runtime in the program.
        code, out = blood(["build", "--export-rt", "duniya.main", "-o", exe])
        if code != 0:
            return False, 0, out
        try:
            code, out = script(kind + ".sh", exe)
        finally:
            os.remove(exe)
            os.rmdir(folder)
        if kind == "drive":
            failed = [l for l in out.splitlines() if l.startswith("MISMATCH")]
            hit = [l for l in failed if catcher in l]
        elif kind == "rebuilt":
            failed = [l for l in out.splitlines() if l.startswith("RED:")]
            hit = [l for l in failed if catcher in l]
        else:
            failed = [l.split(". ", 1)[1] for l in out.splitlines() if l.startswith("FAIL") and ". " in l]
            hit = [l for l in failed if l == catcher]
        return code != 0 and len(hit) > 0, len(failed) - len(hit), out
    code, out = blood(["test", "pkg/" + package])
    lines = out.splitlines()
    failed = [re.sub(r"^\w+\.", "", l.split(" (depth")[0]) for l, n in zip(lines, lines[1:]) if n.lstrip().startswith("fail ")]
    # A plant that does not compile proves nothing about the test: it is not a catch.
    if "refused=0" not in out:
        return False, 0, out
    return catcher in failed, len(failed) - 1, out


def main(package, plants):
    """Run from the repository root. `package` is the folder under pkg."""
    only = sys.argv[1] if len(sys.argv) > 1 else ""
    kinds = [k for k in os.environ.get("PLANT_KIND", "").split(",") if k]
    left_out = [w for w in os.environ.get("PLANT_NOT", "").split("|") if w]
    try:
        ran, survived = run(package, plants, only, kinds, left_out)
    finally:
        drop_sound()
    print(f"planted={ran} caught={ran - survived} survived={survived}")
    sys.exit(1 if survived else 0)


def run(package, plants, only, kinds, left_out):
    """Plants each fault in turn. Returns how many ran and how many survived."""
    survived = 0
    ran = 0
    for what, name, find, put, kind, catcher in plants:
        if not any(word in what for word in only.split("|")):
            continue
        if kinds and kind not in kinds:
            continue
        if left_out and any(word in what for word in left_out):
            continue
        path = name if "/" in name else f"pkg/{package}/src/{name}"
        clean = open(path).read()
        ran += 1
        if clean.count(find) != 1:
            print(f"STALE  {what}: the text to change occurs {clean.count(find)} times in {path}")
            survived += 1
            continue
        if os.environ.get("PLANT_STALE"):
            continue
        if kind == "lint":
            sound_program(package)
        try:
            open(path, "w").write(clean.replace(find, put))
            caught, others, out = one(package, kind, catcher)
            if caught:
                print(f"caught {what}\n       by {kind}: {catcher}" + (f"  (also failed: {others})" if others else ""))
            else:
                survived += 1
                print(f"SURVIVED {what}\n       expected {kind}: {catcher}\n" + "\n".join("       | " + l for l in out.splitlines()[-12:]))
        finally:
            open(path, "w").write(clean)
        sys.stdout.flush()
    return ran, survived
