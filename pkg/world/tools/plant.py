#!/usr/bin/env python3
"""Plant one fault at a time in pkg/world and show that the named check catches it (AGENTS.md rule 3).

Run from the repository root:  python3 pkg/world/tools/plant.py [WORD]
With WORD, only the plants whose name contains it are run. The runner, and what each kind of
check is, are in pkg/cli/tools/planting.py. The script exits 1 if any fault survives, and
leaves the tree as it found it either way.
"""
import os, sys

sys.dont_write_bytecode = True
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", "cli", "tools"))
import planting

BUILDS = "the gym builds, and every thing in it has one name that finds it again"
SAME = "the gym is the same world every time it is built, at tick 0 and after 300 ticks"
LEVELS = "an unknown level is refused with the list of those there are"
NAMES = "a name is level/thing in small letters, digits and dashes, and no name is taken twice"
TAPE = "a tape file says its level and comes back the same; anything else is refused"
LOOKS = "what a thing of the gym is said to look like is the shape that collides, and no two things share a colour"
IMAGES = "a tape file says which image ran from which tick and the hash it was saved with, and a file of version 1 is still read"
LATER = "a tape file that begins later has with it what the world was then, whole or in pieces, and one that has not is refused"
MOVING = "the bodies a game may act on are the level's dynamic bodies, in the order of the names"

