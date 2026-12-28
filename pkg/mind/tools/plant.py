#!/usr/bin/env python3
"""Plant one fault at a time in pkg/mind and show that the named test catches it, for the reason named.

Run from the repository root:  python3 pkg/mind/tools/plant.py [WORD]
With WORD, only the plants whose name contains it are run. What "caught" means is in
pkg/phys/tools/planting.py, which runs them. The last line is `planted=N caught=N survived=0` when
every fault was caught; the tree is left as it was.
"""
import os, sys

sys.dont_write_bytecode = True  # leave no __pycache__ in the tree
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", "phys", "tools"))
import planting

HUNT = "a hunter after a taped player has the same hash twice, after going back 8 ticks at every tick, and on one thread and many"
SIX = "six hunters after four players think at once, and end the same on one thread and on many"
BYTES = "a hunter comes back from its bytes, and bytes that cannot be one are refused"
CROWD = "of 128 players a hunter looks at four in a tick, goes after the clearest, and stays with that one"
SOUND = "a sound behind it brings a hunter to the place, and it gives up and goes home"
MEMORY = "a memory keeps eight, lets the least sure go, and forgets"
EARS = "ears, suspicion"
GOES = "one who goes says that they are on their way, there, and in the very tick that there is no way; and that there is one again"
LEGS = "legs come back from their bytes in every tick, and bytes that cannot be some are refused"

# (what the fault is, file, text to find, text to put, the test that must catch it, why it fails)
PLANTS = [
    # the same after going back, on any number of threads, and with no memory asked for
    ("a number is not given back: when it last looked round", "state.blood", "    h.looked = get_u64(data, mut at)\n", "    let _ = get_u64(data, mut at)\n", BYTES, "Option.Some(p.hunters[0])"),
    ("a number is not given back: where it last got on from", "state.blood", "    h.held_at = get3(data, mut at)\n", "    let _ = get3(data, mut at)\n", HUNT, "assertion_failed in mind:mind.run"),
    ("what its tree remembers is not given back", "state.blood", "{ h.mind.mem[k] = get_u32(data, mut at) }", "{ let _ = get_u32(data, mut at) }", HUNT, "assertion_failed in mind:mind.run"),
    ("a hunter turns by other sums", "hunter.blood", "h.turn_by(w.yaw(), b.turn)", "h.turn_by(w.yaw() + 0.0001, b.turn)", HUNT, "assert one == want"),
    ("a thought asks for memory", "hunter.blood",
     "    let was = h.doing\n    let wish", "    let scratch: Vec<u8> = Vec.with_capacity<u8>(16)\n    scratch.push(1)\n    let was = h.doing\n    let wish", HUNT, "heap_budget_exceeded"),
    # what it does
    ("every player in the cone is looked at", "hunter.blood", "            if v <= how[LOOKS - 1] { continue }\n", "            let _ = clear(eye, others[i].seen_at)\n            if v <= how[LOOKS - 1] { continue }\n", CROWD, "== LOOKS.to_u32()"),
    ("one it has lost keeps it from one it sees", "hunter.blood", "!sees.is_none() && !in_sight {", "!sees.is_none() && h.after.is_none() {", CROWD, "h.after == walker_id(0)"),
    ("it does not hear", "hunter.blood", "        if v > loudest {\n", "        if false {\n", SOUND, "assert told"),
    ("it does not give up", "hunter.blood", "            h.memory.drop(h.after)\n            h.after = core.Handle.none()\n", "", SOUND, "home > 0"),
    ("it does not look round", "hunter.blood", "            if tick - h.began >= b.look_round.to_u64() { .Done } else { .Running }\n", "            .Done\n", SOUND, "looked >= 180"),
    ("it goes round things as if it ran", "hunter.blood", "nav.Me { speed: me.speed * push, ..me }", "me", SOUND, "metres < 6.8"),
    ("a thing that falls startles nobody", "hunter.blood", "        if n.at_once { h.alert.startle(v) }\n", "", "a thing that falls once is gone and looked for, and then home it goes; a step as short is not heeded", "nearest < 0.5"),
    ("one who is there keeps the numbers it was born with", "hunter.blood", "    h.alert.fall = k.habits.fall\n", "", "a hunter that is there already takes the numbers of its kind as they are now", "a.h.alert.level < 0.05"),
    # legs
    ("nobody says that there is no way", "legs.blood", "        l.next = .Nowhere\n        l.trip = .NoWay\n        // Something", "        l.next = .Nowhere\n        l.trip = .Goes\n        // Something", GOES, "turned <= 6"),
    ("a way that opens again is not asked for", "legs.blood", "    let changed = ground != l.ground\n", "    let changed = ground != l.ground && !(l.trip is .NoWay)\n", GOES, "l.trip is .There && far(me.pos, p3(-4.0, -2.0)) < 0.6"),
    ("one who is to stay goes as near as they get", "legs.blood", "if e.nearest && start.found()", "if start.found()", GOES, "push == 0.0"),
    ("a step of the way asks for memory", "legs.blood", "    l.goal = e.goal\n    l.asked", "    let more: Vec<u8> = Vec.with_capacity<u8>(16)\n    more.push(1)\n    l.goal = e.goal\n    l.asked", GOES, "heap_budget_exceeded"),
    ("a number of the legs is not given back", "legs.blood", "    l.gave = get_u64(data, mut at)\n", "    let _ = get_u64(data, mut at)\n", LEGS, "Option.Some(odd)"),
    # the parts
    ("a plan is not begun again when it was left", "tree.blood", "        if m.mem[s + 1] + 1 == now && m.mem[s] != 0 {", "        if m.mem[s] != 0 {", "a tree goes on from a mind that was kept, and one that is too large does nothing", "mut walked, 6, 8"),
    ("a tree with no room runs all the same", "tree.blood", "    if !t.fits() { return .Failed }\n", "", "a tree goes on from a mind that was kept, and one that is too large does nothing", "many.run(mut m, 3)"),
    ("a mood comes down where it went up", "senses.blood", "if a.level < 0.45 { Mood.Curious }", "if a.level < 0.99 { Mood.Curious }", EARS, "b.mood == mood"),
    ("a wall takes nothing off a sound", "senses.blood", "{ v = v * 0.5 }", "{ v = v * 1.0 }", EARS, "== 0.25"),
    ("the newest is always let in", "senses.blood", "    let (at, weakest) = (TRACES, t.sure)\n", "    let (at, weakest) = (TRACES, 2.0f32)\n", MEMORY, "recall(who(900), 700).is_none()"),
    ("nobody is forgotten", "senses.blood", " || tick - t.tick >= m.forget.to_u64() { return 0.0 }\n    t.sure * (1.0 - (tick - t.tick).to_f32() / m.forget.to_f32())", " { return 0.0 }\n    t.sure", MEMORY, "t.sure < 0.51"),
    ("the cone is as wide far off as near by", "senses.blood", "(s.narrow - s.wide) * part", "0.0", "eyes see far ahead and little to the side, and wider near by", "v(7.8, 0.0, 7.8)"),
]

planting.main("pkg/mind", "pkg/mind/src/", PLANTS)
