#!/usr/bin/env python3
"""Plant one fault at a time in what a new game stands on (pkg/kit, the parts of pkg/stage that make a place of it, and `duniya new`), and show that
the named test catches it. Only for what matters: a level that is none, a world that a light changes, a start in a wall, a picture from where the
player is not, a lamp that is not turned down, feet that slide, a hash that forgets a field, a file written over, a path cut in two.

Run from the repository root:  python3 pkg/kit/tools/plant.py [--trial] [WORD]
With WORD, only the plants whose name contains it. With --trial, those that only the built program shows (pkg/kit/tools/try.sh): two minutes or three
each, for each is a build. A plant is caught only if the test it names failed. Exit 1 if one survives. Each file is put back whatever happens."""
import os, subprocess, sys

ENV = dict(os.environ, BLOOD_NO_VERDICT_CACHE="1")
K, S, C, D, P = "pkg/kit/src/", "pkg/stage/src/", "pkg/cli/src/", "pkg/daemon/src/", "pkg/play/src/"
NONE = "a level that nobody could stand in is refused, and the words name the piece"
WORLD = "a level becomes a world: the same twice, each piece where it was said, and a start inside a wall is refused"
STREAMED_SAME = "the same tick gives the same frame, whatever was looked at before"
STREAMED_WHOLE = "with all of it in memory a picture after a cut is whole at once, and every frame brings what it names"
FRAME = "the deferred frame takes a place whole: every form, every pattern, rain, and a lamp the game turned down"
LINE = "a line stands for its seconds and a prompt for its tick, and a lamp is dimmed by its name"
FEET = "the figure that is made walks and runs: a step for each foot in turn, soles on the ground, and nothing slides far"
THERE = "one who was put elsewhere between two ticks is seen there, and the camera with them"
SHAPES = "every shape lies about its middle, its half size is round it, and what makes no shape is refused in words that name it"
BEGUN = "an effect and a change are begun by their names as a lamp is dimmed by its own, and no two have one name"
FORTY = "forty bowls cost one mesh and one material, and a street of every shape is drawn whole"
WHOLE = "a stuff is on the whole the colour it was given, whatever its pattern is"
SWINGS = "a lantern swings with its lamp and glows with it, about the end of its wire, and the same tick has it in the same place"
WAITS = "dust waits until the game says so, a change comes as far as it is said, and neither touches the world"
MET = "one bumps into a pipe, a bowl and a mesh, and into no cloth, lantern or cable"
ODDS = "a piece with a lamp that is not there, and more pictures than there is room for, are refused in words"
BEARS = "what a frame cannot bear is said in words, each with what to do, and a frame that is well says nothing"
WORDS = "the kit's words are read from its sources: what is for others, with what it says and every field of one asked for"
COST = "a film says what a frame costs, and what to do when it is too much"
STEADY = "a steady frame of a street with rain, steam and a swinging lamp asks for memory a fixed few times"
OVER = "nothing is written over, and nothing into the engine's own folder"
FILES = "a new game has its files filled in, a script that finds the engine whatever its path, and tools for an agent"
ROOFS = "what is large, still and over one's head is a roof; the ground, a crate, a beam, a gate and a table are none"
MOST = "of more roofs than a frame has room for the largest stay, in their order"
LIES = "an awning of cloth and a leaning sheet are roofs as they lie"
MODELS = "models of a level stand in its world: for good, loose with the weight that was said, sent by the game, or only seen"
NAMED = "a place is named by its models' bytes too, so that a changed file is another place and a tape refuses it"
SAID_SO = "what is wrong with a level's model is said with the piece, the file and what to write in the level"
A_MODEL = "a model is a piece as others are, and one that cannot be is refused in words that say what to write"
B = S + "brought.blood"
WAY = "somebody finds the way round a crate and a pillar, through a gate once it is up, and onto a lawn once it is open"
KNOWS = "somebody knows a model that stands, one that is loose and a gate that is one, and what knocks is told"
LAWN = "nobody but the player walks on ground that is closed"
GUARD = "a guard goes his round, sees the player in the open and not through the wall, runs them down, and it can all be taken back"
LURED = "a noise lures a guard from his round, and he goes back to it"
N, M = "pkg/nav/src/", "pkg/mind/src/"
CORRIDOR = "a way once lost: two meet in a long corridor with room for one, and with a niche"
FITS = "a way once lost: a doorway that one just fits through, wherever the voxels fall"
SLIT = "a way once lost: through a slit that is narrower than it was thought by a hair, and is given up"
EDGE = "a way once lost: along the edge of ground that is closed, and never over it"
TRIED = "the trial of ways"
LIFTED = "somebody waits for a lift, rides it up, gets off, and comes down with it again"
NO_LIFT = "where the lift does not come they wait beside where it would, say for what, and nobody goes under it"
BARGE = "a barge is a way across when the water has lifted it"
LEAPS = "who may leap takes a run at a gap, from wherever they come, and lands; who may not says that there is no way"
CAT = "a cat keeps its distance from one who walks, comes to one who stands still, and flees from a noise"
STATUE = "a statue comes while nobody looks, and stands in the very tick somebody does"
DRAWN = "everybody is drawn in their own colours, steps like the player, and is not smeared when they are put elsewhere"
FREE = "six who hunt at once ask for no memory once they run, and the time of a tick is said"
INSIDE = "a scene that begins inside a shot shows it from there, watched and from the first picture"
FILM = "a scene has the first picture, glides, walks somebody, gives all back with no cut, and skipped it ends in the same world"
LAMP = "a lamp goes with whoever carries it, a beacon turns, and neither is known to the world"
FILE = "sounds of one's own are read when the level is made: one that is missing or broken is refused by its name"
LOOP = "a loop is heard from the first tick, the game turns it down, one that is played is told by its name, and speech lowers what is all round"
FACE = "each water has the look it was given, and one that was given none is clear"
UNSAID = "a lamp that waits is dark from the first picture on, until the game says how bright it is"
GLASS = "a cone goes out through the glass it is in, and ends at the wall behind that"
ROUND = "a thing is turned about a line that lies level, round a hub that is not its middle"
STOPS = "a guard goes past one stop of his round and stays at another, each as long as it was given"
PRESS = "a step presses a button for one tick, holds another for all, and lets go first of what is down still"
ASKS = "a game that asks nothing of the hands has no word of them in its state"
CLEARS = "a folder of the engine's own work is taken away whole, and nothing else can be"
BALL = "the player is a ball: where it is they are, they stand in nothing's way, a wall is felt, a plate knows it, and put elsewhere it is there at rest"
RIM = "what is round and wide is met where it is seen, all round its rim"
NOTHING = "an answer that came to nothing is no refusal, and says so in its first line, in its JSON and after the way there and back"
TEXT = "what somebody remembers goes over as text to another state, and a game with nobody has no text of them"
KNEE = "no knee comes through a coat, a jacket or a skirt: at no phase of a walk or a run, on no stairs, in no crouch"
CUT = "on one who stands a coat hangs as it was cut, with no shelf at the hips, and at a run it is behind them"
OWN = "each is drawn in their own clothes, all that one wears hangs on their own joints, and the chip takes it"
DRESSED = "a level that says nothing of its player has them in what is worn at night, and one that says something in that"
SEWN = "whatever one can wear is sewn in its colour, faces outwards, goes with bones that are there, and is not too dear"
TICK = "the same tick hangs the same, whoever looked before, and what is worn is not known to the world or to the figure"
LAST = "somebody wears what was said last, and what nobody said is a long coat"
PIERS = "one who pushes at a wall aslant gets past its piers with round_corners, and is held by the first without it"
STANDS = "round_corners leaves alone who stands before a wall or in a corner, and goes round a post"
DROPS = "with keeps_off nobody walks or runs over an edge, they go along it; a jump takes them over, and without it so does a walk"
BACK = "who fell is put back where they stood last, looking as they did, and the search has then no fall to report"
SEARCH = "a search of a level finds the side it is open at, the pit nobody gets out of, and gives hands that do it again"
CLOSED = "a level that is closed all round has nothing to find"
STYLES = "one stick pushed to the right is four different things, by the style that a game picks"
LEGS = "one who looks ahead and steps aside has the legs where they go and the head where they look; backwards they walk backwards; and where the body turns the legs are under it"
PLANTED = "one who stands and looks round keeps the feet planted until it must step, and then has them under it"
NOISE = "every noise is within its bounds, uses most of them, is smooth, and has no seam after its cells"
SAME_AS = "every ready effect of kit is, in plain numbers, the one that scenery has: its particles, its lamp and its haze"
PAINTED = "a paint is the colour, the slope, the roughness, the metal and the glow that its function says"
UPRIGHT = "a picture from a file stands upright, whatever its shape, leans as its normal map says, and one that is none is refused by its name"
SHARED = "pieces that wear one cover share it, its pictures lie behind the patterns and the clothes, and a level that wears none has the pictures it had"
SKIES = "a look names a sky by its place, one turns into another through both, and a room is shut to it"
HELD_ON = "the lens is held on what the light names, goes with it, and is pulled from one to the other as far as the game says"
TWO = "of the flat things that mirror the two largest in the picture have it, on the side the eye is on, and a pool at the height its water has"
SHADED = "a piece names a surface function, everything else has the one for all with its own colour, a look names the last word, and what is no such thing is refused in words"
SUN = "the sun stands as high and as far round as its look says, goes along the sky from one look to the next, sets, and has its light's maps"
MEANT = "silence is no fault in a level that asks for no sound, and is one where a lamp should hum"
QUIET = "a level is silent until it asks: nothing that goes groans, no lamp hums and no foot is heard, and each is as loud as was said"
F, R = K + "footing.blood", S + "roam.blood"
NONE = "hands that are none are refused with the action, the input and what there is"
LIES = "an action lies behind those of its kind before it, and a line of a tape gives the same places"
TAPPED = "a short touch in one place is a tap, a long one rests once, and neither is one that the phone took away"
FLICKED = "a finger that is lifted while it goes is a flick with a way and a speed, and one that stopped first is none"
PAIRED = "two fingers turn, pull and move what is between them, the same whatever the shape of the glass"

