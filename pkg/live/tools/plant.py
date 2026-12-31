#!/usr/bin/env python3
"""Plant one fault at a time in the hot swap and show that the named check catches it
(AGENTS.md rule 3).

Run from the repository root:

  python3 pkg/live/tools/plant.py [WORD]   every plant whose name or description contains WORD
  python3 pkg/live/tools/plant.py --try    the same, and every plant that names a case of
                                           try.sh is ALSO run through `try.sh --plant NAME`
                                           (about a minute each)

Each plant edits one file, runs its check and puts the file back. A check is one of
  test  a test of `blood test pkg/live` that must be among the failures
  case  the one case of `pkg/live/tools/try.sh --plant NAME` that must be RED, alone
A plant with a test is run by the test; a plant with only a case is run through try.sh.
The last line is `planted=N caught=N survived=M`; exit 1 if any fault survived. The tree is
left as it was found either way.

try.sh uses this same table:
  plant.py --apply NAME   put the fault in and print what it is and the case it must turn RED
  plant.py --restore      take a fault out again, if one is in
"""
import os, re, subprocess, sys

ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))))
KEEP = os.path.join(ROOT, "pkg/live/out/.plant")
ENV = dict(os.environ, BLOOD_NO_VERDICT_CACHE="1")

SWAP = "pkg/live/src/swap.blood"
SESSION = "pkg/live/src/session.blood"
STANDIN = "pkg/live/program/src/standin.blood"

