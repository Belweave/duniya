#!/usr/bin/env python3
"""Plant one fault at a time in what pkg/stage does with held cameras and with what stands on the screen, and show that the named test catches it, for the reason named.

Run from the repository root:  python3 pkg/stage/tools/plant.py [WORD]
With WORD, only the plants whose name contains it are run. What "caught" means is in
pkg/phys/tools/planting.py, which runs them. The last line is `planted=N caught=N survived=0` when
every fault was caught; the tree is left as it was.
"""
import os, sys

sys.dont_write_bytecode = True  # leave no __pycache__ in the tree
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", "phys", "tools"))
import planting

WAYS = "a way that kit counts from +z is one that BloodGrip counts from -z, and the horizon leans to the same side"
WHOLE = "a scene of shots begins from what the player sees, cuts where it says, and gives back with no cut; skipped it is the same world"
PLACES = "each shot is where its marks are when the scene has it, its lens with it, and the one who walks behind stays behind"
BACK = "going back into the middle of a shot gives the same picture, also of one who only follows; with nobody holding it it is the bare move"
HAND = "a hand on the view is seen and nothing else: the world, the way of the stick and the aim are those of one without"
COMES = "a hand that comes while one plays comes little by little, and one that nobody asked for has nothing"
MEMORY = "a picture of a shot asks for no memory, nor does one with a hand on it"
WALL = "a wall that is gone through, one that is nearly touched and a man who is run over are named, with the second"
SEEN = "who should be seen is missed when they leave the picture and when something stands before them, and what it is is said"
GLIDE = "a glide of plain looks is read too: one that takes its time has nothing, and one that jerks is a fault with what mends it"
ON = "a loop on somebody, on the player and on a thing is where they are, also when the ears are made while the daemon has the world"
COMES_LATE = "a sound that comes while the game is played: a loop comes in where it would have been, one that is played once is heard if it is hardly late, and not if it is"
MOUSE = "the mouse is taken only in a game that it turns the look of, and let go when that changes"
NAMED = "a lamp that a game speaks of is meant by its name in the light that is drawn, and one that is gone is not dimmed"
GOES_ON = "a world goes on when only what is seen is another, and what is on the chip is put there again"
ITEMS = "what a light has another of is said by name, and nothing is said of what is as it was"
RAN = "a scene that ran is read as it ran: each shot over its own ticks, also the one that followed somebody"
OWN_POST = "a cone with no shadow goes past what it is with, its own post, and what cuts another off is said by name"
FALLS = "a light falls on a piece when it falls on some of it: set in a wall, flat on the ground, a model, only seen, and with the lamp's own post in the way"
IN_HAND = "what is in somebody's hand and has a name is refused, for the game would be told of where it is not; with no name it goes along"
CUT = "one who hunts walks a round past a gap whose bridge does not come: there is no way, and it goes on to the next stop; when the bridge is there it goes over"

TWO = "two sit down at one keyboard by a press of their own half, and each has their own hands from then on"
PADS = "a pad that is pulled out leaves its seat waiting, and finds it again, or another pad does; the keyboard does not take it"
SHUT = "a third finds no free seat, a seat that is freed can be taken again, and while they are shut nobody sits down"
TIMES = "a press between two pictures is in the record once, with the time it came, and a key that is held is pressed once"
TYPED = "letters are one a tick in their order, the keys do nothing meanwhile, and the Enter that ends the word is no press of the game's"
RAY = "a click has the same place of the picture and the same ray in a small window and in a large one, and the ray meets what is seen there"
OLD_HANDS = "a record that names no action is heard as the game's pad, and one in the words of other hands by its names"

OFF = "a prompt keeps off the player while the camera goes all the way round, and never jumps where it is seen"
RIM = "a mark whose place is out of sight stays at the rim, points there, or goes"
SAFE = "corners and shares are those of the safe picture, on every screen, and what is large is kept inside"
ROWS = "rows and columns: what fills takes what is left, a cap is square, and a part that is turned moves nothing beside it"
BEHIND = "a mark over the head of somebody behind is at the foot, and goes along the rim without a leap"
QUIET = "a picture whose words are those of the one before asks for no memory"
MENU = "a game's menu: to go on makes no mark, a choice of the game's is a button in the next tick's record, and leaving ends the loop"

