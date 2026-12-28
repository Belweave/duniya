#!/usr/bin/env python3
"""Plant one fault at a time in pkg/nav and show that the named test catches it, for the reason named.

Run from the repository root:  python3 pkg/nav/tools/plant.py [WORD]
With WORD, only the plants whose name contains it are run. What "caught" means is in
pkg/phys/tools/planting.py, which runs them. The last line is `planted=N caught=N survived=0` when
every fault was caught; the tree is left as it was.
"""
import os, sys

sys.dont_write_bytecode = True  # leave no __pycache__ in the tree
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", "phys", "tools"))
import planting

BYTES = "the gym is baked to the same bytes twice, on one thread and on many, and on every machine"
BEST = "every way between places a metre apart in the gym is at most 1.1 times the best, and as long back as there"
FITS = "where the mesh of the gym says that a walker can stand, physics agrees to 8 cm"
KNOWN = "the ways that were taken round the wrong side are straight now"
ROUGH = "on rough land a way is as long back as there, and as long as the search believed"
WALKS = "a walker of the simulation walks every way of the gym to its end, up the ramp and round the crates"
JUMPS = "a walker jumps a gap and steps off a ledge where its way says so"
DOORS = "ladders and doors do what the level says, and a door is no part of the mesh"
SAME = "an answer does not depend on what was asked before, comes back from its bytes, and asks for no memory"
DOORWAY = "a crate in a doorway shuts it, the way goes by the other door, and there is none when both are shut"
LIFT = "a lift is ground where it rests and only then, and joins what it touches there"
TOLD = "what a moment is hangs on what it is told and not on what was before, and telling it asks for no memory"
BORDER = "a crate that lies over the border of two tiles, and is moved along it, leaves no way out that leads nowhere"
WAITS = "who has to go up is told to wait where the lift will be, to get on, to stay on it, and to walk on"
HEAD_ON = "two walkers of the simulation who meet head on pass, and neither stands"

