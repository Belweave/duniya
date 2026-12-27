#!/usr/bin/env python3
"""Plant one fault at a time in the bytes of a library of clips and show that the named test catches it.

Run from the repository root:  python3 pkg/anim/tools/plant.py [WORD]
With WORD, only the plants whose name contains it. A plant is caught only if the test it names failed and the assert that fired
holds the words given for it. The file is put back whatever happens. The last line counts; exit 1 if one survives.
"""
import os, re, subprocess, sys

SRC, TESTS = "pkg/anim/src/library.blood", "pkg/anim/src/anim_tests.blood"
NEAR = "a library is the same to a hair after it was bytes, and a twentieth as long"
ANKLES = "the ankles that a pose gives have the same bits as those that were found when the clip was added"
REFUSED = "bytes that are cut, changed, of another form or another body's are refused, in words"
# (what the fault is, text to find, text to put, what must catch it, words of the assert that fired)
PLANTS = [
    ("a joint's turn is kept half as finely", "const TURN: f32 = 16384.0", "const TURN: f32 = 8192.0", NEAR, "turn < 0.013"),
    ("root and pelvis are kept a quarter as finely", "const FINE: f32 = 65536.0", "const FINE: f32 = 16384.0", NEAR, "place < 0.013"),
    ("numbers are cut off and not rounded", "x * fine + 0.5", "x * fine", NEAR, "turn < 0.013"),
    ("differences are never taken: the file is long", "for k in 1..4u8 {", "for k in 1..1u8 {", NEAR, "data.len <"),
    ("only first differences are tried", "for k in 1..4u8 {", "for k in 1..2u8 {", NEAR, "data.len <"),
    ("second differences are summed in the wrong order", "b += all[k]; a += b; all[k] = a } }\n    if order == 3", "a += b; b += all[k]; all[k] = a } }\n    if order == 3", NEAR, "turn < 0.013"),
    ("the contacts lose the right foot", "(three[0][f] & 15)", "(three[0][f] & 3)", NEAR, "back.contacts == l.contacts"),
    ("an ankle is found with the knee's bend left out", "for i in 1..way.len() {\n        turn = turn.mul(l.turn(g, way[i - 1]))", "for i in 1..way.len() {\n        if i < 2 { turn = turn.mul(l.turn(g, way[i - 1])) }", ANKLES, "to_bits()"),
    ("changed bytes are taken", "|| std.hash.xxh64(data[r.at..data.len], 0) != hash", "|| hash == 0", REFUSED, "were changed"),
    ("an old form is taken for this one", "if form != FORM {", "if form > FORM {", REFUSED, "is of form 1"),
]

def main():
    word = sys.argv[1] if len(sys.argv) > 1 else ""
    whole, ran, caught = open(SRC).read(), 0, 0
    try:
        for name, find, put, test, words in PLANTS:
            if word not in name: continue
            ran += 1
            if whole.count(find) != 1: print(f"NOT PLANTED: {name}: its text is there {whole.count(find)} times"); continue
            open(SRC, "w").write(whole.replace(find, put))
            r = subprocess.run(["blood", "test", "pkg/anim"], capture_output=True, text=True, env=dict(os.environ, BLOOD_NO_VERDICT_CACHE="1"))
            lines = open(TESTS).read().split("\n")
            # Blood names the line of the assert, not its text.
            fired = [lines[int(n) - 1] for n in re.findall(re.escape(test) + r" \(" + re.escape(TESTS) + r":(\d+)\)", r.stdout + r.stderr)]
            ok = any(words in line for line in fired); caught += ok
            print(("caught:   " if ok else "SURVIVED: ") + name, flush=True)
            if not ok: print("\n".join((r.stdout + r.stderr).splitlines()[-25:]))
    finally:
        open(SRC, "w").write(whole)
    print(f"planted={ran} caught={caught} survived={ran - caught}")
    return 1 if caught < ran else 0

sys.exit(main())
