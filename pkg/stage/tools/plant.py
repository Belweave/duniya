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
RAN = "a scene that ran is read as it ran: each shot over its own ticks, also the one that followed somebody"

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
    ("a choice of the game's presses nothing", "hand.blood", "goes_on = true; h.presses = k.bit()", "goes_on = true; h.presses = 0", MENU, "the ticks' buttons are"),
]

planting.main("pkg/stage", "pkg/stage/src/", PLANTS)
