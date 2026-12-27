#!/usr/bin/env python3
"""Plant one fault at a time in pkg/walk and show that the named test catches it: only for the things that matter here,
the same tape giving the same world, the tape holding what the simulation got, the camera staying out of walls, and the loop by hand
making the ticks that are due and no other.

Run from the repository root:  python3 pkg/walk/tools/plant.py [WORD]
With WORD, only the plants whose name contains it. A plant is caught only if the test it names failed and the assert that
fired holds the words given for it. Exit 1 if one survives. Each file is put back whatever happens.
"""
import os, re, subprocess, sys

SRC, HAND = "pkg/walk/src/run.blood", "pkg/walk/src/hand.blood"
ENV = dict(os.environ, BLOOD_NO_VERDICT_CACHE="1")
SAME = "the same hands give the same tape and the same hash at every tick, and the tape read back gives them again"
TAPE = "what is on the tape is what the simulation got, bit for bit"
CAMERA = "all over the room the camera is out of every wall"
DUE = "the ticks are those that are due by the clock, whatever the pictures' rate, and a long stop is not caught up with"
ENDS = "a tick that cannot be made ends the run and says why, and no other is asked for"
ALONE = "sim.step(mut r.room.world, sim.Game.none(), r.tape.at(r.room.world.tick))?"

# (what the fault is, text to find, text to put, what must catch it, words of the assert that fired); a fault of the loop is in HAND
PLANTS = [
    ("a picture moves the walker a hair: the world depends on how often it is looked at",
     "    let m = r.room.world.walkers[0].mover\n",
     "    r.room.world.walkers[0].mover.pos = r.room.world.walkers[0].mover.pos.add(v(0.0001, 0.0, 0.0))\n    let m = r.room.world.walkers[0].mover\n",
     SAME, "again.hashes == a.run.hashes"),
    ("the simulation gets a look that is one step off the one on the tape",
     ALONE, "let off = r.tape.at(r.room.world.tick)\n        if off.input.hands is .Some(h) { let other = h; other.yaw = h.yaw ^ 1; off.input.hands = .Some(other) }\n        sim.step(mut r.room.world, sim.Game.none(), off)?",
     TAPE, "a.run.room.world.input == a.given"),
    ("the camera is told that nothing is ever in its way",
     "look, seconds) { from, radius, along => free(r.room.world.physics, from, radius, along) }", "look, seconds) { _from, _radius, _along => 1.0f32 }",
     CAMERA, "a.blocked > 200"),
    ("the camera asks with a ball a tenth of its size",
     "look, seconds) { from, radius, along => free(r.room.world.physics, from, radius, along) }", "look, seconds) { from, radius, along => free(r.room.world.physics, from, 0.1 * radius, along) }",
     CAMERA, "a.in_wall == 0"),
]
LOOP = [
    ("the loop catches up with a stop of the whole machine",
     "std.num.min(now - (h.last ?? now), LONGEST)", "(now - (h.last ?? now))", DUE, "world.tick - before == 6"),
    ("the loop makes one tick a picture and no more",
     "    while h.owed >= sim.DT {\n        h.owed -= sim.DT\n", "    if h.owed >= sim.DT {\n        h.owed = 0.0\n", DUE, "world.tick == 100"),
    ("the loop goes on after a tick that could not be made",
     "            return host.Next.Quit\n", "", ENDS, "next is .Quit"),
]

def main():
    word = sys.argv[1] if len(sys.argv) > 1 else ""
    files = {at: open(at).read() for at in (SRC, HAND)}
    survived = ran = 0
    try:
        for at, name, find, put, test, words in [(SRC, *p) for p in PLANTS] + [(HAND, *p) for p in LOOP]:
            if word not in name: continue
            ran += 1
            whole = files[at]
            if whole.count(find) != 1:
                print(f"NOT PLANTED: {name}: its text is there {whole.count(find)} times"); survived += 1; continue
            open(at, "w").write(whole.replace(find, put))
            ran = subprocess.run(["blood", "test", "pkg/walk"], capture_output=True, text=True, env=ENV)
            open(at, "w").write(whole)
            said = ran.stdout + ran.stderr
            # Blood names the line of the assert, not its text.
            fired = [open(f).read().split("\n")[int(n) - 1] for f, n in re.findall(r"walk:walk\." + re.escape(test) + r" \((pkg/walk/src/\w+_tests\.blood):(\d+)\)", said)]
            caught = any(words in line for line in fired)
            print(("caught:   " if caught else "SURVIVED: ") + name, flush=True)
            if not caught:
                survived += 1
                print("\n".join(said.splitlines()[-25:]))
    finally:
        for at, whole in files.items(): open(at, "w").write(whole)
    print(f"planted={ran} caught={ran - survived} survived={survived}")
    return 1 if survived else 0

sys.exit(main())
