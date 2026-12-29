"""Plant one fault at a time in a package and show that the named test catches it, for the reason
named (AGENTS.md rule 3; docs/lessons.md: "a planted fault can be caught by the wrong rule").

Used by pkg/phys/tools/plant.py and pkg/sim/tools/plant.py. A plant is

    (what the fault is, file, text to find, text to put, the test that must catch it, why)

The file is edited, the one test is run with `blood test PKG -k TEST --exact`, and the file is put
back. The plant is caught only if that test fails (not: is refused by the compiler) and `why` is
found either in what the failure says, such as `heap_budget_exceeded in phys:phys.World.step`, or
in the source line of the assert that failed, such as `w.bodies().len == 60`. So a fault that
turns the test red at another assert, or by a trap nobody meant, survives.
"""
import os, re, subprocess, sys

ENV = dict(os.environ, BLOOD_NO_VERDICT_CACHE="1")
ENV["PATH"] = os.path.expanduser("~/.blood/bin") + os.pathsep + ENV.get("PATH", "")


def run_test(package, test):
    p = subprocess.run(["blood", "test", package, "-k", test, "--exact"], env=ENV, capture_output=True, text=True)
    return p.stdout + p.stderr


def reasons(out):
    """What a failed run says, and the source lines of the asserts that failed."""
    said = [out]
    for path, line in re.findall(r"assert failed in [^\n]*?\(([^():\n]+\.blood):(\d+)\)", out):
        try:
            said.append(open(path).read().splitlines()[int(line) - 1])
        except (OSError, IndexError):
            pass
    return "\n".join(said)


def main(package, src, plants):
    only = sys.argv[1] if len(sys.argv) > 1 else ""
    # One part of the table, for a copy of the tree of its own: PLANT_PART=1/3 is every third plant.
    part, parts = (int(n) for n in os.environ.get("PLANT_PART", "0/1").split("/"))
    plants = plants[part::parts]
    ran = survived = 0
    for what, name, find, put, test, why in plants:
        if only not in what:
            continue
        path = src + name
        clean = open(path).read()
        if clean.count(find) != 1:
            print(f"STALE  {what}: the text to change occurs {clean.count(find)} times in {name}")
            survived += 1
            ran += 1
            continue
        ran += 1
        # PLANT_STALE=1 changes nothing and runs nothing: it says which plants no longer find their text.
        if os.environ.get("PLANT_STALE"):
            continue
        try:
            open(path, "w").write(clean.replace(find, put))
            out = run_test(package, test)
            counts = re.search(r"executed=(\d+) passed=(\d+) failed=(\d+) skipped=(\d+) refused=(\d+)", out)
            failed = counts is not None and counts.group(1) == "1" and counts.group(3) == "1" and counts.group(5) == "0"
            caught = failed and why in reasons(out)
        finally:
            open(path, "w").write(clean)
        if caught:
            print(f"caught {what}\n       by: {test}\n       why: {why}")
        else:
            survived += 1
            how = "the test did not fail" if not failed else f"the test failed, but not by `{why}`"
            print(f"SURVIVED {what}\n       expected: {test}\n       {how}\n" + "\n".join("       | " + l for l in out.splitlines() if not l.lstrip().startswith("#"))[-3000:])
    if os.environ.get("PLANT_STALE"):
        print(f"nothing was planted: {ran - survived} of {ran} find their text")
        sys.exit(1 if survived else 0)
    print(f"planted={ran} caught={ran - survived} survived={survived}")
    sys.exit(1 if survived or ran == 0 else 0)