RADIO_FAR = "a station fades with distance, behind a hill, and one across the sea is there at night alone"
RADIO_PAST = "a dial that is turned past a station goes through hiss, a whistle that falls, the station, and hiss again"
RADIO_TWO = "two that lie beside one another are heard together, and the stronger is over the weaker"
PLANTS = [
    ("radio: a hill keeps nothing back", K + "radio.blood", "(1.0 + std.f32.max(hill, 0.0) / 60.0)", "(1.0 + 0.0 * hill)", "pkg/kit", RADIO_FAR),
    ("radio: what comes from the sky at night is there by day", K + "radio.blood", "s.night * std.f32.clamp(dark, 0.0, 1.0)", "s.night * 1.0", "pkg/kit", RADIO_FAR),
    ("radio: the howl beside a station goes up as one comes", K + "radio.blood", "whistle: off * 1000.0", "whistle: 9000.0 - off * 1000.0", "pkg/kit", RADIO_PAST),
    ("radio: the hiss stays where a station is", K + "radio.blood", "out.hiss = b.empty * std.f32.sqrt(b.hiss * b.hiss / all)", "out.hiss = b.empty", "pkg/kit", RADIO_PAST),
    ("radio: a strong one does not push a weak one under", K + "radio.blood", "loud: std.f32.sqrt(part) * part.max(0.0001).sqrt().sqrt()", "loud: std.f32.min(a * 3.0, 1.0)", "pkg/kit", RADIO_TWO),
    ("kept: the last no minutes are asked for and taken", K + "tape.blood", "m >= TAPE_LEAST && m <= TAPE_MOST", "m <= TAPE_MOST", "pkg/kit", "what a game keeps of its play is one number and back"),
    ("fingers: a call that comes is a tap", K + "touch.blood", "if x.ended && !x.lost && x.ticks.to_f32()", "if x.ended && x.ticks.to_f32()", "pkg/kit", TAPPED),
    ("fingers: one that stood still first is flicked", K + "touch.blood", "    x.was_right = V3 { x: x.right, y: x.was_right.x, z: x.was_right.y }\n", "    x.was_right = V3 { x: std.f32.max(x.right, x.was_right.x), y: x.was_right.x, z: x.was_right.y }\n", "pkg/kit", FLICKED),
    ("fingers: two are measured by shares of the picture", K + "touch.blood", "let (dx, dy) = ((b.x - a.x) * f.wide, (b.y - a.y) * f.high)", "let (dx, dy) = ((b.x - a.x) * f.high, (b.y - a.y) * f.high)", "pkg/kit", PAIRED),
    ("two actions on one key are taken", K + "hands.blood", "            for other in h.ways[w].by[b].words() { if overlap(other, word) {", "            for other in h.ways[w].by[b].words() { if false {", "pkg/kit", NONE),
    ("an action that no key does is taken", K + "hands.blood", "        if !done { return .Some(\"nothing does", "        if false { return .Some(\"nothing does", "pkg/kit", NONE),
    ("an action lies where it stands in the list, whatever is before it", K + "hands.blood", "pub fn acts_of(text: str) -> Vec<Action> {\n", "pub fn acts_of(text: str) -> Vec<Action> {\n    if text.len() > 0 { return [] }\n", "pkg/kit", LIES),
    ("all that goes groans, asked or not", S + "place.blood", "p.kind is .Goes && p.groan > 0.0 { r.groans.push((r.named.len(), p.groan)) }", "p.kind is .Goes { r.groans.push((r.named.len(), 1.0f32)) }", "pkg/stage", QUIET),
    ("silence that was meant is called a fault", S + "listen.blood", "(e.expects() || !line.starts_with(\"SILENT\"))", "true", "pkg/stage", MEANT),
    ("every lamp hums", S + "heard.blood", "    h.own_begins(mut m, room, [])\n    h.stands_in(mut m, room)\n", "    h.own_begins(mut m, room, [])\n    h.stands_in(mut m, room)\n    h.hum = m.add(hum_sound())\n    for i in 0..room.light.lamps.len() { h.lamps[i] = m.play(h.hum, sound.Play { looped: true }) }\n", "pkg/stage", QUIET),
    ("feet are heard in a level that asks for none", S + "place.blood", "    r.steps = l.steps\n", "", "pkg/stage", QUIET),
    ("a gate groans no louder than another", S + "heard.blood", "GROAN * g.loud *", "GROAN *", "pkg/stage", QUIET),
    ("everybody else is heard where no steps are wanted", S + "others.blood", "    if r.room.steps <= 0.0 { return }\n", "", "pkg/stage", DRAWN),
    ("who is a ball is left where they began", K + "body.blood", "    api.World.put_walker(who, at(r.v.x, r.v.y - WAIST, r.v.z).raw(), api.World.walker(who).facing)", "    true", "pkg/stage", BALL),
    ("a push is told of no weight", K + "body.blood", "way.scale(api.World.mass(it).kg * DT)", "way.scale(DT)", "pkg/stage", BALL),
    ("a plate that is turned is asked as if it lay straight", K + "body.blood", "    let q = turn_of(p.turn)\n    let d =", "    let q = api.UPRIGHT\n    let d =", "pkg/stage", BALL),
    ("nobody is told how hard a thing was hit", K + "body.blood", "    let _ = api.World.tell(it, true)\n", "", "pkg/stage", BALL),
    ("a thing that is put somewhere keeps its speed", K + "body.blood", " && api.World.set_velocity(it, V3 {}.raw(), V3 {}.raw())", "", "pkg/stage", BALL),
    ("nothing gives a fall back, whatever was said of it", S + "place.blood", "restitution: p.bounce", "restitution: 0.0", "pkg/stage", BALL),
    ("a thing that is put somewhere is drawn on its way there", S + "run.blood", "{ r.before.bodies[i] = b }", "{}", "pkg/stage", BALL),
    ("a player whom the view leaves out is drawn", S + "draw.blood", "    if !person {} else if figure is", "    if figure is", "pkg/stage", BALL),
    ("one falls through the edge of a round table", S + "place.blood", "    if radius <= 0.6 { return 10 }", "    if radius <= 4.0 { return 10 }", "pkg/stage", RIM),
    ("nobody steps round what stands out far", F, "for i in 0..7 {", "for i in 0..0 {", "pkg/stage", PIERS),
    ("one slides along a plain wall that they push straight at", F, "[0.3, 0.6, 0.9, 1.2]", "[0.3, 0.6, 1.0, 1.55]", "pkg/stage", STANDS),
    ("an edge is seen when one is over it", F, "+ 0.11 * v * v", "+ 0.0 * v * v", "pkg/stage", DROPS),
    ("a good place is one at the very edge", F, "    f.before = f.last\n    f.last = .Some(feet)\n", "    f.before = f.last\n    f.last = .Some(feet.add(at(0.0, 0.0, 9.0)))\n", "pkg/stage", BACK),
    ("a search leaves the world where it ended", R, "    session.restore(mut w, began)?\n    std.mem", "    std.mem", "pkg/stage", SEARCH),
    ("who is still at a run counts as standing at the edge", R, "v.x * v.x + v.z * v.z < 0.04 ||", "true ||", "pkg/stage", SEARCH),
    ("a pit is no trap", R, "        if leaves[g] || told[g]", "        if true || told[g]", "pkg/stage", SEARCH),
    ("the body does not turn with the look", K + "walk.blood", "faces: .Some(h.yaw), quick: 2.5 * p.turn", "faces: .None, quick: 2.5 * p.turn", "pkg/stage", PLANTED),
    ("the head goes with the legs", S + "moving.blood", "asked.upper.twist = 0.0 - l.off", "asked.upper.twist = 0.0 * l.off", "pkg/stage", LEGS),
    ("layered noise has a seam", "pkg/core/src/noise.blood", "        much = much * 0.5\n        wide = wide * 2.0\n        cells = cells * 2\n    }\n    if all > 0.0 { sum / all } else { 0.5 }\n}\n/// The same with sharp crests", "        much = much * 0.5\n        wide = wide * 2.0\n        cells = cells * 3\n    }\n    if all > 0.0 { sum / all } else { 0.5 }\n}\n/// The same with sharp crests", "pkg/kit", NOISE),
    ("kit's fire is not scenery's", K + "effects.blood", "velocity: at(0.0, w * 1.3, 0.0)", "velocity: at(0.0, w * 1.2, 0.0)", "pkg/stage", SAME_AS),
    ("a paint leans the other way", S + "covers.blood", "(dots[y * n + (x + n - 1) % n].high - dots[y * n + (x + 1) % n].high)", "(dots[y * n + (x + 1) % n].high - dots[y * n + (x + n - 1) % n].high)", "pkg/stage", PAINTED),
    ("a picture from a file stands on its head", S + "covers.blood", "(h.to_u64() - 1 - i / w.to_u64()) * w.to_u64()", "(i / w.to_u64()) * w.to_u64()", "pkg/stage", UPRIGHT),
    ("a cover's pictures are counted from the patterns on", S + "lit.blood", "clothes + if r.room.sewn() { CLOTHES.to_u32() } else { 0 }", "clothes", "pkg/stage", SHARED),
    ("one sky turns into the other at once", S + "seen.blood", "{ out.b = b.a; out.part = t }", "{ out.a = b.a }", "pkg/stage", SKIES),
    ("what lies behind the camera holds the lens", S + "lens.blood", "f.open * scenery.ease(0.05, 0.4, off)", "f.open", "pkg/stage", HELD_ON),
    ("a mirror shows its far side", S + "mirrors.blood", "if eye.sub(at.position).dot(out) < 0.0 {", "if eye.sub(at.position).dot(out) > 0.0 {", "pkg/stage", TWO),
    ("glass is drawn by a game's shader", S + "shaded.blood", "m.clear > 0.0 || m.cut > 0.0 ||", "m.cut > 0.0 ||", "pkg/stage", SHADED),
    ("the sun shines from under the ground", S + "sun.blood", "let k = scenery.ease(-1.0, 1.0, s.high)", "let k: f32 = 1.0", "pkg/stage", SUN),
    ("every water has one look", S + "lit.blood", "s.faces + i.to_u32()", "s.faces", "pkg/stage", FACE),
    ("a lamp that waits burns until it is spoken of", S + "lamps.blood", "if l.waits { 0.0 } else { 1.0 }", "1.0", "pkg/stage", UNSAID),
    ("a cone ends in its own glass", S + "lamps.blood", "(at.add(towards.scale(OWN)), radius - OWN)", "(at, radius - OWN)", "pkg/stage", GLASS),
    ("a wheel turns about its middle and not about its hub", K + "do.blood", "through.add(turned_by(q, p.at.sub(through))).raw()", "p.at.raw()", "pkg/stage", ROUND),
    ("a wheel turns the wrong way", K + "do.blood", "let k = std.f32.sin(half) / long", "let k = 0.0 - std.f32.sin(half) / long", "pkg/stage", ROUND),
    ("a stop's own wait is not looked at", K + "hunter.blood", "if stop < k.waits_at.len() {", "if false {", "pkg/stage", STOPS),
    ("a button that is pressed stays down for the whole step", D + "hands.blood", "late | hold } else { hold }", "late | hold } else { asked }", "pkg/daemon", PRESS),
    ("a button that is still down is not let go first", D + "hands.blood", "if i == 0 { asked & ~late }", "if i == 0 { asked }", "pkg/daemon", PRESS),
    ("any folder can be taken away", D + "files.blood", 'if !under(full, std.path.join(project, ".duniya")) || full == std.path.join(project, ".duniya") {', "if false {", "pkg/daemon", CLEARS),
    ("an answer that came to nothing says ok", "pkg/cmd/src/receipt.blood", 'if done.nothing_done { "NOTHING DONE by" } else { "ok" }', '"ok"', "pkg/cmd", NOTHING),
    ("that it came to nothing is lost on the way", "pkg/cmd/src/receipt.blood", "b.as_bool() ?? false", "false", "pkg/cmd", NOTHING),
    ("a coat hangs straight down whatever the legs do", S + "hangs.blood", "            for _ in 0u32..22 {", "            for _ in 0u32..0 {", "pkg/stage", KNEE),
    ("a knee that is higher than the hip comes through", S + "hangs.blood", "const LEVEL_OUT: f32 = 2.15", "const LEVEL_OUT: f32 = 1.62", "pkg/stage", "nothing of the legs comes through the coat of the engine's own figure as it climbs stairs"),
    ("a coat keeps out of one leg and not of both", S + "hangs.blood", "    for leg in legs { for part", "    for leg in [legs[0], legs[0]] { for part", "pkg/stage", KNEE),
    ("a knee comes between two threads", S + "hangs.blood", "const HALF_WAY: f32 = 1.0195911", "const HALF_WAY: f32 = 0.92", "pkg/stage", KNEE),
    ("the hips push a coat out into a shelf", S + "hangs.blood", "const THIGH_THICK: (f32, f32) = (0.080, 0.080)", "const THIGH_THICK: (f32, f32) = (0.115, 0.080)", "pkg/stage", CUT),
    ("a coat runs ahead of who wears it", S + "hangs.blood", "std.f32.clamp(0.0 - (going.x * s + going.z * c), -4.5, 4.5)", "std.f32.clamp(going.x * s + going.z * c, -4.5, 4.5)", "pkg/stage", CUT),
    ("everybody is dressed as the player", S + "clad.blood", "s.sew_one(cut, p, from)", "s.sew_one(cut, me, from)", "pkg/stage", OWN),
    ("everybody hangs on the player's joints", S + "clad.blood", "one = poses.len().to_u32()", "one = 1", "pkg/stage", OWN),
    ("a level that says nothing has its player bare", S + "place.blood", "    r.player = .Some(l.player.clone())\n", "    r.player = .Some(kit.you())\n", "pkg/stage", DRESSED),
    ("the default is forgotten", K + "level.blood", "player: Person = NIGHT", "player: Person = you()", "pkg/kit", "a level that says nothing of its player has them in a raincoat"),
    ("a hat is said and not sewn", S + "garments.blood", "        .Hat => {\n            let crown", "        .Hat => if false {\n            let crown", "pkg/stage", SEWN),
    ("a sheet is sewn inside out", S + "garments.blood", "let y = std.f32.lerp(hem, top, v); on_coat(u * core.maths.TAU, y, more(u * core.maths.TAU, y))", "let y = std.f32.lerp(hem, top, v); on_coat(0.0 - u * core.maths.TAU, y, more(u * core.maths.TAU, y))", "pkg/stage", SEWN),
    ("how a coat hangs depends on how often one looked", S + "clad.blood", "stance.bend(c, clad[i].knit, going, seconds,", "stance.bend(c, clad[i].knit, going, seconds + s.was.len().to_f32() * 0.0 + if again { 0.4 } else { 0.0 },", "pkg/stage", TICK),
    ("the first coat that was said is worn, and not the last", K + "people.blood", "for w in p.wears { if is(w.what) { out = .Some(w) } }", "for w in p.wears { if is(w.what) && out is .None { out = .Some(w) } }", "pkg/kit", LAST),
    ("a model from outside the game's folder is taken", K + "model.blood", 'if part.is_empty() || part.starts_with(".") { return false }', "", "pkg/kit", A_MODEL),
    ("a word for models does nothing on a box, and nobody says so", K + "model.blood", "if m.file.is_empty() {", "if false {", "pkg/kit", A_MODEL),
    ("what moves is bumped into by its triangles", K + "model.blood", "if m.bumps is .Triangles && (", "if false && (", "pkg/kit", A_MODEL),
    ("a loose model has the weight of its size", B, "mass: if p.kind is .Loose { kg } { kg } else { 0.0 }", "mass: 0.0", "pkg/stage", MODELS),
    ("a model that goes stands still", B, "goes: p.kind is .Goes", "goes: false", "pkg/stage", MODELS),
    ("a model that is only seen stops one", B, "air: p.kind is .Air", "air: false", "pkg/stage", MODELS),
    ("the game cannot name a model", B, "        r.named.push(body)\n", "", "pkg/stage", MODELS),
    ("a changed file is the same place", B, "b.push_u64_le(std.hash.xxh64(m.bytes.view_of(), 0))", "b.push_u64_le(m.file.len())", "pkg/stage", NAMED),
    ("a refusal speaks of a list and not of the level", B, "Next: ${in_kit(next)}", "Next: $next", "pkg/stage", SAID_SO),
    ("another light numbers the models' pictures anew", B, "{ s.images[0..s.own].to_vec() }", "{ s.images.clone() }", "pkg/stage", "another light over a place with models leaves its pictures where they are on the chip"),
    ("a clip is forgotten on the way", B, "clip: m.clip.clone()", "clip: \"\"", "pkg/stage", MODELS),
    ("two pieces may have one name", K + "level.blood", "if !p.name.is_empty() && l.pieces[k].name == p.name {", "if false {", "pkg/kit", NONE),
    ("a slab with its corners the wrong way round is taken", K + "level.blood", "if p.model is .None && !is_size(p.half) {", "if false {", "pkg/kit", NONE),
    ("a line stays for ever", K + "say.blood", "if s.left > 0 { s.left -= 1 }", "", "pkg/kit", LINE),
    ("a prompt stays when nobody offers it", K + "say.blood", "    s.prompt = .None\n    s.dims.clear()", "    s.dims.clear()", "pkg/kit", LINE),
    ("a state's hash forgets what is in it", K + "do.blood", "api.mix_text(api.HASH_START, std.json.encode(g))", "api.mix(api.HASH_START, std.json.encode(g).len())", "pkg/kit", "a field that is added to a state changes its hash without being named"),
    ("one may begin inside a wall", S + "place.blood", "THICK * 0.9, camera.v3(0.0, 0.002, 0.0)) < 1.0 { fail", "THICK * 0.9, camera.v3(0.0, 0.002, 0.0)) < 0.0 { fail", "pkg/stage", WORLD),
    ("a lamp is a thing of the world", S + "place.blood", "    room.lit_by(l, light, seen)\n", "    room.lit_by(l, light, seen)\n    room.world.tick += light.lamps.len()\n", "pkg/stage", WORLD),
    ("a brought model overhead lets the rain through", S + "roofs.blood", "let half = if brought {", "if brought { return .None }\n    let half = if brought {", "pkg/stage", "a brought model that stands overhead is a roof, and one on the ground is none"),
    ("a table is a roof", S + "roofs.blood", "under > ground + HEADROOM", "under > ground", "pkg/stage", ROOFS),
    ("a beam is a roof", S + "roofs.blood", "NARROWEST { return .None }", "0.0 { return .None }", "pkg/stage", ROOFS),
    ("what moves is a roof", S + "roofs.blood", "if !(p.kind is .Still || p.kind is .Air) { return .None }", "", "pkg/stage", ROOFS),
    ("the smallest roofs stay and not the largest", S + "roofs.blood", "if found[i].1 < found[least].1 { least = i }", "if found[i].1 > found[least].1 && found[i].1 < 1.0e29 { least = i }", "pkg/stage", MOST),
    ("a roof lies flat however it leans", S + "roofs.blood", "let q = kit.turn_of(p.turn)", "let q = kit.turn_of(kit.at(0.0, p.turn.y, 0.0))", "pkg/stage", LIES),
    ("a mark is drawn", S + "place.blood", "seen: !(p.kind is .Mark || p.shape is .Filed { .. })", "seen: true", "pkg/stage", WORLD),
    ("a crate has the weight of its size and not the one it was given", S + "place.blood", "{ kg / volume } else { 1000.0 }", "{ 1000.0 + 0.0 * kg / volume } else { 1000.0 }", "pkg/stage", WORLD),
    ("a lamp that the game turns down burns on", S + "lit.blood", "        lamps[i].colour = lamps[i].colour.scale(k)\n", "", "pkg/stage", FRAME),
    ("a look at a streamed place hangs on the look before it", S + "streams.blood", "            it.keeper.forgets()\n            s.withers(mut it)\n            it.here.clear()\n            let quiet", "            let quiet", "pkg/stage", STREAMED_SAME),
    ("a picture after a cut does not wait for all it wants", S + "streams.blood", "if quiet > 2 { break }", "if quiet > 2 || true { break }", "pkg/stage", STREAMED_WHOLE),
    ("a mirror's eye is not asked what it wants", S + "lit.blood", "    if s.streams is .Some(_) { s.streams_for(r.room, mut f) }\n", "    if s.streams is .Some(_) && false { s.streams_for(r.room, mut f) }\n", "pkg/stage", STREAMED_WHOLE),
    ("a second place is put behind the first on the chip", "pkg/gfx/src/frames.blood", "            k.spans.clear(); k.yard = .None; k.places = .None; k.images = Images {}; k.pack.forget()\n            if", "            if", "pkg/stage", FRAME),
    ("the picture is taken from where the player was", S + "run.blood", "    let _ = try sim.phase_snapshot(mut r.room.world)\n", "", "pkg/stage", THERE),
    ("a foot that is down goes along with the body", S + "gait.blood", "    let z = long * (0.5 - k)\n", "    let z = long * 0.4 * (0.5 - k)\n", "pkg/stage", FEET),
    ("somebody walks through a shut gate", P + "minds.blood", "f.doors.set(l.door, !l.shuts(", "f.doors.set(l.door, true || !l.shuts(", "pkg/stage", WAY),
    ("what is loose is walked into", P + "minds.blood", "    for i in 0..m.ground.things.len() { m.stands(", "    for i in 0..0u64 { m.stands(", "pkg/stage", WAY),
    ("nobody asks for a way again when a gate has opened", M + "legs.blood", "    let changed = ground != l.ground\n", "    let changed = false\n", "pkg/stage", WAY),
    ("a model that stands is not known to who walks by", S + "others.blood", "            _ => for (m, h) in form.boxes() {", "            _ => for (m, h) in form.boxes() { if true { continue };", "pkg/stage", KNOWS),
    ("a gate that is a model is no door", S + "others.blood", "        .Goes if half.y >= 0.6", "        .Goes if half.y >= 60.0", "pkg/stage", KNOWS),
    ("a loose model falls in silence", S + "brought.blood", "tells: heard && p.kind is .Loose { .. }", "tells: false && heard", "pkg/stage", KNOWS),
    ("a model has no name for a sound to hang on", S + "brought.blood", "    r.piece_names.push(p.name.clone())\n", "", "pkg/stage", KNOWS),
    ("closed ground is open", P + "minds.blood", "i >= 64 || (shut >> i) & 1 == 0", "true", "pkg/stage", LAWN),
    ("a guard sees through a wall", K + "senses.blood", "if v > 0.0 && is_clear(", "if v > 0.0 || is_clear(", "pkg/stage", GUARD),
    ("what a guard remembers is not kept", K + "people.blood", "    f.souls[i].hunting = .Some(h)\n", "", "pkg/stage", GUARD),
    ("the way somebody goes is not kept", K + "ways.blood", "    for part in 0..api.PAGES { put_page(mut f.souls[i].mind, part, api.World.page(part)) }\n", "", "pkg/stage", SLIT),
    ("a noise is heard for ever", K + "people.blood", "    f.rings.clear()\n", "", "pkg/stage", LURED),
    ("a step of somebody's way asks for memory", P + "minds.blood", "    let l = m.lent()\n", "    let l = m.lent()\n    let more: Vec<u8> = Vec.with_capacity<u8>(64)\n    more.push(1)\n", "pkg/stage", FREE),
    ("of two who cannot pass nobody gives way", M + "legs.blood", "if e.who > o.who || waited > 150 {", "if false {", "pkg/stage", CORRIDOR),
    ("a doorway is as wide as the voxels let it be", P + "minds.blood", "slack: 0.19 * ground.walker.radius", "slack: 0.0", "pkg/stage", FITS),
    ("one who does not get on goes on pushing", M + "legs.blood", "    if e.tick - l.held <= ON_THE_SPOT { return w }\n", "    if e.tick - l.held <= ON_THE_SPOT || true { return w }\n", "pkg/stage", SLIT),
    ("beside closed ground one stands on it", N + "mesh.blood", "    if q.found() { q } else { s }\n", "    if q.found() && false { q } else { s }\n", "pkg/stage", EDGE),
    ("the world of the trial is another", M + "legs.blood", "priv const SEES_COMING: f32 = 5.0", "priv const SEES_COMING: f32 = 4.9", "pkg/stage", TRIED),
    ("where a lift was in the tick before is where it is", P + "minds.blood", "fn Minds.begin(mut m: Minds) { m.told = false }", "fn Minds.begin(mut m: Minds) { if m.near.is_empty() { m.told = false } }", "pkg/stage", LIFTED),
    ("a body's number names the next piece", K + "people.blood", "{ .Some(place - 1) }", "{ .Some(place % l.pieces.len()) }", "pkg/stage", LIFTED),
    ("nobody says what they wait for", P + "minds.blood", "waits_for: if l.waits_for == 0 {", "waits_for: if true {", "pkg/stage", NO_LIFT),
    ("a barge is no ground for the hand's breadth between it and the bank", S + "others.blood", "const HAND: f32 = 0.12", "const HAND: f32 = 0.0", "pkg/stage", BARGE),
    ("one who was only to jump drops from a ledge", P + "minds.blood", "leap_deep: drops }", "leap_deep: 100.0 }", "pkg/stage", LEAPS),
    ("one goes for a jump as slowly as they walk", M + "legs.blood", "l.runs = most(need * TO_SPARE, e.me.speed)", "l.runs = e.me.speed", "pkg/stage", LEAPS),
    ("a cat is deaf", K + "senses.blood", "    if v < 0.03 { return .None }\n    if !is_clear", "    if v < 3.0 { return .None }\n    if !is_clear", "pkg/stage", CAT),
    ("one runs from it past what one flees", K + "ways.blood", "if worth > best && level_between(p, from) > off + 0.3 {", "if 0.0 - worth > best {", "pkg/stage", CAT),
    ("who looks is not known", K + "senses.blood", "wide, far, at(w.at.x, w.at.y + high, w.at.z)) { return true } }", "wide, far, at(w.at.x, w.at.y + high, w.at.z)) { return false } }", "pkg/stage", STATUE),
    ("one who is put elsewhere is smeared over the picture", S + "clad.blood", "if !again && s.next < s.was.len() { s.was[s.next] = .None }", "let _ = again", "pkg/stage", DRAWN),
    ("a scene that is skipped is broken off", K + "scene.blood", "{ p.control.skip() }", "{ p.control.skip(); p.runs = false; p.sent.clear() }", "pkg/stage", FILM),
    ("the first picture is the player's", K + "scene.blood", "fov_y: wide * TO_RADIANS }, 0.0)\n            p.control.eyes.now = 1.0\n", "fov_y: wide * TO_RADIANS }, 0.0)\n", "pkg/stage", FILM),
    ("the first picture is the player's, though a shot begins there", K + "scene.blood", "shot.stands_first(), 0.0)\n            p.control.eyes.now = 1.0\n", "shot.stands_first(), 0.0)\n", "pkg/stage", INSIDE),
    ("a lamp stays when who carries it goes", S + "moved.blood", "        if l.moves is .Carried { by } { who = r.carrier(by, t) }\n", "", "pkg/stage", LAMP),
    ("a sound that is not there is left out in silence", S + "own.blood", "std.sys.Fs.read(at)? } catch { _ => fail NoPlace { why: \"the level: the sound `${s.name}` is not there: no file `${s.file}` in the game's folder\" } }", "std.sys.Fs.read(at)? } catch { _ => continue }", "pkg/stage", FILE),
    ("the game cannot turn a loop down", S + "own.blood", "to = std.f32.clamp(l.to, 0.0, 8.0)", "to = 1.0 + 0.0 * l.to", "pkg/stage", LOOP),
    ("a word that was never said is in the text of the state", K + "say.blood", "    @std.Json(omit_empty) letters: Option<bool>", "    letters: Option<bool>", "pkg/kit", ASKS),
    ("cloth can be made to lie there and be pushed", K + "shapes.blood", ".Cloth { .. } => if !(p.kind is .Air) {", ".Cloth { .. } => if false {", "pkg/kit", SHAPES),
    ("a lamp and an effect may have one name", K + "light.blood", "if !e.name.is_empty() && l.place_of(e.name) != .Some(EFFECTS_FROM + i) {", "if false {", "pkg/kit", BEGUN),
    ("an effect that waits begins by itself", S + "mood.blood", "if e.waits { 0.0 } else { 1.0 }", "1.0", "pkg/stage", WAITS),
    ("what the game begins jumps from tick to tick", S + "mood.blood", "    was + (now - was) * t\n", "    now + 0.0 * was * t\n", "pkg/stage", WAITS),
    ("a dawn never comes", S + "mood.blood", "let by_itself = if c.over > 0.0 {", "let by_itself = if c.over > 0.0 && false {", "pkg/stage", "a dawn comes by itself in its seconds"),
    ("each of forty bowls has a mesh of its own", S + "dressed.blood", "let solid = found(m.solids, key) ??", "let solid = found(m.solids, key + place) ??", "pkg/stage", FORTY),
    ("a pattern darkens what it lies on", S + "dressed.blood", "base: over_mean(plain.base, m.means[k.to_u64()])", "base: plain.base", "pkg/stage", WHOLE),
    ("a lantern stays when its lamp swings", S + "dressed.blood", "r.to.add(r.turn.turn(p.position.sub(r.from)))", "r.to.add(p.position.sub(r.from))", "pkg/stage", SWINGS),
    ("a lantern's paper glows on when its lamp is out", S + "dressed.blood", "        if lamp is .Some(l) { s.burns.push((made, l)) }\n", "", "pkg/stage", SWINGS),
    ("one walks through a pipe", S + "place.blood", "if thick >= 0.03 {", "if thick >= 3.0 {", "pkg/stage", MET),
    ("a loose bowl weighs what a box round it would", S + "place.blood", "{ kg / hull_volume(rim) }", "{ kg / volume }", "pkg/stage", "a turned thing that is loose weighs what it was given"),
    ("a sign with no lamp of its name is taken", S + "place.blood", "let .Some(k) = lamp else { return .Some(", "let .Some(k) = lamp else { continue; return .Some(", "pkg/stage", ODDS),
    ("too many shadows are not said", S + "bears.blood", "if p.asked > p.held {", "if false && p.asked > p.held {", "pkg/stage", BEARS),
    ("a folder that holds something is written into", C + "new.blood", "if there == .Full || there == .AFile {", "if there == .AFile {", "pkg/cli", OVER),
    ("a word asked for is told without its fields", C + "words.blood", "if whole { out[last].written.push(", "if false { out[last].written.push(", "pkg/cli", WORDS),
    ("what a word is for is told of the next one", C + "words.blood", "        docs.clear()\n", "", "pkg/cli", WORDS),
    ("what only the engine asks for is told as a word of a game", C + "words.blood", '!name.starts_with("ASKS_")', "true", "pkg/cli", WORDS),
    ("a film of frames that are too slow says that all is well", C + "made_of_it.blood", "if middle > FRAME_MS {", "if false {", "pkg/cli", COST),
    ("each lamp's swing asks for memory in every frame", S + "lit.blood", "        let k = r.lamp_at(i, t) * mood.lamps\n", "        let more = lamps.clone()\n        let less = [i for i in 0..more.len() * 40]\n        let k = r.lamp_at(i, t) * mood.lamps * less.len().to_f32() / (40.0 * more.len().to_f32())\n", "pkg/stage", STEADY),
    ("a game is made inside the engine", C + "new.blood", 'if folder == engine || folder.starts_with("$engine/") {', "if folder == engine {", "pkg/cli", OVER),
    ("the engine's path is not quoted for the shell", C + "new.blood", '.replace("{{PROGRAM}}", quoted_for_shell(program))', '.replace("{{PROGRAM}}", program)', "pkg/cli", FILES),
]
# These need the program: what must be in the trial's words is that it did not hold.
TRIAL = [
    ("a tape is played on other models", D + "scene.blood", "s.shown[0].start_mark(first)", "first", "tape-run tapes/models.tape --session letter"),
    ("a changed level is swapped in as if it were the same", D + "scene.blood", "if said.mark() != s.mark { return restarted(", "if false { return restarted(", "another level begins the place anew, and says so"),
    ("a changed lamp is not taken", D + "scene.blood", "    draws_by(mut s, place, id)\n", "", "the picture is another one"),
    ("a look says nothing of the player", D + "light.blood", "if id == stage.WALKER { mine += 1;", "if false { mine += 1;", "the player is on it"),
]


