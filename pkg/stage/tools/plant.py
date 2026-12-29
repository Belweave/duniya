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
LIKELY = "all shaders of a place are made while it loads: none in its first frame, and none when what may come to it does"
WORDS = "each word of what is reckoned is one thing of the frame, and with nothing said a frame is as it always was"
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
GONE = "marks that keep off the player may go in any number at once and in any order, and those that stay go on"
RIM = "a mark whose place is out of sight stays at the rim, points there, or goes"
SAFE = "corners and shares are those of the safe picture, on every screen, and what is large is kept inside"
ROWS = "rows and columns: what fills takes what is left, a cap is square, and a part that is turned moves nothing beside it"
BEHIND = "a mark over the head of somebody behind is at the foot, and goes along the rim without a leap"
QUIET = "a picture whose words are those of the one before asks for no memory"
MENU = "a game's menu: to go on makes no mark, a choice of the game's is a button in the next tick's record, and leaving ends the loop"

RESTS = "what rests is among what stands from the first picture on, leaves in the picture in which it moves, and is back when it has rested for a while"
THOUSANDS = "a level of three thousand pieces costs a picture no more looks than one of seven, and a jump of the ticks is seen by all of it"
COARSE = "what is round has coarser meshes for where it is small, and a game says of each thing how coarse, or never"
SEATS_LOOK = "each has the camera of its seat, turned by the hands of that seat, and one with an eye of its own is where it is told"
SLIDES = "a part slides between two ticks with its camera, a new one is simply there, and one that is gone takes nothing with it"
TOLD = "a frame is told each with its part and what it goes without, knows it again in the next picture, and has none without a list"
SCREENS = "a piece shows what a camera sees, a mirror as bright as it is, and with no camera on it it is dark"
SCENE_ALL = "a scene that has the picture has all of it, and what stands in the world stays"
OWN_EYES = "whoever's eyes a picture has is not in that one, and is in all the others"
MARKED = "a mark stands in its own part, at that part's rim and by that part's camera, and one for a pane that is not there is not there"
POINTER = "a pointer's ray is that of the picture it is over, also of one without perspective"
EARS = "each that hears has its ears on its own player's head, or at what it is about, and one that has nobody hears if it is told to"
NOT_TAKEN = "a list with a fault in it is not taken, and what is wrong is said by name"
ALONE = "one of them alone has the whole of a picture, a screen as if one stood before it, and from a place of the asker's own there is one picture with the screens as they were"
SETTLES = "a picture by itself goes on from its first frame in every pane, also in one that has just come"
LESS_OF_IT = "what a pane is told to do without is not made, and only for that pane"
CHANGED = "whoever takes a new image is told which panes are new, gone, elsewhere, seen otherwise or drawn otherwise"
HANDED = "a game hands them over after each tick, and no hash and no tape knows of it"

# (what the fault is, file, text to find, text to put, the test that must catch it, why it fails)
FORMS_CAST = "what a game shows throws its shadow into the faces of a lantern: one that moves has the maps drawn that see it, one that rests lets them rest, and a form that is new after a swap throws one too"
FROM_NOWHERE = "gone back to an earlier tick, or on to a later one, nothing that a game shows slides in: no shown thing, no part of a model, no lamp"
STEPS = "who goes back to a tick is in the step they were in there, with everybody else, and so are those of the ticks after it"
MIDDLE = "a run that is heard from its middle on has the sounds of the whole one, each at its tick and its place, whether it was played to there or gone back to"
NOTHING_BEHIND = "where one begins to listen the camera has nothing behind it, whoever looked before"
KEEPS = "no more is kept of how everybody stood than the daemon can go back, and of another figure nothing"
L_ASKS = "a lamp to all sides throws shadows when it is asked to, as soft as its bulb is large, and one that is not asked throws none"
L_MAPS = "a place has as many maps as its lanterns take beside six for its cones, or as many and as fine as its light says"
L_NAMES = "lamps that have no map are told by name, with how many maps there are and what to do"
L_STORE = "a light that wants another store of maps has it at once, in a window and in the daemon, and one that does not leaves the chip as it is"
L_WITH = "what is with a lantern throws no shadow of it, and one that is shut in by what is not is told, with what shuts it in"
L_MOVES = "a lantern that swings and one that is carried throw shadows from where they are"

