#!/usr/bin/env python3
"""Plant one fault at a time in pkg/stream and show that the named test catches it.

Run from the repository root:  tools/turn.py python3 pkg/stream/tools/plant.py [WORD]
The runner is pkg/cli/tools/planting.py. Exit 1 if a fault survives; the tree is left as it was.
"""
import os, sys

sys.dont_write_bytecode = True
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", "cli", "tools"))
import planting

PAGE = "a page comes back to the byte, and a bit that turned is found"
FILE = "a file says what is in it, the floors lie first and together, and a carrier brings each page"
FAST = "at 160 km/h on a slow disk nothing is late, the budget holds, and what lies behind goes"
SLOW = "a disk that is far too slow leaves places late, says where, and there is still no hole"
STANDS = "one who stands for ten minutes asks for nothing more after the first seconds"
ROOM = "room given out and taken back comes together again, and nobody lies on anybody"
LONG = "six minutes to and fro: the budget holds, places never overlap, and only a turn on the spot is late, by a hair"
BACK = "backwards is as good as forwards"
FAILED = "a page that does not come is asked for again later, and what is there goes on"

SEEN = "what is in the picture and would be missed does not go, though the room is too small for all that is wanted"
SHADE = "what stands beside the picture and throws its shadow into it is wanted, and what throws it elsewhere is not"

TWO = "two files on one road: each thread brings the pages of its own, by their numbers there"
MANY = "an item that is seen in many places is wanted for the one that needs it most, and one that is seen in none is not"

PLANTS = [
    ("what is seen goes for something else", "keeper.blood", "&& !k.is_missed(p) {", "{", "test", SEEN),
    ("what throws a shadow into the picture is not wanted", "keeper.blood", "if it.throws > 0.0 && lit { 4u32 } else { 1 }", "if false { 4u32 } else { 1 }", "test", SHADE),
    ("a page is not held against its name", "pages.blood", "if std.hash.xxh64(out.view_of(), 0) != p.hash {", "if false {", "test", PAGE),
    ("the floors lie among the others", "pages.blood", "        if round == 0 { book.floors = book.pages.len().to_u32() }\n", "        book.floors = book.pages.len().to_u32()\n", "test", FILE),
    ("the budget is what is there and not what is on its way", "keeper.blood", "    let free = k.room.chip - std.num.min(k.room.chip, k.receipt.held)\n", "    let free = k.room.chip\n", "test", FAST),
    ("a picture is laid as many bytes as there are", "keeper.blood", "let to = from + std.num.min(left, whole - from)", "let to = whole", "test", FAST),
    ("a page goes while it is seen", "keeper.blood", "else if k.states[p] is .Leaves && !k.is_drawn(p) {", "else if k.states[p] is .Leaves {", "test", BACK),
    ("nobody looks ahead", "guess.blood", "let (p, on) = w.at(at + (if pace.abs() < 3.0 { 3.0 } else { pace }) * t)", "let (p, on) = w.at(at)", "test", LONG),
    ("late is never said", "keeper.blood", "if is > k.taste.late && k.fine(i, it.count - 1).off < f.off && k.judged() {", "if false {", "test", SLOW),
    ("what is there is asked for again", "keeper.blood", "        if had * k.soon[i] <= k.may {\n", "        if false {\n", "test", FAST),
    ("neighbours that are free stay apart", "plot.blood", "let (joins_last, joins_next) = (i > 0 &&", "let (joins_last, joins_next) = (false && i > 0 &&", "test", ROOM),
    ("small pages lie strewn among large ones", "keeper.blood", "k.list.takes(l.rows, l.rows > k.longest / 4)", "k.list.takes(l.rows, false)", "test", LONG),
    ("a page that failed is asked for at once", "keeper.blood", "const FAILED_FOR: u64 = 300", "const FAILED_FOR: u64 = 0", "test", FAILED),
    ("two files on one road take each other's pages", "road.blood", "if k.wants[at] / FILES != file {", "if false {", "test", TWO),
    ("what is seen in many places is asked in the first alone", "keeper.blood", "{ k.balls[i].len() }", "{ std.num.min(k.balls[i].len(), 1) }", "test", MANY),
]

planting.main("stream", PLANTS)