def main(a):
    trial = "--trial" in a
    word = ([w for w in a if not w.startswith("--")] + [""])[0]
    ran = survived = 0
    for p in TRIAL if trial else PLANTS:
        if word not in p[0]: continue
        ran += 1
        name, at, find, put = p[:4]
        whole = open(at).read()
        if whole.count(find) != 1: print(f"NOT PLANTED: {name}: its text is there {whole.count(find)} times"); survived += 1; continue
        if os.environ.get("PLANT_STALE"): continue
        try:
            open(at, "w").write(whole.replace(find, put))
            if trial:
                out = os.path.abspath("out/planted-duniya"); os.makedirs("out", exist_ok=True)
                b = subprocess.run(["blood", "build", "--release", "--export-rt", "duniya.main", "-o", out], capture_output=True, text=True, env=ENV)
                r = subprocess.run(["python3", "-B", "pkg/kit/tools/try.py", "--quick"], capture_output=True, text=True, env=dict(ENV, DUNIYA_BIN=out)) if b.returncode == 0 else b
                said = r.stdout + r.stderr; caught = b.returncode == 0 and f"NO: {p[4]}" in said
                os.path.exists(out) and os.remove(out)
            else:
                r = subprocess.run(["blood", "test", p[4], "-k", p[5]], capture_output=True, text=True, env=ENV)
                said = r.stdout + r.stderr; caught = "failed=1 " in said and "refused=0" in said
        finally: open(at, "w").write(whole)
        print(("caught:   " if caught else "SURVIVED: ") + name, flush=True)
        if not caught: survived += 1; print("\n".join(said.splitlines()[-25:]))
    print(f"planted={ran} caught={ran - survived} survived={survived}")
    return 1 if survived else 0


if __name__ == "__main__": sys.exit(main(sys.argv[1:]))