NO_BODY = "nobody: no walker is made, stepped, drawn, heard or written down, and the game plays on"
NO_ASKING = "nobody: who asks for the player's body, or lets the view go, is stopped in words that say what to do"
NO_SLIDE = "nobody: the view follows what the game names, smoothly between two ticks, and one hears from where the game says"
NO_SEATS = "nobody but two at the seats: each walks with their own hands, and the player is who sits at the first"
NO_PANES = "nobody: several pictures in one are taken from where the game says, and heard there; one that follows the player is stopped by its name"
PANES_ALONG = "places: several pictures in one come along, each with nothing on its way from the place before, and where nobody is they are of nobody"
NO_WORDS = "nobody: a level that says who starts where, or what they wear, is told to leave one of the two out"

AGAIN = "again: whoever goes back to a lap sees it as it was the first time at that clock, with nothing on its way from where it was, and what the game brings along"
NO_POINT_SAID = "again: a point that is none is said in words that tell what to do, and so is one for which there is no room, no name or no time"
MADE_BESIDE = "places: a window makes the place that is wanted while the one before is played, a picture of it at a time, and has it on the chip in the picture in which somebody comes there"
HEARD_THERE = "places: what is heard is heard in the place where one is: its loops begin, those of the other fade, and a tune that both have goes on"
HEARD_LATE = "places: on a page a sound that comes for a place where nobody is waits until somebody is there"
OTHER_TAPE = "places: a game is of the same places wherever its world is, and a tape of others does not fit"
CAME_LOOKING = "places: the hands look the way that somebody came in, and each seat's own"
FINGER_ON = "places: a finger that is held goes on in an area that the next place has too and in none, and is let go where its area is gone; it is never stuck"
LET_GO = "places: a game that lets go as it arrives has nothing of what was down, finger or key, until it was lifted"
NO_OLD_FINGER = "places: a point keeps no finger: what it remembers is told as lost, and the one that is down now as come new"
RESTS_THERE = "places: what rests on the chip is of its place: down there nothing of the street is told, and what was kicked up there lies where it lay when they come back"
STEP_FINGERS = "fingers with no glass: one goes on from where a step left it, one that a step does not name is lifted, a tap is up again"
DOWN = "places: whoever goes down has the cellar about them: its things, its lamps, nobody else, and nothing of the picture on its way from the street"
TOP = "the area on top has the finger, a finger stays with the area it came down in, and a tap is short and in one place"
KEYS_OF = "a finger that goes on over the keys of a piano presses each, also those it crossed between two pictures; one that lets go does not"
AWAY = "a finger that is taken away is gone at once, and one that is lifted is up for a tick first"
NEVER = "a game that never asks how the device is held gets nothing of it, and one that asks has it as axes and a knock as a button"
CLOSED = "what was down when the menu closed is nobody's until it is lifted"
A_PHONE = "a phone is played with fingers before anything was touched, and again when its pad is gone; the glass of a laptop is once it was touched"
MADE_UP = "fingers with no glass: one goes on from where a step left it, one that a step does not name is lifted, a tap is up again"
ROOM = "a look says what is too small, what runs into another and what lies under the notch, and not what is meant"
SPREAD = "with several fingers in an area it is held while any is there, each presses it again, and the first of them says how far"

