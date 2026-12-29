#!/usr/bin/env python3
"""Plant one fault at a time in pkg/net and show that the named test catches it, for the reason named.

Run from the repository root:  python3 pkg/net/tools/plant.py [WORD]
With WORD, only the plants whose name contains it are run. What "caught" means is in pkg/phys/tools/planting.py, which runs them. The last line
is `planted=N caught=N survived=0` when every fault was caught; the tree is left as it was.
"""
import os, sys

sys.dont_write_bytecode = True  # leave no __pycache__ in the tree
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", "phys", "tools"))
import planting

MATCH = "2, 4 and 8 players over a bad line all end in the world of one who had the true inputs from the start"
PARTED = "worlds that are not the same any more are seen by everybody, by the first tick that differs and whose it is"
GUESS = "a guess holds the last input that came, and it goes back only when that was wrong, as far as it must"
WAITS = "it waits when it is as far ahead as it may be, says for whom, and the input given then is not taken"
AGAIN = "what the other has is not sent again, and what was lost is in the next message"
NAMED = "each thing that can be wrong with a message is refused by its name, and nothing of it is kept"
OTHER = "ended in another world than the true one"

# (what the fault is, file, text to find, text to put, the test that must catch it, why it fails)
PLANTS = [
    ("a wrong guess is not noticed", "session.blood",
     "        if r < s.now && s.used[at] != s.came[i] {", "        if r + 1000000 < s.now && s.used[at] != s.came[i] {", MATCH, OTHER),
    ("it goes back one tick too few", "session.blood",
     "        s.go_back(mut w, record, half)?\n", "        s.go_back(mut w, std.num.min(record + 1, to), half)?\n", MATCH, OTHER),
    ("the game's half does not go back", "session.blood",
     "    if half(.Unpack, mut w, mut s.half) != 0 { fail .GameRefused }\n", "", MATCH, OTHER),
    ("a guess is that nobody does anything", "session.blood",
     "    if have == s.start { sim.Input {} } else { s.inputs[s.place(seat, have - 1)].rest() }\n", "    if have >= s.start { sim.Input {} } else { s.inputs[s.place(seat, have - 1)].rest() }\n",
     GUESS, "== Went.Stepped { back: 0 }"),
    ("a guess presses the button again in every tick nobody was heard for", "session.blood",
     "s.inputs[s.place(seat, have - 1)].rest() }", "s.inputs[s.place(seat, have - 1)] }",
     "of a player who was not heard it is guessed that they hold what they held, and not that they press or type it again", "guess(sides[0].session, have) =="),
    ("what happened in a guessed tick is told as it was guessed", "session.blood",
     "    s.events[at].clear()\n", "    if s.wrong is .Some(_) { return s.keep(mut w, half)? }\n    s.events[at].clear()\n",
     MATCH, "was told something else than what happened"),
    ("a final tick is told twice", "session.blood",
     "    s.fresh = s.final + 1\n", "    s.fresh = std.num.max(s.final, s.start + 1)\n", MATCH, "a final tick was told twice, not at all or out of order"),
    ("a tick is final before every input has come", "session.blood",
     "    for p in s.peers { known = std.num.min(known, p.have) }\n", "    for p in s.peers { known = std.num.min(known, p.have + 1) }\n",
     GUESS, "assert sides[0].session.final_tick() == 0"),
    ("the tape of a match has each input a tick late", "session.blood",
     "    let (record, have) = (tick - 1, s.peers[seat.to_u64()].have)\n", "    let (record, have) = (std.num.max(tick, s.start + 2) - 2, s.peers[seat.to_u64()].have)\n",
     MATCH, "wrote another input for tick"),
    ("it runs ahead as far as it likes", "session.blood",
     "    if s.now + 1 > s.peers[slowest].have + s.setup.ahead.to_u64() {\n", "    if s.now > s.peers[slowest].have + s.setup.ahead.to_u64() {\n",
     WAITS, "== Went.Waits { seat: 1, back: 0 }"),
    ("an input given while it waits is taken", "session.blood",
     "        s.count.waited += 1\n", "        s.count.waited += 1\n        s.peers[s.me()].have = s.peers[s.me()].have + 1\n",
     WAITS, "assert sides[1].session.peers[0].have == 4"),
    ("everything is sent again for ever", "session.blood",
     "    p.acked = std.num.max(p.acked, h.have)\n", "", AGAIN, "assert said(sides[0].session, 1)[14] == 0"),
    ("a damaged message is read", "message.blood",
     "    if std.bytes.load_u32_le(data, end) != sum_of(data[..end]) { fail .Damaged }\n", "", NAMED, "Option.Some(Refused.Damaged)"),
    ("a message of another match is taken", "message.blood",
     "    if std.bytes.load_u32_le(data, 4) != key { fail .OtherMatch }\n", "", NAMED, "Option.Some(Refused.OtherMatch)"),
    ("a message for another seat is taken", "message.blood",
     "    if data[9].to_u32() != me { fail .NotForMe }\n", "", NAMED, "Option.Some(Refused.NotForMe)"),
    ("a far future tick is taken", "session.blood",
     "    if h.first + h.inputs > limit || h.hashed + h.hashes > limit { fail .TooFar }\n", "    if h.hashed + h.hashes > limit { fail .TooFar }\n", NAMED, "Option.Some(Refused.TooFar)"),
    ("a player may take back what they said", "session.blood",
     "s.inputs[s.place(h.from, r)] != s.came[i] { fail .Contradicts }\n", "s.inputs[s.place(h.from, r)] != s.came[i] {}\n", NAMED, "Option.Some(Refused.Contradicts)"),
    ("a part of a message is kept before all of it was looked at", "session.blood",
     "    if h.first > p.have { fail .Gap }\n", "    s.peers[h.from].heard = p.heard + 1\n    if h.first > p.have { fail .Gap }\n", NAMED, "assert trace(s) == was"),
    ("worlds that part are not seen", "session.blood",
     "        if here != there &&", "        if here != there && t == 0 &&", PARTED, "did not see that the worlds parted"),
    ("the tick that is named is the last that differs", "session.blood",
     "(s.parted is .Some(old) && t < old.tick)", "(s.parted is .Some(old) && t > old.tick)", PARTED, "names tick"),
    ("a message asks for memory", "message.blood",
     "    inputs.clear()\n    hashes.clear()\n", "    inputs = Vec.with_capacity<sim.Input>(inputs.cap())\n    hashes.clear()\n", "to say and to hear asks for no memory", "heap_budget_exceeded"),
    ("a place that is only wanted parts the players unseen", "session.blood",
     " || !w.places.asked.is_empty() {", " {", "a game that is played together is stopped by name when it asks for what one machine alone can do: a point, to begin again, another place", "readies"),
    ("a line loses nothing", "line.blood",
     "    if l.draw() % 1000 < l.weather.lost.to_u64() {\n", "    if l.draw() % 1000 > 1000 + l.weather.lost.to_u64() {\n", "a line does what its weather says, the same for the same seed", "assert l.sent == 2000 && l.lost > 150"),
    ("our own maths changes, seen by the written hash", "../../sim/src/step.blood",
     "priv const STICK_FULL: f32 = 127.0", "priv const STICK_FULL: f32 = 128.0", MATCH, "assert s.hash == (if is_full() { WHOLE } else { SHORT })[i / 2]"),
]

planting.main("pkg/net", "pkg/net/src/", PLANTS)