# (what the fault is, file, text to find, text to put, the test that must catch it, why it fails)
PLANTS = [
    ("a pan is taken for a yaw", "shots.blood", "let a = 180.0 - yaw.to_f64() * DEGREES;", "let a = yaw.to_f64() * DEGREES;", WAYS, "sub(look.ahead())"),
    ("the horizon leans to the other side", "draw.blood", "up.scale(c).add(p.look.right().scale(s))", "up.scale(c).sub(p.look.right().scale(s))", WAYS, "0.19"),
    ("a shot stands still between two ticks", "shots.blood", "f.ticks.to_f64() - 1.0 + t.to_f64()", "f.ticks.to_f64()", WHOLE, "its step changes by"),
    ("what is cut to is glided to for a tick", "shots.blood", "else if f.top.part >= 1.0 { 1.0 } else { 0.0 }", "else { 0.0 }", WHOLE, "cuts"),
    ("the lens stays the light's", "shots.blood", "pulled(light, pulled(below, above, x.part), x.eyes)", "light", PLACES, "it is sharp at"),
    ("who follows is not behind them", "held.blood", ".scale(0.0 - g.how.back.to_f64())", ".scale(g.how.back.to_f64())", PLACES, "who follows is at"),
    ("what was carried is not there again after going back", "held.blood", "{ r.kept[tick % BACK].1 } else", "{ Hands3 {} } else", BACK, "after going back it is"),
    ("the player's word is not heard in a shot", "shots.blood", "    if steady > 0.0 { p =", "    if steady > 2.0 { p =", BACK, "with nobody holding it"),
    ("the player's word is not heard while one plays", "held.blood", "(c.share - c.share_was) * t) * (1.0 - r.view.steady)", "(c.share - c.share_was) * t)", HAND, "assert same("),
    ("a hand comes all at once", "held.blood", "|| r.view_before.held is .Some(_) { part } else { 0.0 }", "|| true { part } else { 0.0 }", COMES, "it came with a step"),
    ("a hand is there that nobody asked for", "held.blood", "let wants = r.view.held is .Some(_)", "if r.view.held is .None { r.view.held = .Some(kit.Held {}) }\n    let wants = r.view.held is .Some(_)", COMES, "camera.V3 {}"),
    ("a picture asks for memory", "shots.blood", "    let yaw = mine.pose.look.yaw\n", "    let yaw = mine.pose.look.yaw\n    let more: Vec<f32> = Vec.with_capacity<f32>(4)\n    more.push(yaw)\n", MEMORY, "heap_budget_exceeded"),
    ("a wall that is gone through is only nearly touched", "reader.blood", "return .Some((w.named(called_there(r, m.0)), 0.0))", "return .Some((w.named(called_there(r, m.0)), NEARLY))", WALL, "through `piece-2`"),
    ("somebody is no obstacle", "reader.blood", "        if gap < NEARLY && (best is .None", "        if gap < -9.0 && (best is .None", WALL, "through `player`"),
    ("the edge of the picture is not looked at", "reader.blood", "if x > -1.0 && x < 1.0 && y > -1.0 && y < 1.0 { outside = false }", "outside = false", SEEN, "it leans"),
    ("a wall hides nobody", "reader.blood", "shut == places.len()", "shut > 9", SEEN, "support can"),
    ("the picture's edges do not lean with it", "reader.blood", "let (s, c) = core.maths.sin_cos(p.roll)", "let (s, c) = core.maths.sin_cos(0.0 * p.roll)", SEEN, "it leans"),
    ("a glide is held against no limits", "reader.blood", "bloodgrip.Limits.general()", "bloodgrip.Limits.general().eased(1000.0)", GLIDE, "glide 0.00"),
    ("a shot is read over the ticks of the one before", "reader.blood", "ticks_in(s.acts[i].when) <= at { out", "ticks_in(s.acts[i].when) + 5 <= at { out", RAN, " to "),
    ("a prompt lies where its place is, player or not", "speech.blood", "    if m.off_player is .Some(gap) &&", "    if false && m.off_player is .Some(gap) &&", OFF, "the prompt lies over the player"),
    ("a prompt goes over to the other side at once", "speech.blood", "const OVER_TO: f32 = 0.12", "const OVER_TO: f32 = 0.0001", OFF, "all at once"),
    ("a mark at the rim is where the picture ends", "speech.blood", "let room = if arrow > 0.0 { within.grown(0.0 - arrow, 0.0 - arrow) } else { within }", "let room = text.rect(-900.0, -900.0, 9000.0, 9000.0)", RIM, "leaves the"),
    ("the arrow at the rim is a stroke", "speech.blood", "tail: long * u * 0.72 })", "tail: long * u * 0.1 })", RIM, "the arrow is"),
    ("who is behind and taller than one's eyes is pointed to at the top", "speech.blood", "(x, y - std.f32.min(deep, 0.0) * within.h * 6.0)", "(x, y)", BEHIND, "dots above the foot"),
    ("a phone's notch is not kept clear of", "speech.blood", "w.canvas.safe = safe\n", "w.canvas.safe = text.rect(0.0, 0.0, size.width.to_f32(), size.height.to_f32())\n", SAFE, "dots at the left"),
    ("what stands on the screen is laid out anew in every picture", "speech.blood", "    let lens: Option<gfx.Lens> = if w.sight.camera", "    let more: Vec<f32> = Vec.with_capacity<f32>(4)\n    more.push(1.0)\n    let lens: Option<gfx.Lens> = if w.sight.camera", QUIET, "heap_budget_exceeded"),
    ("a choice of the game's presses nothing", "hand.blood", "{ h.seats.presses = 1u64 << bit }", "{ h.seats.presses = 0 }", MENU, "the ticks' buttons are"),
    ("the press that sits one down acts at once", "seats.blood", "a.seats[i] = Seated { by: .Some(t), kind, look, mute: std.u64.MAX }", "a.seats[i] = Seated { by: .Some(t), kind, look }", TWO, "a[0].pressed == 0"),
    ("the second to come has the first one's seat", "seats.blood", "if a.seats[i].by is .None && free is .None { free = .Some(i) }", "if free is .None { free = .Some(i) }", TWO, "!b[1].away"),
    ("who sits down looks along +z", "seats.blood", "camera.Look { yaw: if i < faces.len() { faces[i] } else { 0.0 } }", "camera.Look {}", TWO, "look_of(1).yaw"),
    ("a pad that comes back has the first seat that waits", "seats.blood", "(!same || s.kind == p.kind)", "true", PADS, "back[0].away"),
    ("a pad that comes back presses what it holds", "seats.blood", "s.lost = false; s.kind = p.kind; s.mute = std.u64.MAX", "s.lost = false; s.kind = p.kind", PADS, "back[1].pressed == 0"),
    ("somebody sits down while the seats are shut", "seats.blood", "    if shut { return waits }\n", "", SHUT, "t.taps(.Up)[0].away"),
    ("a press is said to have come at the end of its tick", "seats.blood", "s.times.push((slot, now - std.num.min((ago * 1.0e9).to_u64(), now)))", "s.times.push((slot, now))", TIMES, "ticks before the end"),
    ("a press is pressed in every tick it is held", "seats.blood", "            r.pressed = s.went\n", "            r.pressed = s.went | s.held\n", TIMES, "b.pressed == 0"),
    ("the keys go on doing their work while one types", "seats.blood", "if closed || ask.letters { .None } else { .Some(frame.input.clone()) }", "if closed { .None } else { .Some(frame.input.clone()) }", TYPED, "first.axes[1] == 0"),
    ("the Enter that ends a word is pressed in the game", "seats.blood", "    if a.silent && !closed && !ask.letters { a.mute() }\n", "", TYPED, "after.pressed == 0"),
    ("letters come all but the first of a picture", "seats.blood", "{ a.letters = a.letters[1..a.letters.len()].to_vec() }", "{ a.letters.clear() }", TYPED, "the letters on the ticks"),
    ("a click's ray goes where the camera looks", "seats.blood", "point_at(x, y, down, down, 0, size,", "point_at(0.5, 0.5, down, down, 0, size,", RAY, "the ray goes by the crate"),
    ("an action of another image's hands is found by its place", "hands.blood", "if kit.slot_among(from, t.name) is .Some((kind, at)) && kind == t.kind {", "if kit.slot_among(to, t.name) is .Some((kind, at)) && kind == t.kind {", OLD_HANDS, "by its names it is"),
    ("a tape of before is heard without its triggers", "hands.blood", "right_trigger: h.right.to_f32() / 255.0", "right_trigger: 0.0", OLD_HANDS, "one.down == 33"),
    ("a loop that comes late begins at its beginning", "own.blood", "        let at = gone.to_u64()\n", "        let at = 0 * gone.to_u64()\n", COMES_LATE, "off one that was there"),
    ("a loop that comes late counts the time it was held for", "heard.blood", "std.num.max(m.now - h.own.held_at, sound.PAUSE_RUNS) - sound.PAUSE_RUNS }", "0 }", COMES_LATE, "held meanwhile"),
    ("a bell that comes far too late is rung", "own.blood", "const STILL: u64 = 9600", "const STILL: u64 = 96000", COMES_LATE, "far too late"),
    ("a game whose hands never look with the mouse takes it", "hand.blood", " && (own || h.bound.by_mouse)", "", MOUSE, "it is taken"),
    ("every game takes the mouse", "hand.blood", "frame.hold_pointer = h.held && turns && !free", "frame.hold_pointer = h.held", MOUSE, "it is taken"),
    ("a loop on somebody who is not there yet is all round", "own.blood", "if at is .None && s.heard is .On { .. } { at = .Some(phys.Vec3 {}) }", "", ON, "it is not at a place"),
    ("a lamp is meant by its place in a list", "took.blood", "if r.meant.is_empty() { return said }", "if true { return said }", NAMED, "r.dims[2]"),
    ("a shader is not seen to be another", "brought.blood", "if s.seen.is_empty() && s.light.shaders.is_empty() && s.screen.mark == 0 { return s.mark() }", "if s.seen.is_empty() { return s.mark() }", GOES_ON, "chip_mark"),
    ("a lamp ends at its own post", "lamps.blood", "{ b => !r.is_with(place, b) }", "{ _b => true }", OWN_POST, "lamp 0 hangs 3.2 m over the ground"),
    ("a light is asked for at a piece's middle only", "../../kit/src/ask.blood", "for i in 0..SPOTS {", "for i in 0..1u32 {", FALLS, "the torch shines on tile"),
    ("a model is asked for by what is over it too", "../../kit/src/ask.blood", "!h.known && up < 0.1", "false", FALLS, "shines on"),
    ("the lamp's own post is in the way of a question", "../../kit/src/ask.blood", "if l.pieces[i].with != lamp { return h }", "if true { return h }", FALLS, "and in-the-bush\n"),
    ("nobody stands in what is only seen", "../../kit/src/do.blood", "if l.pieces[n].kind is .Air {", "if false {", FALLS, "and past-its-post"),
    ("a named thing goes with a hand", "place.blood", "{ if !p.name.is_empty() {\n            return", "{ if false {\n            return", IN_HAND, "a named glass in the hand"),
    ("one waits for a bridge for ever", "../../kit/src/ways.blood", "{ h.trip = .NoWay }", "{ h.trip = .Waits }", CUT, "its stops were [0, 1]"),
    ("what stands still is taken for what comes", "../../kit/src/ways.blood", "const STANDS_STILL: f32 = 0.05", "const STANDS_STILL: f32 = -1.0", CUT, "its stops were [0, 1]"),
    ("a text ends a field where it has a bracket", "took.blood", "else if c == 34 { quoted = true }", "else if c == 1 { quoted = true }", ITEMS, "another code"),
]

planting.main("pkg/stage", "pkg/stage/src/", PLANTS)