# (what the fault is, file, text to find, text to put, kind, what must catch it)
PLANTS = [
    # the level is the same world everywhere: its state at tick 0 and after 300 ticks is written out
    ("a crate stands a tenth of a millimetre higher", "gym.blood",
     "phys.Vec3.new(-2.0, 0.3, -3.0)", "phys.Vec3.new(-2.0, 0.3001, -3.0)",
     "test", SAME),
    ("the ball bounces a little more", "gym.blood",
     "restitution: 0.4", "restitution: 0.41",
     "test", SAME),
    ("the gym's chance generator starts elsewhere", "gym.blood",
     "0x6779_6D00_2026_1227u64", "0x6779_6D00_2026_1228u64",
     "test", SAME),
    ("the walker starts a step to the side", "gym.blood",
     "pos: phys.Vec3.new(0.0, 0.95, 0.0)", "pos: phys.Vec3.new(0.5, 0.95, 0.0)",
     "test", SAME),
    # nothing in a level reads the clock, a file or a random source: the compiler holds that
    ("the level reads the clock", "gym.blood",
     "    let names = Names.new()\n    let flat", "    let names = Names.new()\n    let _ = std.sys.Clock.now()\n    let flat",
     "check", "std.sys.Clock"),
    ("the level reads a file", "gym.blood",
     "    let names = Names.new()\n    let flat", "    let names = Names.new()\n    let _ = try std.sys.Fs.exists(\"world/gym.txt\")\n    let flat",
     "check", "std.sys.Fs"),
    ("the level draws from the machine's random source", "gym.blood",
     "    let names = Names.new()\n    let flat", "    let names = Names.new()\n    let _ = try std.crypto.SipKey.random()\n    let flat",
     "check", "std.sys.Random"),
    # every thing has one name
    ("the crates have no names", "gym.blood",
     "phys.Material { density: 300.0 })?\n    names.add(name, .Body { body: b }, .Box { half: half }, colour)?", "phys.Material { density: 300.0 })?",
     "test", BUILDS),
    ("the walker is not the player", "gym.blood",
     "    w.set_player(walker)?\n", "",
     "test", BUILDS),
    ("the ball is named as a crate is found", "gym.blood",
     "    names.add(\"gym/ball\", .Body { body: ball }, .Sphere", "    names.add(\"gym/the-ball\", .Body { body: ball }, .Sphere",
     "test", BUILDS),
    ("names come out in the order the level made them", "names.blood",
     "    while at > 0 && n.rows[at - 1].name > n.rows[at].name {", "    while false {",
     "test", NAMES),
    ("a name is taken twice", "names.blood",
     "        if r.name == name { fail .Taken { name: name.clone() } }", "        if false { fail .Taken { name: name.clone() } }",
     "test", NAMES),
    ("a name with a capital letter is a name", "names.blood",
     "        let letter = c >= 97 && c <= 122", "        let letter = (c >= 97 && c <= 122) || (c >= 65 && c <= 90)",
     "test", NAMES),
    ("a name may have a folder inside it", "names.blood",
     "    slashes == 1 && !start", "    slashes >= 1 && !start",
     "test", NAMES),
    ("a name may end at its slash", "names.blood",
     "    slashes == 1 && !start", "    slashes == 1",
     "test", NAMES),
    ("a name is added without being held against the grammar", "names.blood",
     "    if !good_name(name) || is_made_name(name) { fail .NotAName { name: name.clone() } }", "",
     "test", NAMES),
    # levels by name
    ("a level nobody made builds the gym", "levels.blood",
     "    if level != \"gym\" { fail .NoLevel { level: level.clone(), known: levels() } }", "",
     "test", LEVELS),
    ("the refusal of a level does not list the levels", "levels.blood",
     "fail .NoLevel { level: level.clone(), known: levels() }", "fail .NoLevel { level: level.clone(), known: [] }",
     "test", LEVELS),
    # the tape file
    ("a plain sim tape is taken for a tape file", "tapefile.blood",
     "    for i in 0..7u64 { if data[i] != FILE_MAGIC[i] { fail .NotATapeFile } }", "",
     "test", TAPE),
    ("a tape file of another version is read as this one", "tapefile.blood",
     "    if !old && !cut && data[7] != FILE_MAGIC[7] { fail .OtherVersion }", "",
     "test", TAPE),
    ("the level's name in a tape file is not held against the grammar", "tapefile.blood",
     "    if !good_level(level) { fail .BadLevelName }", "",
     "test", TAPE),
    ("the state the level began in is not written", "tapefile.blood",
     "    out.push_u64_le(start)", "    out.push_u64_le(0)",
     "test", TAPE),
    ("a level's name may be 33 bytes", "tapefile.blood",
     "    if name.len() == 0 || name.len() > 32 { return false }", "    if name.len() == 0 || name.len() > 33 { return false }",
     "test", TAPE),
    ("a level's name may start with a digit", "tapefile.blood",
     "        if !(letter || (i > 0 && ((c >= 48 && c <= 57) || c == 45))) { return false }", "        if !(letter || (c >= 48 && c <= 57) || (i > 0 && c == 45)) { return false }",
     "test", TAPE),
    # what a thing looks like: the shape that collides, and a colour of its own
    ("a crate is said to look larger than the box that collides", "gym.blood",
     "    let _ = p.add_box(b, half, phys.Material { density: 300.0 })?\n    names.add(name, .Body { body: b }, .Box { half: half }, colour)?", "    let _ = p.add_box(b, half, phys.Material { density: 300.0 })?\n    names.add(name, .Body { body: b }, .Box { half: phys.Vec3.new(0.5, 0.5, 0.5) }, colour)?",
     "test", LOOKS),
    ("the ball is said to look like a box", "gym.blood",
     ".Sphere { radius: BALL_RADIUS }, tint(0.9, 0.15, 0.12))?", ".Box { half: phys.Vec3.new(BALL_RADIUS, BALL_RADIUS, BALL_RADIUS) }, tint(0.9, 0.15, 0.12))?",
     "test", LOOKS),
    ("the walker has the colour of the ball", "gym.blood",
     "half_height: mover.half_height }, tint(0.15, 0.4, 0.9))?\n    for i in 1..players {", "half_height: mover.half_height }, tint(0.9, 0.15, 0.12))?\n    for i in 1..players {",
     "test", LOOKS),
    # the tape file, version 2: which image ran from which tick, and the hash it was saved with
    ("the hash a tape was saved with is not written", "tapefile.blood",
     "            out.push_u64_le(at.hash)", "            out.push_u64_le(0)",
     "test", IMAGES),
    ("the tick an image runs from is not written", "tapefile.blood",
     "        out.push_u64_le(images[i].from_tick)", "        out.push_u64_le(0)",
     "test", IMAGES),
    ("the image that computes a tick is the one that starts after it", "tapefile.blood",
     "        if images[i].from_tick <= tick { found = .Some(images[i].id.clone()) }", "        if images[i].from_tick <= tick + 1 { found = .Some(images[i].id.clone()) }",
     "test", IMAGES),
    ("a file of version 1 is refused", "tapefile.blood",
     "    if !old && !cut && data[7] != FILE_MAGIC[7] { fail .OtherVersion }", "    if !cut && data[7] != FILE_MAGIC[7] { fail .OtherVersion }",
     "test", IMAGES),
    ("a saved tick past the end of the tape is read", "tapefile.blood",
     "    if saved is .Some(s) { if s.tick > tape.len() { fail .BadSaved } }", "",
     "test", IMAGES),
    ("an image's id that is not sixteen hex digits is read", "tapefile.blood",
     "        if !good_image(images[i].id) || images[i].from_tick > ticks { return false }", "        if images[i].from_tick > ticks { return false }",
     "test", IMAGES),
    # version 3: of a game that keeps its last minutes only
    ("kept: a file that begins later and has not what the world was then is read", "tapefile.blood",
     "        if first == 0 || whole == 0 || whole > length - at { fail .BadWhole }", "        if whole > length - at { fail .BadWhole }",
     "test", LATER),
    ("kept: a tape that begins later is counted from 0", "tapefile.blood",
     "    if first > 0 { tape.begins_at(first) }\n", "",
     "test", LATER),
    # the bodies a game may act on
    ("a fixed body is handed to the game to push", "levels.blood",
     "            if kind == phys.BodyKind.Dynamic { out.push(body) }", "            out.push(body)",
     "test", MOVING),
]

planting.main("world", PLANTS)
