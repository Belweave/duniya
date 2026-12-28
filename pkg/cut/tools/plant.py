#!/usr/bin/env python3
"""Plant one fault at a time in what a take and a cut are made with, and show that the named test catches it, for the reason named.

Run from the repository root:  python3 pkg/cut/tools/plant.py [cut|stage|gfx|sound] [WORD]
The first word is the package, all four one after another unless told otherwise; with WORD, only the plants whose name contains it are run. What "caught" means is in pkg/phys/tools/planting.py, which runs
them. The last line is `planted=N caught=N survived=0` when every fault was caught; the tree is left as it was.
"""
import os, re, subprocess, sys

sys.dont_write_bytecode = True  # leave no __pycache__ in the tree
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", "phys", "tools"))
import planting

CLOCK = "no rate drifts, and a picture lies where its part of a second is"
STAYS = "what a person did to a project is there after a new take, and all else is new"
ORDER = "somebody's own order in time stays theirs, and their sound still lies where it did in its shot"
MOVED = "shots that somebody only changed round stay where they were put, though the game has one of them longer now"
UNTOUCHED = "a cut that nobody touched is the scene it was made from"
ROUND = "two shots changed round and one trimmed at both ends: every shot, line and sound is where the cut has it"
TOLD = "what no game has is told by its name and its place, and left out"
OFF = "at 24 a second a cut can lie between two ticks, and how far off is said"
WORDS = "a scene is written in the game's own words, and by its own constants"
AGAIN = "what a scene showed is found again by its ticks, and a shot that goes on after its cut is the same shot"
MOMENT = "at the very moment of a cut the new shot is there, and nothing is between the two"
LONGER = "a shot is the same for longer when its marks are all in it, and is not when one lies after its end"
SCREEN = "a film's picture is what the screen shows, before it is rounded to bytes, and again after another size of the picture"
BACK = "an EXR is read back to the bit, plain and packed, whatever its height, and is the same file twice"
ROUNDED = "a picture is rounded by no more than nobody can see, once and for all, and packs to much less for it"
QUEUE = "two pictures on their way at once come back in their order, each as if it had been alone"
NOISE = "the noise against bands is where a film takes it out of"
STEMS = "three mixers that each leave the others' buses out add up to the one that has all, ring and all"

# (what the fault is, file, text to find, text to put, the test that must catch it, why it fails)
ALL = {
    "cut": [
        ("a picture's moment is rounded to a tick", "rate.blood", "rest: n % r.pictures, of: r.pictures }", "rest: 0, of: r.pictures }", CLOCK, "part"),
        ("a new take writes over what a person changed", "project.blood", "if now == was { return", "if true { return", STAYS, "Nobody must"),
        ("a person's order in time is taken for the engine's", "project.blood", "if !same_timing(c, n) { theirs = true;", "if !same_timing(c, n) { ", MOVED, "number(c"),
        ("the sound of a shot stays where the old take had it", "project.blood", ".Some(to) => mine = with(mine, \"in\", .Some(whole(to)))", ".Some(_to) => {}", ORDER, "132"),
        ("a clip reaches past the end of its new take", "project.blood", "    if from + long <= most { return c.clone() }", "    if from + long <= most + 9 { return c.clone() }", ORDER, "42"),
        ("a trimmed shot begins at its beginning", "back.blood", "let from = std.num.max(round(want), 0).to_u64()", "let from: u64 = s.inside", ROUND, "at_of"),
        ("a piece of a longer move is worked out by itself", "back.blood", "if longest[i] == 0 || longest[i] >= made { continue }", "if longest[i] < 999999 { continue }", ROUND, "lasts"),
        ("a sound stays where it was when its shot is moved", "back.blood", "let as_was = to == from\n", "let as_was = true\n", ROUND, "chime"),
        ("a title is left out in silence", "back.blood", "        if known { continue }\n        let what", "        if known || true { continue }\n        let what", TOLD, "nothing says"),
        ("nobody is told that the camera is off", "back.blood", "off_s: off })", "off_s: 0.0 })", OFF, "off_s"),
        ("a shot is written by its name and not by the game's", "code.blood", "return .Some(rest[0..n].clone()) }\n    }", "return .None }\n    }", WORDS, "UP_ONE"),
        ("a scene ends a tick late", "back.blood", "{ m.tick + (s.to - s.from) }", "{ m.tick + (s.to - s.from) + 1 }", UNTOUCHED, "b.scene =="),
    ],
    "stage": [
        ("a shot goes on a tick late after its cut", "filming.blood", "(tick - from + inside).to_u32() + 1", "(tick - from + inside).to_u32() + 2", AGAIN, "tick 320"),
        ("a film leaves the camera another than it was", "filming.blood", "    r.was_seen = kept.1\n    r.cam = kept.2\n", "    r.cam = kept.2\n", AGAIN, "before"),
        ("the first picture of a cut is between the two shots", "filming.blood", "else if first { r.was_seen = r.seen }", "else if first { r.was_seen = r.was_seen }", MOMENT, "b.eye"),
        ("the length that a shot says is not worked out", "shots.blood", "shot.lasts ?? 0.0)", "0.0)", LONGER, "picture(t"),
    ],
    "gfx": [
        ("a film is taken without the last pass's dots", "film.blood", ".AsShown => Glass { view: made.view, tonemap, words, window: true, quick: true },", ".AsShown => Glass { view: made.view, tonemap: made.lit, words, plain: true, quick: true },", SCREEN, "from what the screen shows"),
        ("red and blue change places in the file", "exr.blood", "let (src, dst) = (at + (2 - c) * 2, into + c * w * 2)", "let (src, dst) = (at + c * 2, into + c * w * 2)", BACK, "rgba"),
        ("a value is rounded by more than nobody can see", "exr.blood", ".AsShown => 0.25f32", ".AsShown => 0.4f32", ROUNDED, "is written as"),
        ("the pictures on their way come back the newest first", "film.blood", "g.films.remove(0)", "g.films.remove(g.films.len() - 1)", QUEUE, "== one"),
        ("a film keeps the noise of a screen", "film.blood", "text.replace(BANDS_WGSL, \"\")", "text.replace(BANDS_WGSL, BANDS_WGSL)", NOISE, "still_of"),
    ],
    "sound": [
        ("the room still rings with what is left out", "mix.blood", "m.left_out >> s.bus.to_u32() & 1 == 1", "m.left_out >> s.bus.to_u32() & 1 == 2", STEMS, "away from it"),
    ],
}

if len(sys.argv) > 1 and sys.argv[1] in ALL:
    which = sys.argv.pop(1)
    planting.main(f"pkg/{which}", f"pkg/{which}/src/", ALL[which])
else:
    # All four, one after another, and one line for the sum of them.
    sums = [0, 0, 0]
    for which in ALL:
        out = subprocess.run([sys.executable, __file__, which, *sys.argv[1:]], capture_output=True, text=True).stdout
        print(out, end="", flush=True)
        for k, n in enumerate(re.search(r"planted=(\d+) caught=(\d+) survived=(\d+)", out).groups()): sums[k] += int(n)
    print("planted=%d caught=%d survived=%d" % tuple(sums))
    sys.exit(1 if sums[2] else 0)
