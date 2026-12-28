#!/usr/bin/env python3
"""Plant one fault at a time in pkg/stage, by which the grey room is played, and in pkg/walk, and show that the named test catches it: only for the things that matter here,
the same tape giving the same world, the tape holding what the simulation got, the camera staying out of walls, the loop by hand
making the ticks that are due and no other, the pause menu leaving no mark on the tape, what is heard following what the figure and the room do, and the deferred frame being told where things were, when to forget, and where the torch is.

Run from the repository root:  python3 pkg/walk/tools/plant.py [WORD]
With WORD, only the plants whose name contains it. A plant is caught only if the test it names failed and the assert that
fired holds the words given for it. Exit 1 if one survives. Each file is put back whatever happens.
"""
import os, re, subprocess, sys

SRC, EYES, HAND, LIT, LAMPS, WORDS, HEARD, MADE, LISTEN = "pkg/stage/src/run.blood", "pkg/stage/src/eyes.blood", "pkg/stage/src/hand.blood", "pkg/stage/src/lit.blood", "pkg/stage/src/lamps.blood", "pkg/walk/src/words.blood", "pkg/stage/src/heard.blood", "pkg/stage/src/made.blood", "pkg/stage/src/listen.blood"
ENV = dict(os.environ, BLOOD_NO_VERDICT_CACHE="1")
SAME = "the same hands give the same tape and the same hash at every tick, and the tape read back gives them again"
TAPE = "what is on the tape is what the simulation got, bit for bit"
CAMERA = "all over the room the camera is out of every wall"
DUE = "the ticks are those that are due by the clock, whatever the pictures' rate, and a long stop is not caught up with"
ENDS = "a tick that cannot be made ends the run and says why, and no other is asked for"
ALONE = "sim.step(mut r.room.world, sim.Game.none(), r.tape.at(r.room.world.tick))?"

# (what the fault is, text to find, text to put, what must catch it, words of the assert that fired); the lists after PLANTS are of the other files
PLANTS = [
    ("a picture moves the walker a hair: the world depends on how often it is looked at",
     "pub fn Run.look(mut r: Run, look: camera.Look, t: f32, seconds: f32) -> camera.Seen {\n",
     "pub fn Run.look(mut r: Run, look: camera.Look, t: f32, seconds: f32) -> camera.Seen {\n    r.room.world.walkers[0].mover.pos.x = r.room.world.walkers[0].mover.pos.x + 0.0001\n",
     SAME, "again.hashes == a.run.hashes"),
    ("the simulation gets a look that is one step off the one on the tape",
     ALONE, "let off = r.tape.at(r.room.world.tick).input(0)\n        if off.hands is .Some(h) { let other = h; other.yaw = h.yaw ^ 1; off.hands = .Some(other) }\n        sim.step(mut r.room.world, sim.Game.none(), sim.Record { inputs: [off], edits: [] })?",
     TAPE, "a.run.room.world.input_of(0) == a.given"),
]
EYE = [
    ("the camera is told that nothing is ever in its way",
     "{ from, radius, along => free(r.room.world.physics, from, radius, along) }", "{ _from, _radius, _along => 1.0f32 }", CAMERA, "a.blocked > 200"),
    ("the camera asks with a ball a tenth of its size",
     "{ from, radius, along => free(r.room.world.physics, from, radius, along) }", "{ from, radius, along => free(r.room.world.physics, from, 0.1 * radius, along) }", CAMERA, "a.in_wall == 0"),
]
LOOP = [
    ("the loop catches up with a stop of the whole machine",
     "std.num.min(now - (h.last ?? now), LONGEST)", "(now - (h.last ?? now))", DUE, "world.tick - before == 6"),
    ("the loop makes one tick a picture and no more",
     "    while h.owed >= sim.DT {\n        h.owed -= sim.DT\n", "    if h.owed >= sim.DT {\n        h.owed = 0.0\n", DUE, "world.tick == 100"),
    ("the loop goes on after a tick that could not be made",
     "            return .None\n", "", ENDS, "next is .Quit"),
]
ONCE = "one press of a key counts once, however many pictures come before the next tick"
TOLD = "the deferred frame takes the whole room, tick after tick, and says of each thing where it was in the frame before"
CUT = "a picture taken from elsewhere is a cut, and one from beside the last is not"
PRESS = "the torch goes on with one press and off with the next, is as long about it as its shadow, and the world does not know of it"
WALL = "the torch is in no wall and lights the way the player looks, but no further round than an arm goes"
FRAME = [
    ("the deferred frame is not told where a thing was",
     "before: s.was[s.next] ?? now, casts", "before: now, casts", TOLD, "tick $i: thing $k"),
    ("the deferred frame is never told that the eye jumped",
     "eye.sub(before.eye).length() > STRIDE || ahead.dot(before.target.sub(before.eye)) < TURN", "false", CUT, "a cut is $cut"),
]
LIGHT = [
    ("a button that is held turns the torch on and off at every tick",
     "    if down && !l.down { l.on = !l.on }\n", "    if down { l.on = !l.on }\n", PRESS, "no torch after"),
    ("the torch is there at once, before its shadow is",
     "const TORCH_TICKS: f32 = 10.0", "const TORCH_TICKS: f32 = 1.0", PRESS, "a.colour.r > 0.35"),
    ("the hand with the torch goes through a wall",
     "out.scale(free(p, chest, 0.07, camera.v3(out.x, out.y, out.z)))", "out", WALL, "the hand is through the wall"),
    ("the torch follows the look all the way round",
     "look.yaw - me.facing), 0.0 - arm, arm)", "look.yaw - me.facing), -4.0 + 0.0 * arm, 4.0)", WALL, "the torch looks to"),
]

