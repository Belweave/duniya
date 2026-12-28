#!/usr/bin/env python3
"""Plant one fault at a time in the bytes of a library of clips, in how feet stand and in how a head looks, and show that the named test catches it.

Run from the repository root:  python3 pkg/anim/tools/plant.py [WORD]
With WORD, only the plants whose name contains it. A plant is caught only if the test it names failed and the assert that fired
holds the words given for it. The file is put back whatever happens. The last line counts; exit 1 if one survives.
"""
import os, re, subprocess, sys

LIBRARY, FEET, LOOK, TESTS = "pkg/anim/src/library.blood", "pkg/anim/src/feet.blood", "pkg/anim/src/look.blood", "pkg/anim/src/anim_tests.blood"
NEAR = "a library is the same to a hair after it was bytes, and a twentieth as long"
ANKLES = "the ankles that a pose gives have the same bits as those that were found when the clip was added"
REFUSED = "bytes that are cut, changed, of another form or another body's are refused, in words"
TURNS = "in a turn right about one foot stands while the other steps, it turns on its spot, and the body does not sink"
HELD = "a foot that is held stays where it stands, and the root keeps up with its model"
HEADS = "the head turns to what is looked at, the chest least, neither further than a neck goes, and nobody looks behind them"
SOFTLY = "a look comes in and goes out softly, whatever is asked, and leaves nothing behind"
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
FEET_PLANTS = [
    ("a foot alone is let go as soon as one of two", "const ALONE: f32 = 1.5", "const ALONE: f32 = 1.0", TURNS, "floats <"),
    ("a held foot is twisted without end", "if size(twisted) > t.foot_twist {", "if size(twisted) > 9.0 {", TURNS, "twisted <"),
    ("the body sinks for a foot behind it on level ground", "least(t.hips_level + most(a.model.at.y - f.feet[side].ground, 0.0), t.hips_drop)", "t.hips_drop", TURNS, "low >"),
    ("no foot rises on its ball", "const TIP_MOST: f32 = 0.7", "const TIP_MOST: f32 = 0.0", TURNS, "slips <"),
    ("a leg that is too short pulls its foot along", "if short > 0.0005 && o.on != 0 {", "if short > 0.02 && o.on != 0 {", HELD, "worst < 0.001"),
]
LOOK_PLANTS = [
    ("the chest turns as far as the neck to a look", "const CHEST: f32 = 0.22", "const CHEST: f32 = 0.6", HEADS, "got_chest - chest"),
    ("a head turns as far as it is asked to look", "yaw = within(turn, 0.0 - t.look_yaw, t.look_yaw)", "yaw = turn", HEADS, "got - head"),
    ("a look goes on behind the back", "weight = 1.0 - smooth(ASTERN.0, ASTERN.1, size(turn))", "weight = 1.0", HEADS, "got - head"),
    ("a look goes down for up", "Quat.about(0, 0.0 - pitch)", "Quat.about(0, pitch)", HEADS, "up > 0.3"),
    ("a look goes over to another place at once", "        g.yaw = y\n", "        g.yaw = yaw\n", SOFTLY, "fastest <"),
    ("a look turns the hips", "f.turn_to(s, s.chest, Quat", "f.turn_to(s, PELVIS, Quat", SOFTLY, "never.f.places[j]"),
    ("a look that is over stays by a hair", "if weight == 0.0 && g.weight < 0.0005 {", "if weight == 2.0 {", SOFTLY, "never.f.hash()"),
]

def main():
    word = sys.argv[1] if len(sys.argv) > 1 else ""
    ran, caught = 0, 0
    for src, (name, find, put, test, words) in [(LIBRARY, p) for p in PLANTS] + [(FEET, p) for p in FEET_PLANTS] + [(LOOK, p) for p in LOOK_PLANTS]:
        if word not in name: continue
        ran += 1
        whole = open(src).read()
        if whole.count(find) != 1: print(f"NOT PLANTED: {name}: its text is there {whole.count(find)} times"); continue
        try:
            open(src, "w").write(whole.replace(find, put))
            r = subprocess.run(["blood", "test", "pkg/anim"], capture_output=True, text=True, env=dict(os.environ, BLOOD_NO_VERDICT_CACHE="1"))
        finally:
            open(src, "w").write(whole)
        lines = open(TESTS).read().split("\n")
        # Blood names the line of the assert, not its text.
        fired = [lines[int(n) - 1] for n in re.findall(re.escape(test) + r" \(" + re.escape(TESTS) + r":(\d+)\)", r.stdout + r.stderr)]
        ok = any(words in line for line in fired); caught += ok
        print(("caught:   " if ok else "SURVIVED: ") + name, flush=True)
        if not ok: print("\n".join((r.stdout + r.stderr).splitlines()[-25:]))
    print(f"planted={ran} caught={caught} survived={ran - caught}")
    return 1 if caught < ran else 0

sys.exit(main())
