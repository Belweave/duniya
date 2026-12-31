#!/usr/bin/env python3
"""Plant one fault at a time in `play` and show that the named check catches it (AGENTS.md
rule 3).

Run from the repository root:

  python3 pkg/play/tools/plant.py [WORD]   every plant whose name or description contains WORD
  python3 pkg/play/tools/plant.py --tests  only the checks that are tests (a few minutes less)

Each plant edits one file, runs its checks and puts the file back. A check is one of
  test  a test of `blood test pkg/play` that must be among the failures
  case  the one case of `pkg/play/tools/try.sh --plant NAME` that must be RED, alone
A plant that names both is run through both. Every case of try.sh has a plant here that
turns it, and only it, red. A run of try.sh takes about a minute, so the whole table takes
about a quarter of an hour. The last line is `planted=N caught=N survived=M`; exit 1 if any
fault survived. The tree is left as it was found either way: `git status` shows it.

try.sh uses this same table:
  plant.py --apply NAME   put the fault in and print the case it must turn RED and what it is
  plant.py --restore      take a fault out again, if one is in
"""
import os, re, subprocess, sys

ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))))
KEEP = os.path.join(ROOT, "pkg/play/out/.plant")
ENV = dict(os.environ, BLOOD_NO_VERDICT_CACHE="1", PATH=os.path.expanduser("~/.blood/bin") + os.pathsep + os.environ.get("PATH", ""))

SESSION = "pkg/play/src/session.blood"
STAGE = "pkg/play/src/stage.blood"
SWAP = "pkg/play/src/swap.blood"
AGAIN = "pkg/play/src/again.blood"
ROOM = "pkg/play/program/src/room.blood"
TALLY = "pkg/play/src/tally.blood"
MADE = "pkg/sim/src/made.blood"

T_SERVICE = "the service on the real world: what is read is the world's, a push arrives, chance is the world's"
T_GONE = "a number that names no body the game was given, or one that is gone, is answered by a value that says so"
T_REWIND = "rewind: back to a tick and forward again by the same image gives the same hashes"
T_BUDGET = "the steady game phase asks for no memory: 300 ticks under a budget of none"
T_TICK = "the tick with a closure for the game phase is sim.step, hash for hash"
T_STOP = "a game that answers a stop code ends the step with GameStopped and that code; a body gone is counted, not trapped on"
T_REFUSED = "a snapshot the game cannot read, or the host cannot, is refused with neither half changed"
T_BOTH = "both halves are snapshotted and restored together, and the run from there is the same run"
T_AFTER = "the image's second call comes after physics and is told what happened there; the first is told nothing"
T_NUMBERS = "a game's numbers arrive in the world and are in its state: how a walker goes, its depths, what water does"
T_HOLD = "a game can take hold of a body, carry it and let it go, and is told what it meets"
T_ACT = "the image's systems act on the real bodies, and the game phase comes after input and before physics"
T_TALLY = "the tally says which system did what to which body, and that it did nothing to the others"
T_REPORT = "the tally is no state: the hash of both halves is the same whether it is read, cleared or left; and the same ticks give the same tally after a rewind"
T_STILL = "a push on a body that does not give way is not counted as something the game did to it"
T_ROUND = "whoever walks goes round somebody who stands in their way, be that the second in the world or the three-hundredth"
T_SEATS = "a game reads each player's controls and which walker is theirs, and seat 0 is the one a game for one asks"
T_MADE = "a game makes a box, a ball and a capsule, moves them, meets them and takes them away; and never a body of the level"
T_TWICE = "seventy thousand bodies at one place: bbox3d's handle comes round again, and no number does"
T_KEPT = "a made body is in the hash and the snapshot from the tick it is made in; a world that never made one has the bytes it always had"

T_LAP = "a game goes back to its lap in one tick with both halves, brings its best along, and races on the same way; and from the start it has a new state of its own"
T_DEAL = "chance goes back with the point and gives the same deal; it goes on, and the clock runs on, when the game says so as it begins again"
T_NO_POINT = "a point that is not there, one too many and one too large are told to the host by name, and the game goes on from where it is"
T_OVER = "a tape in which a game begins again twice is the same run twice, and whoever goes back over it in time is in it at every tick"