# (what the fault is, file, text to find, text to put, the test that must catch it, why it fails)
PLANTS = [
    # the bytes
    ("the bake hangs on how many threads there are", "mesh.blood",
     "    let jobs = jobs_of(g)\n    std.tasks.par_for", "    let jobs = jobs_of(g)\n    let how = Bake { error: if std.tasks.Tasks.width() > 1 { how.error } else { 1.0 }, ..how }\n    std.tasks.par_for",
     BYTES, "one.view_of() == many.view_of()"),
    ("a height is rounded another way", "tile.blood", "* FINE + 0.5).to_u16()", "* FINE).to_u16()", BYTES, "assert m.hash() == GYM_MESH"),
    ("two ways of a piece are left out of the bytes", "mesh.blood",
     "            for p in [l.a, l.b, l.c, l.d] { put_v3(mut out, p) }\n", "            for p in [l.a, l.b] { put_v3(mut out, p) }\n", BYTES, "assert m.hash() == GYM_MESH"),
    # where a walker can stand
    ("the mesh comes a voxel nearer to walls", "voxel.blood", "- 0.5, 0.0) * d.cell, most(size((v - z)", "+ 0.5, 0.0) * d.cell, most(size((v - z)", FITS, "deepest < 0.08"),
    ("a low edge is kept from like a wall", "voxel.blood", "    if over >= k.radius { return k.radius }\n", "    if over > 0.0 { return k.radius }\n", BEST, "back.worst < 1.01"),
    ("the ground is not asked how steep it is", "voxel.blood", "if ny * cs >= steep * len && len > 0.0", "if len > 0.0", "a bank a little too steep keeps walkers out", ".found() == can"),
    ("a tile has no way to the next one", "links.blood", "                    met = true\n                }\n", "                    met = true\n                    let _ = try out.pop()\n                }\n", BEST, "assert ours < FAR"),
    # the search
    ("what lies outside the view is reached round its right corner, as in Bones", "query.blood",
     "    let x = through(v.apex, p, v.left, v.right)\n", "    let x = if side_of(v.apex, v.right, p) < 0.0 { v.right } else { v.left }\n", BEST, "inside.over == 0"),
    ("a view takes a corner that is past its other side, as in Bones", "query.blood",
     "        if past(v.apex, q.right, left, -1.0) {", "        if !same_place(v.apex, v.left) && past(v.apex, q.right, left, -1.0) {",
     "a string that bends always bends round a corner of a later portal, or a search would never end", "bend is .Right"),
    ("a string bends round its own last corner, as in Bones", "query.blood", "{ return (q, .Right) }", "{ return (v, .Right) }",
     "a string that bends always bends round a corner of a later portal, or a search would never end", "bent(behind, bend).left_at == 7"),
    ("a portal is a bound where the string stands on it, as in Bones", "query.blood",
     "same_place(apex, right) && same_place(apex, nearest_on(apex, a, b))\n", "same_place(apex, right) && false\n", KNOWN, "assert worst < 1.05"),
    ("the search is not made new", "query.blood", "    s.mark += 1\n    s.used = 0\n", "    s.used = 0\n", SAME, "assert way == first"),
    ("a way asks for memory", "query.blood", "    s.begin()\n", "    s.begin()\n    let scratch: Vec<u8> = Vec.with_capacity<u8>(16)\n    scratch.push(1)\n", SAME, "heap_budget_exceeded"),
    ("a shut door is not asked for", "query.blood", "    if !f.doors.is_open(p.door) { return f.door_wait }\n", "", DOORS, "way_of(m, mut s, a, b, shut).partial"),
    ("a ray goes through a shut door", "query.blood", " || (q.door != p.door && !f.doors.is_open(q.door)) }", " }", DOORS, "shut).t < 0.6"),
    ("dear ground costs what other ground does", "query.blood", ".area.to_u64()] - 1.0\n", ".area.to_u64()] * 0.0\n", "dear ground is walked round, and forbidden ground never walked", "length > 50.0"),
    ("where a way was is not in its bytes", "query.blood", "for x in [w.count, w.at, (if", "for x in [w.count, 1, (if", SAME, "Way.unpack(out.view_of()) == Option.Some(way)"),
    # steering
    ("nobody is passed on purpose", "steer.blood", "        if first == near.len { return dir }\n", "        if first == near.len || true { return dir }\n", WALKS, "assert r.there"),
    ("things that are near are not seen", "steer.blood", "        } else { count += 1 }\n", "        } else { count += 0 }\n", HEAD_ON, "closest > 0.75"),
    ("a jump is not told", "steer.blood", "            wish.leave = t.kind\n", "", JUMPS, "assert r.there"),
    # the mesh of a moment
    ("what stands about is not cut out", "moment.blood", "if e.length_squared() < k.radius * k.radius { area[i] = 0; break }", "if e.length_squared() < 0.0 { area[i] = 0; break }", DOORWAY, "with a crate in the near doorway"),
    ("the height of the ground is that of what was there before", "moment.blood", "            m.slots[s].ground = 0\n", "", TOLD, "bytes_of(m) == bytes_of(fresh)"),
    ("to say what there is asks for memory", "moment.blood", "    let (kept, mark) = (0u64, 1u64)\n", "    let (kept, mark) = (0u64, 1u64)\n    let more: Vec<u8> = Vec.with_capacity<u8>(16)\n    more.push(1)\n", TOLD, "heap_budget_exceeded"),
    ("two tiles with one crate over their border are one number, and that is nought", "moment.blood", "    let z = (h * 0xBF58476D1CE4E5B9 + 0x632BE59BD9B4E019) ^ x\n    z = (z ^ (z >> 31)) * 0x9E3779B97F4A7C15\n", "    let z = (h ^ x) * 0x9E3779B97F4A7C15\n", BORDER, "bounds_check in nav:nav.Moment.know"),
    ("a lift is ground at all its places at once", "voxel.blood", "if of.mover != 0 && (at.len == 0 || at[(of.mover - 1).to_u64()] != of.rest) { continue }", "", LIFT, "m.mesh.nearest(top, 0.3, Filter {}).found()"),
    ("one waits under the lift", "rides.blood", "priv const CLEAR: f32 = 0.25\n", "priv const CLEAR: f32 = -0.9\n", WAITS, "while it is up"),
    ("one is sent onto a lift that is not there", "rides.blood", "Plan { next: if here { .Board } else { .Wait }", "Plan { next: if here || true { .Board } else { .Wait }", WAITS, "while it is up"),
    ("it never says that it is there", "steer.blood", "return Wish { there: !way.cut,", "return Wish { there: false,", WALKS, "assert r.there"),
]

planting.main("pkg/nav", "pkg/nav/src/", PLANTS)