PAUSED = "a pause makes no tick, turns no look, and puts nothing on the tape: the world after it is that of one who never paused"
CLOSED = "a button that closed the menu is heard once it was let go and goes down again"
READ = "all that the room says can be read over any picture, at every size, and its line stands long enough"
SAYS = "before the shut gate a prompt says how it opens, in the words of the device that was used last, and nowhere else"
MENU = [
    ("one press of C counts in every picture until a tick is made",
     "frame.input.take_press(.Char(67))", "frame.input.was_pressed(.Char(67))", ONCE, "h.capsule"),
    ("ticks are made behind the open menu",
     "        return .Some(Looked { seen: r.look(h.look, t, 0.0), t })\n", "", PAUSED, "r.room.world.tick == ticks"),
    ("the clock runs on behind the menu, and the time is made up for",
     "        frame.hold_pointer = false\n        h.last = .Some(now)\n", "        frame.hold_pointer = false\n", PAUSED, "b.hashes.len() <= a.hashes.len()"),
    ("the button that closed the menu is heard by the room",
     "h.mute = std.u32.MAX; ", "", CLOSED, "heard == ["),
    ("a button that closed the menu is never heard again",
     "        h.mute = h.mute & x.buttons.to_u32()\n", "", CLOSED, "heard == ["),
    ("the last device is the pad for ever",
     "    if frame.input.pressed.len() > 0 || frame.input.buttons_pressed != 0 { return .Keys }\n", "", SAYS, "h.device == .Keys"),
]
SAID = [
    ("the prompt at the gate stays when it is open",
     "gate.y < GATE_DOWN + 0.01 && ", "", SAYS, "said_is(said_of(r, .Keys, text.Pause {}), .None)"),
    ("the line of the scene is gone before it can be read",
     "from: 60, until: 270", "from: 60, until: 120", READ, "p.text"),
]