PLANTS = [
    ("what stirred in a tick is not said", "run.blood", "        r.stirred.push(i.to_u32())\n", "", THOUSANDS, "is told at"),
    ("a picture after three ticks looks only at what stirred in the last", "lit.blood", "if new != 1 || cut {", "if new > 9 || cut {", THOUSANDS, "is told at"),
    ("every piece is looked at for every picture", "lit.blood", "if lamp is .Some(_) || !s.rests(i) { s.props.push(one) }", "s.props.push(one)", RESTS, "props"),
    ("what moves stays among what stands", "lit.blood", "if s.rested[i] < RESTS_AFTER { s.rested[i] += 1 } } else { s.rested[i] = 0 }", "if s.rested[i] < RESTS_AFTER { s.rested[i] += 1 } }", RESTS, "among what stands"),
    ("a level asks for no room for its coarser meshes", "lit.blood", "for x in mut s.solids { x.coarsen() }", "", COARSE, ""),
    ("what a game says of a piece's coarseness is not heard", "lit.blood", "{ p.coarse } else { 1.0 })\n        if lamp", "{ 1.0 } else { 1.0 })\n        if lamp", COARSE, "all[5].coarse == 0.0"),
    ("fingers: the area beneath has the finger", "touches.blood", "let i = all.len() - 1 - k; if", "let i = k; if", TOP, ""),
    ("fingers: a long touch is a tap", "touches.blood", "<= l.tap_within && k.far", "<= 100.0 * l.tap_within && k.far", TOP, ""),
    ("fingers: a key that is crossed between two pictures is silent", "touches.blood", "const AREA_STEP: f32 = 2.0", "const AREA_STEP: f32 = 2000.0", KEYS_OF, ""),
    ("fingers: one that the phone took away was lifted", "touches.blood", "    k.lost = lost\n", "    k.lost = false\n", AWAY, ""),
    ("fingers: how it is held is told to who never asked", "hand.blood", "let tells = frame.wants_motion && m.is", "let tells = m.is", NEVER, ""),
    ("fingers: what closed the menu goes on in the game", "touches.blood", "{ for k in mut t.tracks { k.whose = .Nobody; k.roams = false } }", "{ let _ = t.tracks.len() }", CLOSED, ""),
    ("fingers: a phone begins with a keyboard", "hand.blood", "if frame.by_fingers { kit.InHand.Fingers } else { kit.InHand.Keys }", "if false && frame.by_fingers { kit.InHand.Fingers } else { kit.InHand.Keys }", A_PHONE, "is right"),
    ("fingers: the last of them says how far", "touches.blood", "        if t.areas[i].held { continue }\n", "", SPREAD, ""),
    ("fingers: every step has new ones", "tips.blood", "if same is .None && !f.ended", "if false && same is .None && !f.ended", MADE_UP, "is right"),
    ("fingers: two areas that run into each other are no matter", "tips.blood", "else if part > 0.1 && !within", "else if part > 9.0 && !within", ROOM, "it says"),
    ("fingers: what is meant is told off all the same", "tips.blood", "        if a.meant { continue }\n", "", ROOM, "it says"),
    ("panes: every seat looks where the first does", "panes.blood", "if p.seat is .Some(s) { r.look_of(s) } else { look }", "look", SEATS_LOOK, "panes_tests.blood"),
    ("panes: all are behind the first walker", "panes.blood", "        it.whose = whose\n", "        it.whose = .Some(0)\n", SEATS_LOOK, "the second is seen from"),
    ("panes: a part leaps from tick to tick", "panes.blood", "{ r.panes_before[k] } else { p }", "{ p } else { p }", SLIDES, "r.split[0].at =="),
    ("panes: another shot is glided to", "panes.blood", "b.shot == e.shot && r.hurried == 0 { b }", "r.hurried == 0 { b }", SLIDES, "60.0"),
    ("panes: a camera's past is that of its place in the list", "panes.blood", "{ if k == key { was = .Some(c) } }", "{ if was is .None { was = .Some(c) } }", TOLD, "camera_before"),
    ("panes: what a pane goes without is drawn", "panes.blood", "    v.parts = parts_without(all, lacks, flat)\n", "    v.parts = parts_without(all, [], flat)\n", TOLD, "!q.fog"),
    ("panes: a screen keeps its last picture", "panes.blood", "fn Stage.dark_screens(mut s: Stage, mut f: gfx.Frame) {\n", "fn Stage.dark_screens(mut s: Stage, mut f: gfx.Frame) {\n    if true { s.eyes.clear(); return }\n", SCREENS, "brightest_of(dark"),
    ("panes: a mirror is not turned about", "panes.blood", "if x.mirrors { .Turned } else { .Seen }", "if false { .Turned } else { .Seen }", SCREENS, "is .Turned"),
    ("panes: a scene is one picture beside others", "panes.blood", "        if scene && p.on.is_empty() { continue }\n", "", SCENE_ALL, "r.split.len() == 2"),
    ("panes: whoever's eyes one has is nowhere", "panes.blood", "{ out = out | gfx.View.bit(n) } }\n", "{ out = 255 } }\n", OWN_EYES, "and not in"),
    ("panes: a mark is laid out in the first of them", "speech.blood", "{ at = seats[k]; there = true }", "{ at = seats[0]; there = true }", MARKED, "of right is at"),
    ("panes: a click goes through the first lens", "panes.blood", "    let i = r.split_at(x, y) ?? 0\n", "    let i: u64 = 0\n", POINTER, "behind the camera of right"),
    ("panes: the rays of a flat one begin at its far eye", "seats.blood", "if lens.near > 1.0 { lens.eye.add(way.scale(lens.near)) } else { lens.eye }", "lens.eye", POINTER, "in map"),
    ("panes: one pair of ears for all", "heard.blood", "} else { m.others.push(sound.Listener { head: m.listener.head, ..e }) }", "}", EARS, "listen and not"),
    ("panes: whoever drives hears on foot", "panes.blood", "{ .Some(k3c(way_between(all[i].view_before.about ?? b, b, t))) } else { .None }", "{ .None } else { .None }", EARS, "they listen at"),
    ("panes: the first who walks is taken for the player where nobody is", "panes.blood", "    let sits = r.room.players() == .Some(i)\n", "    let sits = i == 0\n", NO_PANES, "r.left_in(0"),
    ("panes: a view that says where it hears from is not asked in a pane", "panes.blood", "} else if all[i].view.hears is .Some(h) {", "} else if all[i].view.hears is .Some(h) && all[i].name.is_empty() {", NO_PANES, "at the heights"),
    ("panes: one that follows nobody is let through", "eyes.blood", "if p.eye is .None && r.eyed[i].whose is .None && follows_none(", "if p.name.is_empty() && follows_none(", NO_PANES, "it says:"),
    ("panes: a picture of the place before glides into this one", "panes.blood", "r.eyed[i].put = true; r.eyed[i].fresh = true; r.eyed[i].hand", "r.eyed[i].put = true; r.eyed[i].hand", PANES_ALONG, "split[1].seen.jumped"),
    ("panes: a list with a fault is taken", "panes.blood", "if r.panes_wrong.is_empty() { move said }", "if true { move said }", NOT_TAKEN, "does not say"),
    ("panes: one alone keeps its part of the picture", "panes.blood", "    it.at = [0.0, 0.0, 1.0, 1.0]\n", "", ALONE, "r.split[0].at =="),
    ("panes: from elsewhere there are no screens", "panes.blood", "    r.split.push(Split { seen })\n    for x in move rest { r.split.push(x) }\n", "    r.split.push(Split { seen })\n", ALONE, "r.split[0].seen == right"),
    ("panes: a pane that has just come never settles", "filming.blood", "    then.goes_on()\n", "    then.cut = false\n", SETTLES, "begins anew"),
    ("panes: a drawing is lit all the same", "panes.blood", "{ v.lit = .Some(.Nothing); v.finer", "{ v.finer", LESS_OF_IT, "f.views[1].lit =="),
    ("panes: that one is gone is not told", "panes.blood", "if !there { out.push(", "if false { out.push(", CHANGED, "is gone"),
    ("panes: they are not asked for when another holds the world", "asks.blood", "    r.takes_panes(move panes, seats_of(w))\n", "    let _ = panes.len()\n", HANDED, "p.r.panes == held"),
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
    ("what goes from the screen is counted by a list that gets shorter", "speech.blood", "    while n > 0 { n -= 1; if !w.sides[n].used {", "    for i in 0..n { n = w.sides.len() - 1 - i; if !w.sides[n].used {", GONE, "integer_overflow in stage:stage.Speech.put"),
    ("what is gone from the screen is remembered for ever", "speech.blood", "    while n > 0 { n -= 1; if !w.sides[n].used {", "    while n > 0 { n -= 1; if false {", GONE, "is kept"),
    ("a prompt goes over to the other side at once", "speech.blood", "const OVER_TO: f32 = 0.12", "const OVER_TO: f32 = 0.0001", OFF, "all at once"),
    ("a mark at the rim is where the picture ends", "speech.blood", "let room = if arrow > 0.0 { within.grown(0.0 - arrow, 0.0 - arrow) } else { within }", "let room = text.rect(-900.0, -900.0, 9000.0, 9000.0)", RIM, "leaves the"),
    ("the arrow at the rim is a stroke", "speech.blood", "tail: long * u * 0.72 })", "tail: long * u * 0.1 })", RIM, "the arrow is"),
    ("who is behind and taller than one's eyes is pointed to at the top", "speech.blood", "(x, y - std.f32.min(deep, 0.0) * within.h * 6.0)", "(x, y)", BEHIND, "dots above the foot"),
    ("a phone's notch is not kept clear of", "speech.blood", "w.canvas.safe = safe\n", "w.canvas.safe = text.rect(0.0, 0.0, size.width.to_f32(), size.height.to_f32())\n", SAFE, "dots at the left"),
    ("what stands on the screen is laid out anew in every picture", "speech.blood", "    let all = text.rect(0.0, 0.0, wide, high)\n", "    let more: Vec<f32> = Vec.with_capacity<f32>(4)\n    more.push(1.0)\n    let all = text.rect(0.0, 0.0, wide, high)\n", QUIET, "heap_budget_exceeded"),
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
    ("a shader is not seen to be another", "brought.blood", "if s.seen.is_empty() && s.light.shaders.is_empty() && s.screen.mark == 0 && s.level.forms.is_empty() && usual { return s.own_place_mark() }", "if s.seen.is_empty() { return s.own_place_mark() }", GOES_ON, "chip_mark"),
    ("a lamp ends at its own post", "lamps.blood", "{ b => !r.is_with(place, b) }", "{ _b => true }", OWN_POST, "lamp 0 hangs 3.2 m over the ground"),
    ("a light is asked for at a piece's middle only", "../../kit/src/ask.blood", "for i in 0..SPOTS {", "for i in 0..1u32 {", FALLS, "the torch shines on tile"),
    ("a model is asked for by what is over it too", "../../kit/src/ask.blood", "!h.known && up < 0.1", "false", FALLS, "shines on"),
    ("the lamp's own post is in the way of a question", "../../kit/src/ask.blood", "if l.pieces[i].with != lamp { return h }", "if true { return h }", FALLS, "and in-the-bush\n"),
    ("nobody stands in what is only seen", "../../kit/src/do.blood", "if l.pieces[n].kind is .Air {", "if false {", FALLS, "and past-its-post"),
    ("a named thing goes with a hand", "place.blood", "{ if !p.name.is_empty() {\n            return", "{ if false {\n            return", IN_HAND, "a named glass in the hand"),
    ("one waits for a bridge for ever", "../../kit/src/ways.blood", "{ h.trip = .NoWay }", "{ h.trip = .Waits }", CUT, "its stops were [0, 1]"),
    ("what stands still is taken for what comes", "../../kit/src/ways.blood", "const STANDS_STILL: f32 = 0.05", "const STANDS_STILL: f32 = -1.0", CUT, "its stops were [0, 1]"),
    ("what a place can turn into is not said while it loads", "likely.blood", "    for t in light.turns { moods.push(t.mood) }\n", "", LIKELY, "pipelines, and there were"),
    ("a word of what is reckoned changes two things", "likely.blood", "occlusion: f.corners", "occlusion: f.corners && f.touching", WORDS, "changes 2 things"),
    ("a swap says that something is finer and not what", "took.blood", "`fine.$x` is ${as_written(field_of(b, x))}, and was ${as_written(field_of(a, x))}", "another `fine`", ITEMS, "fine.corners"),
    ("a text ends a field where it has a bracket", "took.blood", "else if c == 34 { quoted = true }", "else if c == 1 { quoted = true }", ITEMS, "another code"),
    ("a lantern's word is not heard", "place.blood", "round_shadow: p.round_shadow,", "", L_ASKS, "f.lamps[1].shadow is .Wanted(1)"),
    ("every bulb is as large as another", "place.blood", ", bulb: p.bulb\n", "\n", L_ASKS, "f.lamps[2].source == 0.3"),
    ("a lantern asks for no more maps than a cone", "../../kit/src/lanterns.blood", "if p.round_shadow { n += 6 }", "if p.round_shadow { n += 1 }", L_MAPS, "two lanterns have"),
    ("how fine a light's maps are is not heard", "lit.blood", "shadow_dots: s.map_dots, large_dots", "large_dots", L_MAPS, "said.shadow_dots == 512"),
    ("a lamp with no map is told by its number", "bears.blood", "let i = id.to_u64() - 1", "let i = id.to_u64() + 1000", L_NAMES, "what is said is"),
    ("another store of maps waits for the next beginning", "lit.blood", "    if anew || had != (s.maps, s.map_dots) { s.put()? }\n", "    if anew { s.put()? }\n", L_STORE, "are asked for"),
    ("the meshes of a form that is new after a swap stay off the chip", "lit.blood", "    if anew || had != (s.maps, s.map_dots) { s.put()? }\n", "    if had != (s.maps, s.map_dots) { s.put()? }\n", FORMS_CAST, ""),
    ("what a game shows throws no shadow", "forth.blood", "casts: m.clear == 0.0, coarse: p.coarse }) }", "casts: false, coarse: p.coarse }) }", FORMS_CAST, "it moved a hand's breadth"),
    ("the parts of a model slide in after a rewind", "steps.blood", "    r.parts.before = r.parts.now.clone()\n", "", FROM_NOWHERE, "on their way from another time"),
    ("what a game shows slides in from the tick before, though that was in another time", "steps.blood", "    r.forth.comes_from_nowhere()\n", "", FROM_NOWHERE, "on their way from another time"),
    ("a lamp comes on or goes out after a rewind", "steps.blood", "    r.dims_before = r.dims.clone()\n", "", FROM_NOWHERE, "on their way from another time"),
    ("the daemon does not see that a store of maps is another", "brought.blood", "let usual = maps == SHADOWS &&", "let usual = true || maps == SHADOWS &&", GOES_ON, "more.chip_mark()"),
    ("a lantern is shut in by what is with it", "shut_in.blood", "if !t.casts ||", "if", L_WITH, "what is shut in is said as"),
    ("a lantern is never shut in", "shut_in.blood", "const SHUT: f32 = 0.5", "const SHUT: f32 = 1.5", L_WITH, "what is shut in is said as"),
    ("who goes back begins their step anew", "steps.blood", "for s in r.stood { if s.tick == tick {", "for s in r.stood { if false {", STEPS, "somebody stands otherwise"),
    ("only the player is in the step they were in", "steps.blood", "        r.others[i].figure = move figure\n", "        let _ = move figure\n", STEPS, "somebody stands otherwise"),
    ("the legs are not where they were", "steps.blood", "m.legs = p.legs; ", "", STEPS, "somebody stands otherwise"),
    ("how one stood in another future is believed", "steps.blood", "r.stood[r.stood.len() - 1].tick >= tick", "r.stood[r.stood.len() - 1].tick > tick + 100000", STEPS, "joints(r) == other"),
    ("a world that is put aside forgets how everybody stood", "steps.blood", "for s in r.aside { if s.tick == tick {", "for s in r.aside { if false {", STEPS, "joints(r) == there"),
    ("how everybody stood is kept without end", "steps.blood", "if r.stood.len() >= STOOD_KEEP {", "if false {", KEEPS, "r.stood.len() == STOOD_KEEP"),
    ("a hidden body waits where nobody is", "place.blood", "    r.walks = l.who is .Walks\n", "    r.walks = true\n", NO_BODY, "returned error stage.NoPlace"),
    ("who asks for the player where nobody is gets a silent nothing", "../../kit/src/do.blood", "{ api.World.no_action(api.name_of(asks), api.NOBODY_HERE) }", "{}", NO_ASKING, "1: it went on"),
    ("a view that is about nobody is not told", "run.blood", "        if r.blind() is .Some(why) { fail Stopped", "        if false && r.blind() is .Some(why) { fail Stopped", NO_ASKING, "2: it went on"),
    ("what the view is about jumps from tick to tick", "run.blood", "r.before.walker = about_of(r.view_before) }", "r.before.walker = about_of(r.view) }", NO_SLIDE, "was.y > now.y"),
    ("the ears are where the picture is taken, whatever the game says", "heard.blood", "k3c(way_between(r.view_before.hears ?? p, p, l.t))", "l.seen.pose.eye", NO_SLIDE, "q.r.ears("),
    ("those of a level with nobody else in it are counted from one", "../../kit/src/level.blood", "{ if l.who is .Walks { 1 } else { 0 } }", "{ 1 }", NO_SEATS, "kit.walker("),
    ("a place to start for nobody is swallowed", "../../kit/src/level.blood", "if l.who is .Nobody && l.start != (V3 {})", "if false && l.start != (V3 {})", NO_WORDS, "leave `start` out"),
    ("everybody stands still where one begins to listen", "listen.blood", "r.cam = camera.Follow {}; r.handing = camera.Handing {} }", "r.settle(); r.cam = camera.Follow {}; r.handing = camera.Handing {} }", MIDDLE, "and in the whole at"),
    ("a foot that is in the air where one begins to listen comes down unheard", "heard.blood", "    if r.figure is .Some(f) { h.up = f.legs.up }\n", "", MIDDLE, "and in the whole at"),
    ("how long a foot has been up is not gone back to", "steps.blood", "m.legs = p.legs; ", "let up = m.legs.up; m.legs = p.legs; m.legs.up = up; ", MIDDLE, "gone back to there and heard"),
    ("somebody else's foot in the air is not known of", "steps.blood", "        r.others[i].legs = legs\n", "        let up = r.others[i].legs.up\n        r.others[i].legs = legs\n        r.others[i].legs.up = up\n", MIDDLE, "gone back to there and heard"),
    ("one listens with the camera of before", "listen.blood", "    if e.at.is_empty() { r.cam = camera.Follow {}; r.handing = camera.Handing {} }\n", "", NOTHING_BEHIND, "a.cam.at == b.cam.at"),
    ("where one was is on the way to where one begins again", "run.blood", "    if r.room.world.frame.again { r.begins_again(); return }\n", "", AGAIN, ""),
    ("what is shown comes from where it was", "steps.blood", "    r.leapt = r.room.players() is .Some(_)\n    r.comes_from_nowhere()\n", "    r.leapt = r.room.players() is .Some(_)\n", AGAIN, "the ring is at"),
    ("the camera runs back to where one begins again", "steps.blood", "    r.anew = true\n", "", AGAIN, "the camera ran back"),
    ("one picture of an empty place", "run.blood", " || r.anew && (r.room.world.clock() == 0 || r.room.world.just_came()) }", " }", AGAIN, "p.r.hurries()"),
    ("a fire burns by the tape's clock", "run.blood", "((r.room.world.clock() % 36000)", "((r.room.world.tick % 36000)", AGAIN, ""),
    ("a level's own beginning is not kept", "place.blood", "try room.world.begins_here()", ".Some(())", AGAIN, ""),
    ("the game brings nothing along", "../../kit/src/again.blood", "{ mut now => brings(was, mut now); true }", "{ mut now => true }", AGAIN, ""),
    ("a long name is cut short unsaid", "../../kit/src/again.blood", "    if point.len() > NAME_MOST {", "    if false {", NO_POINT_SAID, "3: "),
    ("another deal at any time is swallowed", "../../kit/src/again.blood", "if !api.World.anew(what, number) {", "if false && !api.World.anew(what, number) {", NO_POINT_SAID, "5: "),
    ("a point that is not there is an action to the one who reads", "eyes.blood", "    if as_ >= api.NO_SUCH_POINT && as_ <= api.ONLY_AS_IT_BEGINS { return no_point_why(name, as_) }\n", "", NO_POINT_SAID, "1: "),
    ("where nobody plays the first of the people is counted as if one did", "../../kit/src/places.blood", "{ i.to_u32() + l.first() }", "{ i.to_u32() + 1 }", "nobody plays anybody, and somebody of the level goes where the game sends them", ""),
    ("a place is come to and the chip has the one before", "goods.blood", "    g.lit.put()?\n", "", MADE_BESIDE, ""),
    ("what the game let go of is kept by the window", "goods.blood", "        g.lets_go(r)\n", "", MADE_BESIDE, ""),
    ("what was made in the old light is taken for the new", "goods.blood", "{ g.kept.clear(); g.making.clear() }", "{}", MADE_BESIDE, ""),
    ("a picture is held for as bright as the one before it", "goods.blood", "means_of(g.making[k].painted, had_painted)", "means_of(g.making[k].painted, 0)", MADE_BESIDE, ""),
    ("a picture is short of rows when it is made by steps", "surfaces.blood", "PICTURE_DOTS / (BANDS.to_u32() - 1)", "PICTURE_DOTS / BANDS.to_u32()", MADE_BESIDE, ""),
    ("a tune of both places begins anew", "heard.blood", "if was.says[i].heard is .Everywhere && room.sounds", "if false && room.sounds", HEARD_THERE, ""),
    ("the wind of the street blows in the cellar", "heard.blood", "} else { m.stop(was.loops[i], CHANGE) }", "}", HEARD_THERE, "and the wind: true"),
    ("whoever comes back has the sounds a second time", "heard.blood", "{ h.own.sounds = k.1.sounds.clone() }", "{}", HEARD_THERE, ""),
    ("a sound that comes for another place is played where one is", "own.blood", "if !a.on || c.waits[k].0 != a.heard.of { continue }", "if !a.on { continue }", HEARD_LATE, ""),
    ("a tape fits a game with other places", "places.blood", "    if r.away.is_empty() { return one }\n", "    return one\n", OTHER_TAPE, ""),
    ("whoever comes in looks the way they went out", "places.blood", "    if !w.just_came() { return .None }\n    match w.walker_in", "    if true { return .None }\n    match w.walker_in", CAME_LOOKING, ""),
    ("the lamps of the street are dimmed in the cellar by its numbers", "places.blood", "    if !w.just_came() { return said }\n", "    if true { return said }\n", DOWN, ""),
    ("a place that was made beside another has fewer coarser meshes", "goods.blood", "        while more && std.sys.Clock.now() - began < COARSER_NS {", "        more = false\n        while more && std.sys.Clock.now() - began < COARSER_NS {", MADE_BESIDE, "other coarser ones"),
    ("fingers: the areas of the place before stay on the glass", "speech.blood", "    std.mem.swap(mut h.touches.laid, mut w.areas)\n", "    if h.touches.laid.is_empty() { std.mem.swap(mut h.touches.laid, mut w.areas) }\n", FINGER_ON, "in the cellar"),
    ("fingers: every change of place lets go", "hand.blood", "if r.say.let_go == .Some(true) { h.lets_go(mut frame) }", "if r.room.world.just_came() { h.lets_go(mut frame) }", FINGER_ON, "in the cellar"),
    ("fingers: one whose area is gone is the game's", "touches.blood", "let .Some(a) = at else { k.whose = .Nobody; continue }", "let .Some(a) = at else { k.whose = .Game; continue }", FINGER_ON, ""),
    ("fingers: a game that lets go is not heard", "hand.blood", "if r.say.let_go == .Some(true) { h.lets_go(mut frame) }", "", LET_GO, "after they arrived"),
    ("fingers: a key goes on when a game lets go", "hand.blood", "h.mute = std.u16.MAX; h.seats.mute(); h.touches.mute(); frame.input.settle() }", "h.mute = std.u16.MAX; h.touches.mute(); frame.input.settle() }", LET_GO, "after they arrived"),
    ("fingers: what a game says as it arrives lasts for ever", "../../kit/src/say.blood", "    s.let_go = .None\n", "", LET_GO, "a.p.visit().soft && a.p.visit().fast"),
    ("fingers: those of a step do not hear that the game lets go", "tips.blood", "    if r.say.let_go == .Some(true) { t.touches.mute(); t.seats.mute() }\n", "", STEP_FINGERS, "let_go"),
    ("fingers: a point's finger goes on as the one that is down", "../../kit/src/touch.blood", "let gap = now > f.read + 1 || now < f.read", "let gap = false", NO_OLD_FINGER, "after the point"),
    ("fingers: a game is told its own clock for the tape's", "../../play/src/places.blood", "now: s.world[0].tick }", "now: s.world[0].clock() }", NO_OLD_FINGER, "after the point"),
    ("fingers: one that a point remembers was lifted and tapped", "../../kit/src/touch.blood", "f.all[i].lost = gap || !p.there", "f.all[i].lost = !p.there", NO_OLD_FINGER, "after the point"),
    ("chip: in a place that is come to only what moves is looked at", "lit.blood", "    if new != 1 || cut {\n", "    if false {\n", RESTS_THERE, ""),
]

planting.main("pkg/stage", "pkg/stage/src/", PLANTS)