PLACES = "pkg/play/src/places.blood"
T_SAILS = "a game goes to another place with its state as it is, when that is ready; it is told on arriving, and the bodies it may name are those of the place"
T_STAYS = "a place that is not there, one where one is, a way that it does not have and one too many are told to the host by name, and one stays"
T_FRO = "a tape that goes to and fro is the same run twice; whoever goes back over it in time is where they were at every tick; and another program can be there too"

# name, what the fault is, file, text to find, text to put, test that catches it, case that catches it
SETTINGS = "pkg/play/src/settings.blood"
T_SET = "settings: they come with the tape's first tick before the game's own, stay over a point and over the level's start, and the same tape makes the same world"
T_AWAY = "settings: a game is told in one tick that it is put away"

PLANTS = [
    ("settings-go-back", "how loud it is goes back with the race", "pkg/play/src/again.blood", "    if settings is .Some(text) { let _ = s.sets(mut w, text) }\n", "", T_SET, None),
    ("settings-late", "the game's first tick is made without them", SESSION, "    if when == .Before { s.takes_brought(mut w) }", "    if when == .After { s.takes_brought(mut w) }", T_SET, None),
    ("settings-away", "a game is never told that it is put away", "pkg/play/src/again.blood", "return s.world[0].brought.away", "return false", T_AWAY, None),
    ("places-bodies", "the bodies a game may name stay those of the place it began in", PLACES, "        std.mem.swap(mut s.bodies, mut s.elsewhere[i].bodies)\n", "", T_SAILS, None),
    ("places-offered", "a number of one place's body names one of another's", PLACES, "    if s.here == here { return }", "    if true { return }", T_SAILS, None),
    ("places-untold", "the game is not told that it has arrived", PLACES, "contains(api.GAME_ARRIVES)", "contains(\"nothing\")", T_SAILS, None),
    ("places-smooth", "what is seen is on its way from the other place", PLACES, "    w.has_begun_again()?\n", "", T_SAILS, None),
    ("places-silent", "nobody is told why one does not go", PLACES, "    if done is .Err(why) { s.no_way(name, why); return 0 }", "    if done is .Err(_) { return 0 }", T_STAYS, None),
    ("places-room", "nobody is told that there is no more room for places", PLACES, "{ mut st => st.no_point(api_name(to), api.NO_ROOM_FOR_PLACE) }", "{ mut _st => () }", T_STAYS, None),
    ("places-new", "a place that is wanted new is as it was left", PLACES, "        api.GOES_NEW => try s.world[0].goes_to(place, false),", "        api.GOES_NEW => try s.world[0].goes_to(place, true),", T_FRO, None),
    ("put-nowhere", "a body that could be put nowhere is said to be there", "pkg/play/src/made.blood",
     "    if !s.knows(body) || !finite([at.x, at.y, at.z, long]) || std.f32.abs(long - 1.0) > 0.001 { return false }", "    if !s.knows(body) || !finite([at.x, at.y, at.z, long]) || std.f32.abs(long - 1.0) > 0.001 { return true }", T_MADE, None),
    ("again-host-alone", "only the host's half goes back to a point", AGAIN, "        match move half { .Some(bytes) => (try s.live.restore(bytes)) is .Ok(_), .None => false }", "        half is .Some(_)", T_LAP, None),
    ("again-brings-nothing", "the game is not asked what it brings along", AGAIN, "    if s.live.image.card.entries.contains(api.GAME_AGAIN) {", "    if false {", T_LAP, None),
    ("again-old-start", "the game's state at the level's own beginning is made of another seed", SESSION, "stage, seed: setup.seed,", "stage, seed: setup.seed + 1,", T_LAP, None),
    ("again-tape-clock", "the game is told the tape's tick for its own", STAGE, "s.world[0].clock() }", "s.world[0].tick }", T_LAP, None),
    ("again-same-chance", "a game that wants another deal gets the same", AGAIN, "        api.CHANCE_GOES_ON => s.world[0].anew(.ChanceGoesOn),\n", "        api.CHANCE_GOES_ON => true,\n", T_DEAL, None),
    ("again-same-clock", "a clock that is to run on goes back", AGAIN, "        api.CLOCK_RUNS_ON => s.world[0].anew(.ClockRunsOn),\n", "        api.CLOCK_RUNS_ON => true,\n", T_DEAL, None),
    ("again-silent", "nobody is told of a point that is not there", AGAIN, "fn Stage.no_point(mut s: Stage, name: api.Name, kind: u32) { if s.no_action is .None {", "fn Stage.no_point(mut s: Stage, name: api.Name, kind: u32) { if false {", T_NO_POINT, None),
    ("again-large-silent", "nobody is told of a point that is too large", AGAIN, "is .Some(name) {\n        on_stage", "is .Some(name) && false {\n        on_stage", T_NO_POINT, None),
    ("again-half-without", "another program is given the host's half and not its points", SESSION, "    for p in points { out.push_u64_le(p.len()); out.push_bytes(p) }\n", "    for p in points { out.push_u64_le(0) }\n", T_OVER, None),
    ("tally-silent", "the game pushes a body and the tally holds nothing of it", STAGE,
     "physics.push(s.of(body), vec3(impulse))) is .Ok(_)\n                if done {", "physics.push(s.of(body), vec3(impulse))) is .Ok(_)\n                if done && false {",
     T_TALLY, None),
    ("tally-false", "a push that was refused, or moved nothing, is counted as the game's doing", TALLY,
     "?? 0.0) > 0.0 {", "?? 1.0) >= 0.0 {",
     T_STILL, None),
    ("tally-after", "what is done when no system runs is laid on the last one that ran", SESSION,
     "    runs(s.stage, when, .None)\n", "",
     T_TALLY, None),
    ("tally-kept", "the tally is not cleared, so ticks before the step are told as the step's", TALLY,
     "let _ = std.hot.try_with_box_mut<Stage, ()>(s.stage) { mut st => st.tally[0].clear() }\n", "",
     T_REPORT, None),
    ("tally-hashed", "counting a push draws from the world's chance, so the report changes the hash", TALLY,
     "fn Stage.pushed(mut s: Stage, act: Act, body: u64, by: api.V3) {\n", "fn Stage.pushed(mut s: Stage, act: Act, body: u64, by: api.V3) {\n    let _ = s.world[0].draw()\n",
     T_SERVICE, None),
    ("made-unsaved", "the bodies a game made are in no snapshot and no hash", MADE,
     "fn World.has_made(w: World) -> bool { w.made.last > 0 }", "fn World.has_made(w: World) -> bool { w.made.last > 1000000000 }",
     T_KEPT, None),
    ("made-forgotten", "a snapshot forgets how many were ever made, so a number is given twice after a rewind", MADE,
     "    m.last = std.bytes.load_u64_le(data, at + 4)\n", "",
     T_KEPT, None),
    ("made-twice", "a body gets the number after the newest that is there, not after the newest there ever was", MADE,
     "    w.made.last += 1\n", "    w.made.last = if w.made.rows.is_empty() { 1 } else { w.made.rows[w.made.rows.len() - 1].serial + 1 }\n",
     T_TWICE, None),
    ("made-level", "a game can take away a body of the level", MADE,
     "let .Some(i) = w.made.find(number) else { return false }", "let .Some(i) = w.made.find(number) else { return !((try w.physics.remove_body(w.body_named(number))) is .Err(_)) }",
     T_MADE, None),
    ("leak", "the seed of the game's half depends on the folder the image is assembled in", ROOM,
     "        seed: cfg.seed,\n", "        seed: cfg.seed + (if cfg.scratch.contains(\"/again/\") { 1 } else { 0 }),\n",
     None, "plain"),
    ("chance", "this machine's draw of chance for the game is one bit off the world's", STAGE,
     "{ mut s => s.world[0].draw() }", "{ mut s => s.world[0].draw() ^ 1 }",
     T_SERVICE, "cross"),
    ("carry-always", "a state whose type did not change is carried as text all the same", "pkg/live/src/swap.blood",
     "    if fits != 1 {\n", "    if true || fits != 1 {\n",
     None, "constant"),
    ("touched", "a swap that carries the state draws once from the world's chance", SWAP,
     "    reload.close()\n    if receipt.taken()", "    reload.close()\n    if receipt.outcome is .Carried { .. } { let _ = w.draw() }\n    if receipt.taken()",
     None, "field"),
    ("fresh-world", "the rehearsal runs on the world as the program builds it, not on the copy it was sent", SWAP,
     "    let fitted = try take_half(mut world, data)\n", "    let fitted = try { let _ = sim.Snapshot.from_bytes(data)? }\n",
     None, "trap"),
    ("gone-as-origin", "a body that is gone is answered as a body at the origin", STAGE,
     "                if at is .Ok(v) { reading(v) } else { UNKNOWN }",
     "                if at is .Ok(v) { reading(v) } else { reading(phys.Vec3.new(0.0, 0.0, 0.0)) }",
     T_GONE, "stale"),
    ("half-back", "going back restores the host's half only", SESSION,
     "{ mut out => out.push_bytes(was) }) { data =>\n            let given = try s.live.restore(data.to_vec())\n            given is .Ok(_)\n        }?\n",
     "{ mut out => out.push_bytes(was) }) { data => data.len == data.len }?\n",
     T_REWIND, "rewind"),
    ("kept-elsewhere", "a kept image is looked for in the scratch folder", SESSION,
     "    try { live.open(live.kept_file(sources.kept, id))? }", "    try { live.open(live.kept_file(sources.scratch, id))? }",
     None, "kept"),
    ("names-copied", "the game phase copies the systems' names on every tick", SESSION,
     "    let code = s.live.run_telling(when == .After) { place => runs(s.stage, when, .Some(place)) }\n", "    let code = if s.live.systems().is_empty() { api.GO } else { s.live.run_telling(when == .After) { place => runs(s.stage, when, .Some(place)) } }\n",
     T_BUDGET, "budget"),
    ("clock-early", "the compiler's time is read before the compiler has ended", "pkg/live/src/session.blood",
     "                let built = build.wait(clock)\n", "                let built = build.end(clock())\n",
     None, "time"),
    ("scratch-left", "the scratch is not removed", "pkg/play/tools/clean.sh",
     "\nrm -rf \"$out\"\n", "\n: rm -rf \"$out\"\n",
     None, "quiet"),
    ("pace-dropped", "the speed a game gives a walker is taken and not kept", STAGE,
     "                    def.speed = pace.speed\n", "",
     T_NUMBERS, "definition"),
    ("rehearsed-half", "a rehearsal leaves out the game's second call", "pkg/live/src/rehearse.blood",
     "        went(copy.run_after(), tick)?\n", "",
     None, "trap"),
    # ---- caught by tests alone
    ("one-call", "the game's second call is its first again", SESSION,
     "    let code = s.live.run_telling(when == .After) { place => runs(s.stage, when, .Some(place)) }\n", "    let code = s.live.run_telling(false) { place => runs(s.stage, when, .Some(place)) }\n",
     T_AFTER, None),
    ("told-as-another", "a landing is told as something else", STAGE,
     "        .Landed => api.LANDED,\n", "        .Landed => api.LEFT,\n",
     T_AFTER, None),
    ("gait-half", "a number of a walker's gait is left out", STAGE,
     "slide_friction: gait.slide_friction,\n", "\n",
     T_NUMBERS, None),
    ("not-a-number", "a number of a game's that is none gets into the state", STAGE,
     "    for x in numbers { if !std.f32.is_finite(x) { return false } }\n", "",
     T_NUMBERS, None),
    ("depths-kept", "the depths after the one a game sets are kept", STAGE,
     "    d.count = place\n", "    if d.count == place { d.count = place }\n",
     T_NUMBERS, None),
    ("fluid-dropped", "what a game says of a fluid is taken and not kept", STAGE,
     "linear_drag: fluid.linear_drag, angular_drag: fluid.angular_drag }\n                s.note(.Fluid", "angular_drag: fluid.angular_drag }\n                s.note(.Fluid",
     T_NUMBERS, None),
    ("level-jumps", "a surface a game sends somewhere goes there evenly whatever it asked", STAGE,
     "if smooth { sim.Curve.Smooth } else { sim.Curve.Even }", "sim.Curve.Even",
     T_NUMBERS, None),
    ("kinds-mixed", "a body a game takes hold of is made loose", STAGE,
     "if kind == api.KINEMATIC { phys.BodyKind.Kinematic }", "if kind == api.KINEMATIC { phys.BodyKind.Dynamic }",
     T_HOLD, None),
    ("tells-not", "a body that is to tell of its contacts does not", STAGE,
     "set_tells(s.of(body), on)", "set_tells(s.of(body), false)",
     T_HOLD, None),
    ("not-offered", "a body of the world that the game was not given can be named by its number", STAGE,
     "    body != api.NO_BODY && index < s.offered.len() && s.offered[index].to_u64() == body >> 32", "    body != api.NO_BODY",
     T_GONE, None),
    ("no-game", "the tick with a closure for the game phase runs no game phase", SESSION,
     "    sim.step_in_two(mut w, record, game)?\n", "    sim.step(mut w, sim.Game.none(), record)?\n",
     T_TICK, None),
    ("stop-ignored", "a stop code is not looked at", SESSION,
     "    sim.step_in_two(mut w, record) { when, mut world => s.phase(when, mut world) }?\n",
     "    sim.step_in_two(mut w, record) { when, mut world =>\n        let _ = s.phase(when, mut world)\n        api.GO\n    }?\n",
     T_STOP, None),
    ("not-put-back", "the game's half is not put back when the host's half refuses a snapshot", "pkg/sim/src/snapshot.blood",
     "        let _ = unpack(held.view_of())\n", "",
     T_REFUSED, None),
    ("host-only", "a snapshot holds the host's half only", SESSION,
     "    let packed = s.live.pack()?\n    w.snapshot_with(mut into) { mut out => out.push_bytes(packed) }?", "    w.snapshot(sim.Game.none(), mut into)?",
     T_BOTH, None),
    ("spare-pushed", "the world is not lent to the stage: the game acts on the spare", SESSION,
     "    if !change_places(s.stage, mut w, true) { return STOP_NO_STAGE }\n    // Whose", "    if false && !change_places(s.stage, mut w, true) { return STOP_NO_STAGE }\n    // Whose",
     T_ACT, None),
    ("one-player", "every seat's controls are the first one's", STAGE,
     "controls_of(s.world[0].input_of(seat))", "controls_of(s.world[0].input_of(seat * 0))",
     T_SEATS, None),
    ("seat-number", "a seat says its own number and not its walker's", STAGE,
     "api.Seat { taken: true, walker: id.handle.index }", "api.Seat { taken: true, walker: id.handle.index * 0 + place }",
     T_SEATS, None),
    ("near-256", "the way-finding knows the first 256 walkers alone", "pkg/play/src/minds.blood",
     "for i in 0..w.walkers.len() { let k = w.walkers[i]; m.near.push(", "for i in 0..std.num.min(w.walkers.len(), 256) { let k = w.walkers[i]; m.near.push(",
     T_ROUND, None),
]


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
    return [l.split(" (depth")[0].replace("play.", "", 1) for l, n in zip(lines, lines[1:]) if n.lstrip().startswith("fail ")]