FOOT = "a foot makes one step when it comes down, however long it stands, and none when it was hardly up or there are no feet"
LOUDER = "a run is heard louder than a walk, and a walk louder than one who shifts a foot"
LOW = "the low room rings and the hall hardly does"
KINDS = "stone, a crate, the moving plate and the pool are four grounds, and each has a sound of its own"
BETWEEN = "a wall between the ears and a lamp muffles it, and open air does not"
GROANS = "the gate groans while it moves and is still when it stands"
HOLDS = "a pause fades all of it out and holds it, and what was sounding goes on after, with no click"
CLEAN = "every sound that is made here is clean, says where it is from, and is the same each time"
MEMORY = "a tick that is heard asks for no memory, also when a step begins"
QUIET = "a room that cannot be heard makes nothing, and one that can is told of the menu"
SOUNDS = [
    ("a foot that stands steps again and again",
     "std.mem.replace(mut h.up[side], 0)", "h.up[side]", FOOT, "steps at"),
    ("a clip that changes under a foot is a step",
     "const LIFTED: u64 = 5", "const LIFTED: u64 = 1", FOOT, "steps at"),
    ("a run is no louder than a walk",
     "loudness_at(speed) *", "loudness_at(1.5) *", LOUDER, "still ${still.0}"),
    ("the low room rings as the hall does",
     "    m.zones = room.zones.clone()\n", "", LOW, "a quarter of a second after"),
    ("a crate is stone to a foot",
     "return p.ground", "return if p.ground == .Wood { .Stone } else { p.ground }", KINDS, "== .Wood"),
    ("no wall is ever asked about",
     "    m.occlude { ears, at => wall_between(r.room.world.physics, ears, at) }\n", "", BETWEEN, "the lamp in the closet"),
    ("the floor is in the way of the foot on it",
     "(1.0 - hit.fraction) * long > ITS_OWN", "hit.fraction < 1.0", BETWEEN, "== 0.0"),
    ("the gate groans on when it stands",
     "if g.rest == 6 { m.stop(g.voice, 0.2) }", "", GROANS, "before $before"),
    ("a pause cuts the sound off",
     "h.level + if held { 0.0 - by } else { by }", "if held { 0.0f32 } else { 1.0 }", HOLDS, "a pause: before"),
    ("what sounds runs on behind a pause",
     "if held && h.level == 0.0 && !h.held { h.hold(mut m, true) }", "", HOLDS, "s.m.counts().0 == voices"),
    ("every sound that began is kept for ever",
     "if h.keeps { h.began", "if true { h.began", MEMORY, "heap_budget_exceeded"),
    ("a quiet room makes its sounds all the same",
     "    if !on { return Aloud {} }\n", "", QUIET, "m.counts().0 == 0"),
]
CLIPS = [
    ("the hum does not end where it began",
     "hz.to_f64() * 3.0 * k", "hz.to_f64() * 3.1337 * k", CLEAN, "${c.name}"),
    ("a step begins and ends with a jolt",
     "    c.fade(rise, fall)\n", "    for x in mut c.l { x += 0.1 }\n", CLEAN, "${c.name}"),
]

JUDGED = "the judge calls a silence a fault where a lamp is in clear sight, and not in the low room, which has none"
JUDGE = [
    ("the judge of a tape passes over a silence", "if hums { findings.push", "if false { findings.push", JUDGED, "calls_it_silent(broken)"),
]

def main():
    word = sys.argv[1] if len(sys.argv) > 1 else ""
    files = {at: open(at).read() for at in (SRC, EYES, HAND, LIT, LAMPS, WORDS, HEARD, MADE, LISTEN)}
    survived = ran = 0
    try:
        for at, name, find, put, test, words in [(SRC, *p) for p in PLANTS] + [(EYES, *p) for p in EYE] + [(HAND, *p) for p in LOOP] + [(LIT, *p) for p in FRAME] + [(LAMPS, *p) for p in LIGHT] + [(HAND, *p) for p in MENU] + [(WORDS, *p) for p in SAID] + [(HEARD, *p) for p in SOUNDS] + [(MADE, *p) for p in CLIPS] + [(LISTEN, *p) for p in JUDGE]:
            if word not in name: continue
            ran += 1
            whole = files[at]
            if whole.count(find) != 1:
                print(f"NOT PLANTED: {name}: its text is there {whole.count(find)} times"); survived += 1; continue
            open(at, "w").write(whole.replace(find, put))
            done = subprocess.run(["blood", "test", "pkg/walk", "-k", test], capture_output=True, text=True, env=ENV)
            open(at, "w").write(whole)
            said = done.stdout + done.stderr
            # Blood names the line of the assert, not its text.
            fired = [open(f).read().split("\n")[int(n) - 1] for f, n in re.findall(r"walk:walk\." + re.escape(test) + r" \((pkg/walk/src/\w+_tests\.blood):(\d+)\)", said)]
            # An assert in a helper of that test, the only one that ran, is a trap and names its own function.
            fired += [open(f).read().split("\n")[int(n) - 1] for f, n in re.findall(r"assertion_failed in walk:walk\.\w+ at (pkg/walk/src/\w+_tests\.blood):(\d+)", said)]
            caught = any(words in line for line in fired) or (words == "heap_budget_exceeded" and words in said)
            print(("caught:   " if caught else "SURVIVED: ") + name, flush=True)
            if not caught:
                survived += 1
                print("\n".join(said.splitlines()[-25:]))
    finally:
        for at, whole in files.items(): open(at, "w").write(whole)
    print(f"planted={ran} caught={ran - survived} survived={survived}")
    return 1 if survived else 0

if __name__ == "__main__": sys.exit(main())