# name, what the fault is, file, text to find, text to put, test that catches it, case that catches it
QUICK = "a session begins on an optimised image, a swap is built quickly, and what a swap left is made anew by the next session and by no other"
PLANTS = [
    ("quick-stays", "a session begins on the quick image that a swap left", SESSION,
     "&& !(std.sys.Fs.exists(quick_mark(image)) ?? false) {", "&& true {", QUICK, None),
    ("mark-stays", "the mark of a quick image stays when the optimised one is made", "pkg/live/src/make.blood",
     "if ok && made is .Optimised {", "if false && made is .Optimised {", QUICK, None),
    ("wrong-tick", "the stand-in host takes an edit in one tick early", STANDIN,
     "            if cfg.edits[plan].at == tick {", "            if cfg.edits[plan].at == tick + 1 {",
     None, "constant"),
    ("no-rows", "the row count is skipped when a state is read", SWAP,
     "    if has != rows {\n        given_up(im, state, hands)", "    if false && has != rows {\n        given_up(im, state, hands)",
     "a column added without mending is caught by the row count: refused, the copy dropped, the old state runs on", "column"),
    ("no-names", "a name the image lacks is looked up as slot 0", SWAP,
     "    for name in names { systems.push(im.card.slot(name)?) }", "    for name in names { systems.push(im.card.slot(name) ?? 0) }",
     "a name the new image lacks refuses the swap, by name, and the old image runs on", "name"),
    ("called-twice", "the second call of a tick runs the first call's systems", SWAP,
     "{ l.run_slots(l.bound.after) }", "{ l.run_slots(l.bound.systems) }",
     "the two calls of a tick run each its own systems, and one the image lacks is refused by name before any tick", None),
    ("no-rehearsal", "an image is taken without its rehearsal", SESSION,
     "    if r.plan.rehearse_ticks == 0 || r.plan.rehearser.is_empty() {", "    if true || r.plan.rehearse_ticks == 0 || r.plan.rehearser.is_empty() {",
     None, "trap"),
    ("half", "going back to a snapshot restores the game's half only", SWAP,
     "    if !host(s.host) {\n", "    if false && !host(s.host) {\n",
     "both halves are snapshotted together and go back together; a host half that cannot go back leaves the game's as it was", "snapshot"),
    # The third and the fourth of `api.World` are `position` and `velocity`: the same words both ways, so no
    # shape differs, and the game's pushes still arrive. Numbered from the other end instead, as this plant was
    # while the service had nine operations, none does, and a changed constant rightly changes nothing.
    ("shape", "the generated image side numbers two operations of a service the wrong way round", "pkg/api/src/derive.blood",
     "            let number = u32_lit(mut b, i.to_u32())", "            let number = u32_lit(mut b, if i == 2 { 3u32 } else if i == 3 { 2u32 } else { i.to_u32() })",
     None, "wire"),
    ("no-shapes", "the host accepts an image built against another definition of a service", "pkg/api/src/door.blood",
     "FILLED BELOW", "FILLED BELOW",
     "an image that asks for a service the host lacks, or another definition of it, is refused at the door", "definition"),
    # ---- caught by tests alone
    ("names-its-blood", "the compiler is started without being told its version", "pkg/live/src/make.blood",
     r'BLOOD_TOOLCHAIN=\"$${BLOOD_TOOLCHAIN:-$$0}\" exec', "exec",
     "the compiler is told the version the sources pin, whoever set one already keeps it, and one that is not there is said so", None),
    ("last-word", "the pin is named over what somebody has set in BLOOD_TOOLCHAIN", "pkg/live/src/make.blood",
     "$${BLOOD_TOOLCHAIN:-$$0}", "$$0",
     "the compiler is told the version the sources pin, whoever set one already keeps it, and one that is not there is said so", None),
    ("kept-said-carried", "a receipt says carried for a state that stayed in its box", SWAP,
     "outcome: if b.carried { .Carried { rows: b.rows } } else { .Kept },", "outcome: if !b.carried { .Carried { rows: b.rows } } else { .Kept },",
     "a changed constant: the state stays in its box, the hash is the same on both sides, the next tick is new code", None),
    ("dropped-early", "the old state is dropped before the new image's names are looked up", SWAP,
     "            // The copy made for the new image is given up; the old state was never touched.\n", "            given_up(l.image, l.state, l.hands)\n",
     "the old state is dropped last: a name missed after a carry leaves it whole", None),
    ("copy-kept", "a copy that lost rows is left behind", SWAP,
     "    if has != rows {\n        given_up(im, state, hands)\n", "    if has != rows {\n",
     "a column added without mending is caught by the row count: refused, the copy dropped, the old state runs on", None),
    ("any-door", "a door of another version is asked for its card", "pkg/live/src/image.blood",
     "    if version != api.DOOR {", "    if false && version != api.DOOR {",
     "a door of another version is refused before its card is read", None),
    ("own-clock", "the carry is not timed by the caller's clock", SWAP,
     "        carry_ns = clock() - t0\n", "        carry_ns = 0\n",
     "the carry is timed by the caller's clock and by nothing else", None),
    ("game-not-put-back", "a host half that cannot go back leaves the game's half restored alone", SWAP,
     "        l.restore(was)?\n", "",
     "both halves are snapshotted together and go back together; a host half that cannot go back leaves the game's as it was", None),
    ("restore-anything", "bytes that are no state are taken for one", "pkg/live/src/swap.blood",
     "    if l.image.call(api.GAME_RESTORE, l.state, std.hot.box_new(bytes.clone()), l.hands)? == api.NONE {", "    if l.image.call(api.GAME_RESTORE, l.state, std.hot.box_new(bytes.clone()), l.hands)? == 12345 {",
     "the game's half packs to bytes and comes back from them", None),
    ("reason-first", "a receipt puts the reason before the numbers", "pkg/live/src/receipt.blood",
     "FILLED BELOW", "FILLED BELOW",
     "a receipt is one line, with the reason last", None),
    ("exit-lost", "a process that failed is read as one that did not", "pkg/live/src/job.blood",
     "FILLED BELOW", "FILLED BELOW",
     "a second process is not waited for, and its words and its exit code are read when it ends", None),
    ("trap-unnamed", "a trap in the rehearsal is reported as any other exit", "pkg/live/src/rehearse.blood",
     "    if ended.code == 101 { return", "    if ended.code == 9101 { return",
     "the reason a rehearsal gives names a trap, an unfit image and a signal apart", None),
    ("words-lost", "the rehearsal is not told how many rows the state has", "pkg/live/src/rehearse.blood",
     "\"rehearse-rows=${a.rows}\", ", "",
     "the words of a rehearsal arrive as they were sent", None),
    ("tests-copied", "the image's package is assembled with the tests in it", "pkg/live/src/make.blood",
     "name.ends_with(\".blood\") && !name.ends_with(\"_tests.blood\")", "name.ends_with(\".blood\")",
     "the image's package is assembled from copies: no tests, nothing stale, nothing written twice", None),
    ("stale-kept", "a source file that was removed stays in the image's package", "pkg/live/src/make.blood",
     "            if e.kind is .File && !names.contains(e.name) {", "            if false && e.kind is .File && !names.contains(e.name) {",
     "the image's package is assembled from copies: no tests, nothing stale, nothing written twice", None),
    ("caps-given", "the image's package is given access to files", "pkg/live/src/make.blood",
     "caps: []\\n", "caps: [.Fs]\\n",
     "the image's manifest pins the compiler and gives the image no access", None),
]


def fill(name, find, put):
    for i, p in enumerate(PLANTS):
        if p[0] == name:
            PLANTS[i] = p[:3] + (find, put) + p[5:]
            return
    raise SystemExit(f"no plant named {name}")


fill("no-shapes",
     "                if have.hash != need.shape {", "                if false && have.hash != need.shape {")
