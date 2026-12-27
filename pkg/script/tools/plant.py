#!/usr/bin/env python3
"""Plant one fault at a time in pkg/script and show that the named test catches it: only for the rules the rest leans on, which are
that a script goes on the same from a saved state, that a wait is not answered wrongly, that one which goes wrong is stopped,
and that an edit never keeps a place whose past is not the new table's.

Run from the repository root:  python3 pkg/script/tools/plant.py [WORD]
The runner and its kinds are in pkg/cli/tools/planting.py. Exit 1 if a fault survives; the tree is left as it was.
"""
import os, sys

sys.dont_write_bytecode = True
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", "cli", "tools"))
import planting

DOOR = "a door waits for its signal, counts, and opens"
SIDE = "tracks run side by side and a third waits for both"
TICKS = "a wait of ticks lasts so many ticks, and what is posted by an action is heard a tick later"
LIMIT = "one that never ends is stopped at its limit, and says what it waited for"
LOOP = "a loop with no wait, and an action that refuses, stop the one script and no other"
HASH = "every part of a running script is in the hash"
QUIET = "a tick in which nothing begins or ends asks for no memory"
FITS = "a state that no book fits is stopped, not run"
NOBODY = "a wait for what nobody sends"
AHEAD = "reload: a step added ahead is run when it gets there"
BEHIND = "reload: a step added behind: the state is entered again and the variables stay"
HALF = "reload: a wait that has had one of its events is not taken anew: the state is entered again"
NAMES = "reload: states and variables go by name"

PLANTS = [
    ("an event about somebody else answers a wait for `Owner`", "run.blood",
     ".Owner => who == owner, .Id", ".Owner => true, .Id", "test", DOOR),
    ("all of these is met by one of these", "run.blood",
     "            let all = true\n            for x in of { if !x.holds(t, signals, mut leaf) { all = false } }",
     "            let all = false\n            for x in of { if x.holds(t, signals, mut leaf) { all = true } }", "test", SIDE),
    ("an event posted by an action is lost", "run.blood",
     "        next = std.mem.take(mut c.posted)\n", "        next = []\n", "test", TICKS),
    ("nothing stops a script at its limit", "run.blood",
     "    if def.limit > 0 && i.age > def.limit { stop(mut i, .Overdue); return }\n", "", "test", LIMIT),
    ("an action that refuses is passed over", "run.blood",
     "if c.refused is .Some(why) { .Stop(.Refused(why)) } else { .Next }", ".Next", "test", LOOP),
    ("how long a track has waited is not in the hash", "script.blood",
     "t.pc.to_u64() | t.since.to_u64() << 32", "t.pc.to_u64()", "test", HASH),
    ("a list is made anew every tick", "run.blood",
     "    if next.len() == 0 { s.posted = move heard } else { s.posted = move next }", "    s.posted = move next", "test", QUIET),
    ("a state read from a file is run as it stands", "run.blood",
     "        if !fits(book.defs[d], s.running[k]) { stop(mut s.running[k], .BadIndex); continue }\n",
     "        if !fits(book.defs[d], s.running[k]) { continue }\n", "test", FITS),
    ("nobody asks whether an event is posted", "check.blood",
     "for e in events { if !d.hears.contains(e) {", "for e in events { if false {", "test", NOBODY),
    ("a wait begins again at every edit, wherever it lies", "reload.blood",
     "        if d >= pc {", "        if d > pc && t.mode is .Done {", "test", AHEAD),
    ("steps that have run may be changed under it", "reload.blood",
     "        return again(move out, \"$place: step $d changed and it is past it, at $pc\")\n", "        continue\n", "test", BEHIND),
    ("a wait that has had an event is taken anew, and waits for ever", "reload.blood",
     "            if t.taken != 0 {", "            if false {", "test", HALF),
    ("variables go by their place", "reload.blood",
     "if place_of(old.vars, v.name) is .Some(at) && at.to_u64() < i.vars.len() { vars.push(i.vars[at.to_u64()]) }",
     "if vars.len() < i.vars.len() { vars.push(i.vars[vars.len()]) }", "test", NAMES),
]

planting.main("script", PLANTS)