def by_test(catcher):
    p = subprocess.run(["blood", "test", "pkg/play"], env=ENV, capture_output=True, text=True, cwd=ROOT)
    out = p.stdout + p.stderr
    failed = failed_tests(out)
    refused = re.search(r"refused=[1-9]", out) is not None
    caught = catcher in failed and not refused
    return caught, (f"  (also failed: {len(failed) - 1})" if caught else ""), out


def by_case(name, case):
    """try.sh --plant NAME must end RED on `case` and on nothing else."""
    p = subprocess.run([os.path.join(ROOT, "pkg/play/tools/try.sh"), "--plant", name], env=ENV, capture_output=True, text=True, cwd=ROOT)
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
    tests_only = "--tests" in args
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
            print(f"STALE  {name}: the text to change occurs {clean.count(find)} times in {rel}", flush=True)
            ran += 1
            survived += 1
            continue
        checks = []
        if test:
            checks.append(("test", test))
        if case and not tests_only:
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
                print(f"caught {name}: {what}\n       by {kind}: {catcher}{others}", flush=True)
            else:
                survived += 1
                print(f"SURVIVED {name}: {what}\n       expected {kind}: {catcher}\n" + "\n".join("       | " + l for l in out.splitlines()[-16:]), flush=True)
    print(f"planted={ran} caught={ran - survived} survived={survived}")
    sys.exit(1 if survived else 0)


main()