fill("reason-first",
     "    if r.outcome is .Refused { why, .. } { out.push_str(\" why=${one_line(why)}; the old image runs on\") }\n    out.to_str()",
     "    out.to_str()")
fill("exit-lost",
     "        .Code { code } => code.to_u32(),", "        .Code { code } => 0,")


def read(rel):
    return open(os.path.join(ROOT, rel)).read()


def write(rel, text):
    open(os.path.join(ROOT, rel), "w").write(text)


def restore():
    """Takes out a fault left in by --apply. Answers True if there was one."""
    if not os.path.exists(os.path.join(KEEP, "path")):
        return False
    rel = open(os.path.join(KEEP, "path")).read().strip()
    write(rel, open(os.path.join(KEEP, "clean")).read())
    os.remove(os.path.join(KEEP, "path"))
    os.remove(os.path.join(KEEP, "clean"))
    os.rmdir(KEEP)
    return True


def find_plant(name):
    for p in PLANTS:
        if p[0] == name:
            return p
    return None


def apply(name):
    restore()
    p = find_plant(name)
    if p is None or p[6] is None:
        print("unknown plant. The plants that name a case of try.sh: " + " ".join(q[0] for q in PLANTS if q[6]))
        return 2
    _, what, rel, find, put, _, case = p
    clean = read(rel)
    if clean.count(find) != 1:
        print(f"STALE {name}: the text to change occurs {clean.count(find)} times in {rel}")
        return 3
    os.makedirs(KEEP, exist_ok=True)
    open(os.path.join(KEEP, "clean"), "w").write(clean)
    open(os.path.join(KEEP, "path"), "w").write(rel)
    write(rel, clean.replace(find, put))
    print(f"{case}\t{what} ({rel})")
    return 0


def failed_tests(out):
    lines = out.splitlines()
    return [l.split(" (depth")[0].replace("live_tests.", "") for l, n in zip(lines, lines[1:]) if n.lstrip().startswith("fail ")]


def by_test(catcher):
    p = subprocess.run(["blood", "test", "pkg/live"], env=ENV, capture_output=True, text=True, cwd=ROOT)
    out = p.stdout + p.stderr
    failed = failed_tests(out)
    refused = re.search(r"refused=[1-9]", out) is not None
    caught = catcher in failed and not refused
    return caught, (f"  (also failed: {len(failed) - 1})" if caught else ""), out


def by_case(name, case):
    """try.sh --plant NAME must end RED on `case` and on nothing else."""
    p = subprocess.run([os.path.join(ROOT, "pkg/live/tools/try.sh"), "--plant", name], capture_output=True, text=True, cwd=ROOT)
    out = p.stdout + p.stderr
    red = [l.split(":")[0] for l in out.splitlines() if ": NO" in l]
    last = out.strip().splitlines()[-1] if out.strip() else ""
    caught = p.returncode == 1 and red == [case] and last.startswith("RED")
    return caught, "", out


def main():
    args = sys.argv[1:]
    if args[:1] == ["--apply"] and len(args) == 2:
        sys.exit(apply(args[1]))
    if args[:1] == ["--restore"]:
        print("a planted fault was taken out" if restore() else "no planted fault was in")
        sys.exit(0)
    through_try = "--try" in args
    words = [a for a in args if not a.startswith("--")]
    only = words[0] if words else ""
    if restore():
        print("a planted fault left by an earlier run was taken out first")
    survived = 0
    ran = 0
    for name, what, rel, find, put, test, case in PLANTS:
        if only not in name and only not in what:
            continue
        clean = read(rel)
        if clean.count(find) != 1:
            print(f"STALE  {name}: the text to change occurs {clean.count(find)} times in {rel}")
            ran += 1
            survived += 1
            continue
        checks = []
        if test:
            checks.append(("test", test))
        if case and (through_try or not test):
            checks.append(("case", case))
        for kind, catcher in checks:
            ran += 1
            if kind == "test":
                try:
                    write(rel, clean.replace(find, put))
                    caught, others, out = by_test(catcher)
                finally:
                    write(rel, clean)
            else:
                # try.sh puts the fault in and takes it out itself, from this same table.
                caught, others, out = by_case(name, catcher)
                if read(rel) != clean:
                    write(rel, clean)
                    caught = False
                    out += "\ntry.sh left the fault in"
            if caught:
                print(f"caught {name}: {what}\n       by {kind}: {catcher}{others}")
            else:
                survived += 1
                print(f"SURVIVED {name}: {what}\n       expected {kind}: {catcher}\n" + "\n".join("       | " + l for l in out.splitlines()[-14:]))
    print(f"planted={ran} caught={ran - survived} survived={survived}")
    sys.exit(1 if survived else 0)


main()
