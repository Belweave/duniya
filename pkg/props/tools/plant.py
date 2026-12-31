#!/usr/bin/env python3
"""Plant one fault at a time and show that the named test catches it: in what a brought model gives the frame and the world, in what is refused, in
what a level is named by, in the pictures' smaller copies, and in the renderer's part for brought surfaces.

Run from the repository root:  python3 pkg/props/tools/plant.py [WORD [PART/PARTS]]
With WORD, only the plants whose name contains it ("" is all of them); with 1/2, the first of two halves, so that two can share the work. Everything happens in a copy under a temporary folder: this tree is not touched. A plant is caught
only if the test it names is what failed, and by an assert or a message of its own. The last line counts; exit 1 if one survives. The tests that draw want a chip.
"""
import os, re, shutil, subprocess, sys, tempfile

FIGURE, SKIN, PACK = "pkg/props/src/figure", "pkg/gfx/src/skin", "pkg/gfx/src/frame_pack"
LOOK, SHAPE, SHELF, DRAW, COPIES, BROUGHT, SHADER, WITH = "pkg/props/src/look", "pkg/props/src/shape", "pkg/props/src/shelf", "pkg/props/src/draw", "pkg/gfx/src/copies", "pkg/gfx/src/brought", "pkg/gfx/src/frame_shaders", "pkg/stage/src/brought"
CRATE = "a crate comes to the frame as one solid a material"
LEAVES = "leaves are cut out, a bowl has an inside"
SEAM = "for a file that does not say, the way of a picture"
RULE = "the shape is chosen by rule and said"
WEIGHS = "a thing weighs its density times its size"
STANDS = "what stands in a level is where it is said"
ONCE = "the same file many times is read once"
REFUSED = "a file that is missing, damaged, too large or of a wrong size"
MARK = "a level is named by its models' bytes too"
LINE = "a line is read as it is written"
BITS = "brought things fall the same way on every machine"
LADDER = "a ladder of metal and rough balls"
GRILLE = "far off a fine grille neither goes nor fills up"
C_LIGHT = "copies: a fine chequer of black and white"
C_LEAF = "copies: a leaf with holes"
C_BUMPS = "copies: bumps too small to be seen"
SQUARE = "a picture of any size and shape is made square"
SURFACE = "a surface picture is what glTF says it is"
CUT = "what a picture cuts out is not there"
EDGES = "beyond its edge a picture begins again"
REST = "at rest the bones put a figure"
ROUND = "a clip goes round"
POST = "a figure in a level is a post"
EVEN = "a turn between two is half way"
WHOLE = "a figure whose bones all go one way"
STOOD = "a figure that stands as it stood"
SHARED = "a point that two bones share"
NONE = "bones too few, too many"
R_DOLL = "a figure in the room plays its first clip"
R_TAPE = "a tape with a pushed model plays again"
R_MARK = "the room without models is the room it was"
R_FRAME = "the deferred frame takes the brought models"
PARTS, S_PARTS = "pkg/props/src/parts", "pkg/stage/src/parts"
P_WHOLE = "a model whose parts nobody moves is one solid"
P_WHEEL = "a wheel that rolls and is steered"
P_HANGS = "a part that hangs on a part goes with it"
P_BONES = "a file with a clip is drawn by bones, and its parts"
P_NAMES = "a part that is not in the file is refused"
P_SHARE = "things that move the same parts share their solids"
P_GAME = "a wheel that a game rolls is drawn rolled"
P_SAID = "a part or a model that is not there is said in words"
RAIN = "rain wets a model under the open sky"
TOLD = "a swap says which parts of which model"
LONG = "an animal, which has a skeleton and is longer"
FORTH = "pkg/stage/src/forth"
F_WAY = "what a game shows is drawn on its way between two ticks"
F_JUMPS = "one that is somewhere at once was never between"
F_BODY = "a game is told how a body is turned and spins"
F_WORDS = "a form that is not there, a number that is there twice"
F_WORLD = "another form is the same world"
F_AGAIN = "asked again for the same tick"
F_MANY = "many that come and go are found again"
F_TOOK = "a form that a swap brings is said by its name"
F_POST = "a lamp on a brought post shines past it"
G_TINT = "a thing's tint and its part of a glow"
G_ROOM = "a frame of more things than there was room for"
V_TYRE = "a tyre holds best a little before it slides"
V_KART = "a kart for hire on a plain"
V_LOCK = "wheels that do not lock stop sooner"
V_MOTOR = "a motor pulls by its curve"
V_AXLES = "weight lies on axles as on a beam"
V_STEPS = "a body in small steps goes on as a thrown one"
V_SEA = "a sea is as high as its waves"
V_HULL = "a boat lies in the water by its weight"
V_FIN = "a fin lifts to its side"
V_SAIL = "a screw pulls hardest at a stand"
V_FLY = "what is held steady comes to what the hand wants"
V_PILOT = "somebody who flies never pulls a wing past where it lets go"
V_ALONG = "who goes along a line gets on"
V_PACE = "a good driver's line stays on the road"
V_DRIVER = "who drives steers at the line"
V_MOVED = "an effect that a game moves goes with what it is moved by"
V_NAMED = "a game moves an effect by its name as it moves a lamp"
V_EDGE = "inner edge goes round a tight bend in steps of a few degrees"
V_MEETS = "a line that comes round meets itself in place and in picture"
V_LEANS = "a road leans into its bends, takes its edges along"
V_ALONG_IT = "a mesh that says how its picture lies is lit along the picture"
V_FOREIGN = "own method on a type of another package"
V_ROOM = "a rival leaves who is beside them the road that they are on"
V_GUARD = "who guards moves over once before who comes up behind"
V_HELD = "two bodies are held as was said"
V_REFUSED = "what cannot be joined is not"
V_FORCE = "a force holds a body up through a tick"
F_PAINT = "a form of a stuff that nothing had before"
# (what the fault is, package, file, text to find, text to put, what must catch it)
FOLD = "copies for afar wear the near ones' pictures when there is no room, and only then"
OTHER = "a picture for afar that is of something else is no copy"
PLANTS = [
    ("a level that fits is looked through for copies too", "props", SHELF, "if s.picture_bytes() > s.budget.pictures { s.fold() }", "s.fold()", FOLD),
    ("one that does not fit is refused as before", "props", SHELF, "if s.picture_bytes() > s.budget.pictures { s.fold() }", "", FOLD),
    ("any likeness makes a copy", "props", "pkg/props/src/fold", "const ALIKE: f32 = 5.0", "const ALIKE: f32 = 60.0", OTHER),
    ("the file that comes first brings its own small one", "props", "pkg/props/src/fold", "            s.files[f].look.pictures[i] = picture.clone()\n", "", FOLD),
    ("roughness is taken from red", "props", LOOK, "[p.rgba[i * 4 + 1].to_f32() / 255.0 * k.rough", "[p.rgba[i * 4].to_f32() / 255.0 * k.rough", CRATE),
    ("the file's roughness is multiplied in twice", "props", LOOK, "        g.rough = 1.0\n", "", CRATE),
    ("metal is lost", "props", LOOK, "p.rgba[i * 4 + 2].to_f32() / 255.0, 0.0, 0.0]", "0.0, 0.0, 0.0]", LADDER),
    ("a picture is made once for each material that wears it", "props", LOOK, "x.b == key.b && x.how == key.how && x.rough == key.rough { return x.at }", "false { return x.at }", CRATE),
    ("a glow's picture is not worn", "props", DRAW, "        if w.glow is .Some(n) { m.glow_picture = .Some(ids[n]) }\n", "", LEAVES),
    ("leaves are not cut", "props", LOOK, ".Mask => k.cutoff", ".Mask => 0.0", LEAVES),
    ("what is seen from both sides has no back", "props", LOOK, "    if both { with_back(mut s) }\n", "", LEAVES),
    ("a back has the front's normals", "props", LOOK, "s.normals.push(s.normals[i].scale(-1.0))", "s.normals.push(s.normals[i])", LEAVES),
    ("a mirrored picture leans the wrong way", "props", LOOK, "let mirrored = side > 0.0", "let mirrored = false", SEAM),
    ("a seam's points are not parted", "props", LOOK, "        if used[i] != 3 { continue }\n", "        if used[i] != 9 { continue }\n", SEAM),
    ("a thing that fills its box is no box", "props", SHAPE, "if skin >= BOXY * box && !hollow", "if false", RULE),
    ("a hollow thing is filled up", "props", SHAPE, "triangles <= TRIANGLES_BY_RULE && holds < FULL", "false", RULE),
    ("what is loose is one hull, legs and all", "props", SHAPE, "let full = b.bodies.len() == 1 || inside >= FULL * skin", "let full = true", RULE),
    ("triangles may be loose", "props", SHAPE, "            if loose { fail Unfit", "            if false { fail Unfit", RULE + "|" + REFUSED),
    ("leaves stop who walks into them", "props", SHAPE, "let skip = holed > 0 && solid > 0", "let skip = false", STANDS),
    ("a table's bodies are joined", "props", SHAPE, "within(kept[k]) < 0.6", "within(kept[k]) < -1.0", RULE),
    ("the triangles are inside out", "props", SHAPE, "corners: b.corners.clone(), backs", "corners: [b.corners[i / 3 * 3 + 2 - i % 3] for i in 0..b.corners.len()], backs", STANDS),
    ("density is left out", "props", SHELF, "{ how.mass / volume } else { how.density }", "{ how.mass / volume } else { 1000.0 }", WEIGHS),
    ("scale does not reach the shape", "props", SHELF, "how.shape, loose, how.scale)? }", "how.shape, loose, 1.0)? }", WEIGHS),
    ("a weight that is given is not taken", "props", SHELF, "if how.mass > 0.0 && volume > 0.0 {", "if false {", "a weight that is given is the weight"),
    ("what goes has the shape of what stands", "props", SHELF, "let loose = how.loose || how.goes", "let loose = how.loose", "a weight that is given is the weight"),
    ("a turn is forgotten", "props", SHELF, "position: origin, rotation: how.turned", "position: origin, rotation: phys.Quat {}", STANDS),
    ("every line reads its file", "props", SHELF, "    if s.known(file) is .Some(k) { return k }\n    let bytes", "    let bytes", ONCE),
    ("the same bytes under another name are another model", "props", SHELF, "if s.files[k].hash == hash {", "if false {", ONCE),
    ("too many triangles are let through", "props", SHELF, "if triangles > budget.triangles {", "if false {", REFUSED),
    ("the pictures of all files are not counted", "props", SHELF, "if bytes > s.budget.pictures {", "if false {", REFUSED),
    ("a wrong unit is let through", "props", SHELF, "judged.scale != 1.0 && how.scale == 1.0", "judged.scale != 1.0 && false", REFUSED),
    ("a level's name does not know its models' bytes", "props", SHELF, "b.push_str(s.files[t.file].hash)", "b.push_str(s.files[t.file].name)", MARK),
    ("a place that is no number is taken", "props", SHELF, "    if !x.is_finite() { fail", "    if false { fail", LINE),
    ("a body's corners come in another order", "props", SHAPE, "match rooms[y].cmp(rooms[x])", "match rooms[x].cmp(rooms[y])", BITS + "|" + RULE),
    ("a picture's number is one off", "props", DRAW, "if i.large == large { n += 1 }", "n += 1", "pictures of two sizes are numbered"),
    ("bytes are averaged and not light", "gfx", COPIES, ".Colour => {\n            let (out, d)", ".Colour => {\n            if dots > 0 { return copies_of(rgba, dots, .Plain) }\n            let (out, d)", C_LIGHT),
    ("the copies of a leaf are what the mean leaves", "gfx", COPIES, "        if edge < 256 {\n", "        if false {\n", C_LEAF),
    ("a hole's colour runs into the leaf", "gfx", COPIES, "let k = if holes { a } else { 1.0f32 }\n    [l.of", "let k = 1.0f32\n    [l.of", C_LEAF),
    ("small bumps make nothing rougher", "gfx", COPIES, "let spread = std.f32.min(", "let spread = 0.0 * std.f32.min(", C_BUMPS),
    ("a picture that shrinks takes every other dot", "gfx", COPIES, "let part = across.part[across.begin[x].to_u64() + i]", "let part = if i == 0 { 1.0f32 } else { 0.0 }", SQUARE),
    ("coverage is not kept, as seen", "props", COPIES, "        if edge < 256 {\n", "        if false {\n", GRILLE),
    ("a normal's picture leans down for up", "gfx", SHADER, "let way = vec2<f32>(both_ways(d.x), both_ways(d.y));", "let way = vec2<f32>(both_ways(d.x), -both_ways(d.y));", SURFACE),
    ("a mirrored picture is lit as if it were not", "gfx", SHADER, "select(1.0, -1.0, (in.material & 0x1000000u) != 0u)", "1.0", SURFACE),
    ("the picture's metal is not looked at", "gfx", SHADER, "        metal *= d.w;\n", "", SURFACE),
    ("holes are filled for the eye", "gfx", BROUGHT, "brought.z)) { discard; }\n    if", "brought.z)) { }\n    if", CUT),
    ("holes are filled for the lamp", "gfx", BROUGHT, "ux, uy).a < bitcast<f32>(m.brought.z)) { discard; }", "ux, uy).a < bitcast<f32>(m.brought.z)) { }", CUT),
    ("every picture begins again at its edge", "gfx", BROUGHT, "    if (how == 0u) { return uv; }\n", "    if (how < 99u) { return uv; }\n", EDGES),
    ("the points' colour is left out", "gfx", SHADER, "m.base.rgb * in.paint", "m.base.rgb", EDGES),
    ("a joint forgets its parent", "props", FIGURE, "out.worlds.push(if j.parent < 0 { place }", "out.worlds.push(if j.parent < 99 { place }", REST),
    ("a figure stands on its hips and not on its foot", "props", FIGURE, "let at = w.at.sub(m.foot)", "let at = w.at", REST),
    ("a clip ends and does not go round", "props", FIGURE, "std.f32.rem_euclid(std.f32.max(now - since, 0.0) / core.TICKS_PER_SECOND.to_f32(), long)", "std.f32.min(std.f32.max(now - since, 0.0) / core.TICKS_PER_SECOND.to_f32(), long)", ROUND),
    ("one clip is cut into the next", "props", FIGURE, "let k = if p.over > 0.0 {", "let k = if p.over > 900.0 {", ROUND),
    ("a turn goes the long way round", "props", FIGURE, "let side: f32 = if dot < 0.0 { -1.0 }", "let side: f32 = if dot < -9.0 { -1.0 }", EVEN),
    ("a figure's ball is that of its rest", "props", FIGURE, "b.reach * std.f32.max(w.x.length()", "0.3 * b.reach * std.f32.max(w.x.length()", REST),
    ("held out arms stop who walks by", "props", SHAPE, "b.jointed && d.y", "false && d.y", POST),
    ("two figures share their bones", "props", DRAW, "out.push(s.files[t.file].look.own(laid[w], mut to)); break", "out.push(laid[w].clone()); break", POST),
    ("a figure has no place in the frame before", "gfx", SKIN, "spans[i].old = if !had { 0 }", "spans[i].old = if had || !had { 0 }", WHOLE),
    ("the frame before's points are the ones that are written", "gfx", SKIN, "let set: u32 = if had { 1 - was.set } else { 0 }", "let set: u32 = 0", WHOLE),
    ("a figure's shadow stays as it was", "gfx", PACK, "if spans[k.runs[r].solid.to_u64()].from > 0 { shows", "if false { shows", STOOD + "|" + WHOLE),
    ("a figure that rests goes on moving", "gfx", SKIN, "was.frame + 1 == k.frame", "was.frame > 0", STOOD),
    ("a cut does not forget where a figure was", "gfx", SKIN, "let had = !cut && was", "let had = was", STOOD),
    ("the second bone is not looked at", "gfx", SKIN, "bones[which.x] * share.x + bones[which.y] * share.y", "bones[which.x] * share.x + bones[which.x] * share.y", SHARED),
    ("a figure's normals stay as they were modelled", "gfx", SKIN, "fold(vec3<f32>(dot(r0.xyz, n), dot(r1.xyz, n), dot(r2.xyz, n)))", "fold(n)", WHOLE),
    ("a figure that nobody bent is drawn", "gfx", SKIN, "        if !bent { fail", "        if false { fail", NONE),
    ("a figure in the room is a tick ahead", "walk", "pkg/stage/src/lit", "r.room.world.tick.to_f32() - 1.0 + t, shifts)", "r.room.world.tick.to_f32(), shifts)", R_DOLL),
    ("brought models are not told where they were", "walk", WITH, "position: g3(part_way(was.position, now.position, t))", "position: g3(part_way(was.position, was.position, t))", R_FRAME),
    ("part: every part is a piece of every solid", "props", PARTS, "s.corners > 0 && k.part_over(parts, s.node) == p.to_u32()", "s.corners > 0", P_WHOLE),
    ("part: its corners are those of the whole", "props", PARTS, "(from.corners[i].to_u64() - p + base)", "(from.corners[i].to_u64())", P_WHOLE),
    ("part: it turns about the model's foot", "props", PARTS, "s.through ?? t.at)", "s.through ?? gfx.v3(0.0, 0.0, 0.0))", P_WHEEL),
    ("part: its own axes are the model's", "props", PARTS, "    if !s.own { return s.turn }", "    if true { return s.turn }", P_WHEEL),
    ("part: scale is forgotten", "props", PARTS, "at.rotation.turn(m.to.scale(at.scale.x))", "at.rotation.turn(m.to)", P_WHEEL),
    ("part: what hangs on it stays behind", "props", PARTS, "let base = if over == 0 {", "let base = if over < 99 {", P_HANGS),
    ("part: a bone's part leaves out how its parent stands", "props", PARTS, "back.then(does).then(over).then(place)", "does.then(place)", P_BONES),
    ("part: one of four alike is taken", "props", PARTS, "if found.len() == 1 { return", "if found.len() >= 1 { return", P_NAMES),
    ("part: every thing has solids of its own", "props", DRAW, "if !out.any({ w => w.0 == i && w.1 == p })", "if true", P_SHARE),
    ("part: there is no room for the pieces", "props", DRAW, "out.solids += f.look.apart(parts).len()", "out.solids += f.look.solids.len()", P_SHARE),
    ("part: it is a tick behind", "stage", S_PARTS, "towards(shift_in(r.parts.now, i, n), t)", "towards(shift_in(r.parts.now, i, n), 0.0)", P_GAME),
    ("part: where it was in the picture before is not told", "stage", "pkg/stage/src/lit", "before: s.was[s.next] ?? now, casts", "before: now, casts", P_GAME),
    ("part: a wrong name is passed over in silence", "stage", S_PARTS, "{ if r.parts.wrong.len() < 4 &&", "{ if false &&", P_SAID),
    ("part: what is no number is drawn", "stage", S_PARTS, "if p.fault() is .Some(why) {", "if p.fault() is .Some(why) && why.is_empty() {", P_SAID),
    ("wet: a roof keeps nothing dry", "stage", S_PARTS, "if a.abs() <= 1.0 && b.abs() <= 1.0 &&", "if false &&", RAIN),
    ("wet: the game's word for a material is not heard", "stage", S_PARTS, "for (name, w) in m.wets { if", "for (name, w) in m.wets { if false &&", RAIN),
    ("wet: two of one file are wet alike", "stage", S_PARTS, "its[i].material = mine", "s.materials[from.to_u64()] = s.materials[mine.to_u64()]", RAIN),
    ("long: an animal is its rest's triangles", "props", SHAPE, "(asked is .ByRule && b.jointed) { return b.long", "(asked is .ByRule && false) { return b.long", LONG),
    ("long: its slab is as wide as it is long", "props", SHAPE, "let half = std.f32.max(if along_x { wide_x } else { wide_z }, r)", "let half = r", LONG),
    ("swap: the parts a game moves are not told", "stage", "pkg/stage/src/took", 'if p.model is .Some(m) { for n in m.parts {', 'if p.model is .Some(m) && m.parts.is_empty() { for n in m.parts {', TOLD),
    ("swap: what of a model is another is not told", "stage", "pkg/stage/src/took", 'if x == "model" {', 'if x == "mode" {', TOLD),
    ("a log does not say with which models", "walk", WITH, '["${f.hash} ${f.name}" for f in r.shelf.files]', "[]", R_MARK),
    ('shown: it is where the last tick has it, not on its way', 'stage', FORTH, 'if t >= 1.0 || from == NONE_BEFORE { return gfx.Place', 'if true { return gfx.Place', F_WAY),
    ('shown: a number is not looked for where the list has moved', 'stage', FORTH, '        let at = next\n        if at >= was.len || was[at] != now[i] {', '        let at = i\n        if at >= was.len {', F_MANY),
    ('shown: one that is there twice is not told', 'stage', FORTH, '        if taken[at] { twice(i) }\n', '', F_WORDS),
    ('shown: one that is somewhere at once slides there', 'stage', FORTH, '        if f.now[i].jumps { f.was[i] = NONE_BEFORE }\n', '', F_JUMPS),
    ('shown: a leap in a tick of no picture is forgotten', 'stage', FORTH, '(!same && f.leapt[i] > last.tick)', '(!same && f.now[i].jumps)', F_JUMPS),
    ('shown: a picture has nothing of the one before', 'stage', FORTH, 'let was = if cut { NONE_BEFORE }', 'let was = if true { NONE_BEFORE }', F_WAY),
    ('shown: asked twice for a tick it stands still', 'stage', FORTH, '    if f.tick != .Some(tick) {\n', '    if true {\n', F_AGAIN),
    ('shown: after a rewind it slides in', 'stage', FORTH, 'if tick == 0 || f.tick != .Some(tick - 1) { f.before.clear()', 'if tick == 0 { f.before.clear()', F_AGAIN),
    ('shown: a swap leaves the forms that were', 'stage', FORTH, '    try { r.cast_forms(said.level, said.models)? } catch { NoPlace', '    try { if false { r.cast_forms(said.level, said.models)? } } catch { NoPlace', F_AGAIN),
    ('shown: how far it is seen is not heeded', 'stage', FORTH, '(one.far > 0.0 && r.nearest_eye(eye, at.position) > one.far)', 'false', F_WAY),
    ('shown: its tint does not reach the frame', 'stage', FORTH, 'casts: b.casts, tint: c_of(tint), lit })', 'casts: b.casts, lit })', F_WAY),
    ('shown: a form that is not there is not told', 'stage', FORTH, 'if f.wrong.len() < 4 && !f.wrong.contains(y) { f.wrong.push(y.clone()) }', 'if false { f.wrong.push(y.clone()) }', F_WORDS),
    ('shown: a form of more pieces is the first of them', 'stage', FORTH, '        for b in c.bits {\n', '        for b in c.bits.view_of()[0..1] {\n', F_WAY),
    ('shown: forms are of the world', 'stage', "pkg/stage/src/brought", 'of_str("${s.level.standing()}")', 'of_str("${s.level}")', F_WORLD),
    ('shown: the forms of a swap are not told', 'stage', "pkg/stage/src/took", 'one_by_one("form", forms_rows(was), forms_rows(now))', 'one_by_one("form", forms_rows(was), forms_rows(was))', F_TOOK),
    ('shown: a tint is not packed', 'gfx', PACK, 'spans[t.solid.index.to_u64()].old, tint_word(t.tint)]', 'spans[t.solid.index.to_u64()].old, 0]', G_TINT),
    ('shown: a part of a glow is not packed', 'gfx', PACK, '1.0 - std.f32.clamp(t.lit, 0.0, 1.0))', '0.0)', G_TINT),
    ('shown: a frame has no room for more things than it began with', 'gfx', "pkg/gfx/src/goods", 'while sizes.things.to_u64() < many { sizes.things *= 2 }', 'while false { sizes.things *= 2 }', G_ROOM),
    ('body: a push at a place is one at its middle', 'stage', "pkg/play/src/stage", 's.world[0].physics.push_at(s.of(body), vec3(impulse), vec3(place))', 's.world[0].physics.push(s.of(body), vec3(impulse))', F_BODY),
    ('body: the speed of a place is that of the middle', 'stage', "pkg/play/src/stage", 's.world[0].physics.velocity_at(s.of(body), vec3(place))', 's.world[0].physics.linear_velocity(s.of(body))', F_BODY),
    ('body: a slope is counted from a wall', 'stage', "pkg/kit/src/ask", 'std.f32.atan2(across, up)', 'std.f32.atan2(up, across)', F_BODY),
    ('body: a ray does not say which piece', 'stage', "pkg/kit/src/ask", 'if h.piece.to_u64() < l.pieces.len() { .Some(h.piece.to_u64()) }', 'if h.piece.to_u64() < 1 { .Some(h.piece.to_u64()) }', F_BODY),
    ('body: a point stays where its part was at rest', 'stage', "pkg/kit/src/shown", 'if own.known && own.place == up.place { at', 'if false { at', F_BODY),
    ("body: a lamp's own post of a file is in its way", 'stage', "pkg/stage/src/lamps", '{ return r.modelled[i].with == r.light.names[place] }', '{ return false }', F_POST),
    ('drive: a tyre never lets go', 'kit', "pkg/kit/src/drives", 'core.maths.sin(c * core.maths.atan2(b * slip, 1.0))', 'std.f32.min(slip, 1.0)', V_TYRE),
    ('drive: what a tread keeps is not heeded', 'kit', "pkg/kit/src/drives", 'u.road.lets_go * (1.0 - t.keeps)', 'u.road.lets_go', V_TYRE),
    ('drive: a spring has no damper', 'kit', "pkg/kit/src/drives", 'let damper = 2.0 * d.damps', 'let damper = 0.0 * d.damps', V_KART),
    ("drive: the ground's grip is not asked", 'kit', "pkg/kit/src/drives", 'w.grip = t.grip * u.road.grip *', 'w.grip = t.grip *', V_KART),
    ('drive: the hand to the right turns it to the left', 'kit', "pkg/kit/src/drives", '(0.0 - within(hand, -1.0, 1.0)) * s.reach(', 'within(hand, -1.0, 1.0) * s.reach(', V_KART),
    ('drive: wheels lock', 'kit', "pkg/kit/src/drives", 'if most < brake { brake + (most - brake) * help } else { brake }', 'brake', V_LOCK),
    ('drive: tied wheels turn as they like', 'kit', "pkg/kit/src/drives", '    wheels[one].turns -= j * a\n', '', V_LOCK),
    ('drive: it changes no gear', 'kit', "pkg/kit/src/drives", 'if s.gear < top && shaft', 'if false && shaft', V_MOTOR),
    ('drive: a brake never becomes going back', 'kit', "pkg/kit/src/drives", 'if goes_back && s.waits > 0.2 {', 'if false {', V_MOTOR),
    ('drive: weight lies on every axle alike', 'kit', "pkg/kit/src/drives", '[kg * (q - s * z) / (n * q - s * s) for z in axles]', '[kg / n for _ in axles]', V_AXLES),
    ('drive: as much steering at speed as at a stand', 'kit', "pkg/kit/src/drives", '    s.most + (std.f32.min(holds, s.most) - s.most) * s.eases\n', '    s.most\n', V_AXLES),
    ('drive: a push beside the middle does not turn it', 'kit', "pkg/kit/src/drives", 'r.torque = r.torque.add(place.sub(r.pose.at).cross(force)) }', '}', V_STEPS),
    ('float: a sea stands still', 'kit', "pkg/kit/src/floats", '- quick * seconds) / w.long', '- quick * 0.0) / w.long', V_SEA),
    ('float: a hull is borne at its middle', 'kit', "pkg/kit/src/floats", 'r.push(at(0.0, heavy * FALLS * volume, 0.0), held)', 'r.pushes(at(0.0, heavy * FALLS * volume, 0.0))', V_HULL),
    ('float: a fin never lets go', 'kit', "pkg/kit/src/floats", 'let gone = eased(within((degrees.abs() - f.lets_go) / 8.0, 0.0, 1.0))', 'let gone: f32 = 0.0', V_FIN),
    ('float: a sail draws into the wind', 'kit', "pkg/kit/src/floats", 'let full = eased(within((from.abs() - 9.0) / 15.0, 0.0, 1.0))', 'let full: f32 = 1.0', V_SAIL),
    ('fly: it is held at the wrong bank', 'kit', "pkg/kit/src/flies", 'within((bank - r.bank()) * k', 'within((r.bank() - bank) * k', V_FLY),
    ('fly: a pilot pulls a wing until it lets go', 'kit', "pkg/kit/src/flies", '* soft - steep * 0.2\n', '* soft\n', V_PILOT),
    ('course: who cuts across gets on', 'kit', "pkg/kit/src/course", '        if j == a.at || l.from(j, p) >= l.from(a.at, p) { break }\n        a.gone += ', '        if j == a.at || a.gone > 9000.0 { break }\n        a.gone += ', V_ALONG),
    ('course: the wrong way is not told', 'kit', "pkg/kit/src/course", 'wrong: a.wrong > 0.5', 'wrong: false', V_ALONG),
    ('course: a bend is taken at any pace', 'kit', "pkg/kit/src/course", 'v[i] = std.f32.min(v[i], root(v[j] * v[j] + 2.0 * brakes', 'v[i] = std.f32.max(v[i], root(v[j] * v[j] + 2.0 * brakes', V_PACE),
    ('effect: what it threw out is dragged along', 'stage', "pkg/stage/src/swarms", 'velocity.sub(g.goes)', 'velocity', V_MOVED),
    ('effect: what fills its box is dragged along', 'stage', "pkg/stage/src/swarms", 'travelled.sub(k3(g.effect.at.sub(home)))', 'travelled', V_MOVED),
    ('effect: it is not turned', 'stage', "pkg/stage/src/swarms", 'velocity: turned_to(b.towards, s.velocity)', 'velocity: s.velocity', V_MOVED),
    ('effect: a leap is taken for a flight', 'stage', "pkg/stage/src/swarms", 'if d.length() < 1.0 { way', 'if d.length() < 9000.0 { way', V_MOVED),
    ('effect: only lamps are moved', 'kit', "pkg/kit/src/lamps", 's.puts.push(Put { lamp: EFFECTS_FROM + i, at, to }); return', 'return', V_NAMED),
    ('effect: a name that nothing has is passed over', 'kit', "pkg/kit/src/say", ' if s.wrong.len() < 4 && !s.wrong.contains(why)', ' if false && !s.wrong.contains(why)', V_NAMED),
    ('road: from place to place it is straight', 'kit', "pkg/kit/src/roads", 'within((angle_between(a, b) / 2.0).ceil(), 1.0, 16.0)', 'within(1.0, 1.0, 16.0)', V_EDGE),
    ('road: it looks down', 'kit', "pkg/kit/src/roads", 'for x in [a, a + 1, a + row, a + 1, a + row + 1, a + row]', 'for x in [a, a + row, a + 1, a + 1, a + row, a + row + 1]', V_EDGE),
    ('road: its picture does not meet itself', 'kit', "pkg/kit/src/roads", 'uvs.push((u, long[r] * fits))', 'uvs.push((u, long[r]))', V_MEETS),
    ('road: a stretch begins as if nothing came before', 'kit', "pkg/kit/src/roads", 'l.before ?? b.scale(2.0).sub(c)', 'b.scale(2.0).sub(c)', V_MEETS),
    ('road: it folds over', 'kit', "pkg/kit/src/roads", 'if place.sub(was).dot(way) < 0.0 { place = was }', '', V_LEANS),
    ('road: it leans out of its bends', 'kit', "pkg/kit/src/roads", 'up * c - left * s', 'up * c + left * s', V_LEANS),
    ('mesh: its bumps are lit as if its picture went along x', 'stage', "pkg/stage/src/dressed", 'if right is .Some(w) { w } else if', 'if', V_ALONG_IT),
    ('load: takes what the app would not', 'live', "pkg/live/src/make", '    s.no_foreign_methods()?\n', '', V_FOREIGN),
    ('course: nobody is kept off', 'kit', "pkg/kit/src/course", '    d.pass = nearer(d.pass, want, dt * 5.0)\n', '    d.pass = 0.0\n', V_DRIVER),
    ('course: nobody is left room', 'kit', "pkg/kit/src/course", 'let wide = 1.35 * o.size', 'let wide = 0.2 * o.size', V_ROOM),
    ('course: they cut across who is beside them', 'kit', "pkg/kit/src/course", '    if by_left != by_right {\n', '    if by_left && by_right {\n', V_ROOM),
    ('course: the line is taken for the middle', 'kit', "pkg/kit/src/course", '    out.aside = off\n', '', V_ROOM),
    ('course: a feint draws them to and fro', 'kit', "pkg/kit/src/course", 'if d.holds <= 0.0 && off.abs() > 0.3', 'if off.abs() > 0.3', V_GUARD),
    ('course: nobody guards', 'kit', "pkg/kit/src/course", 'd.guard = off * who.guards; d.holds = 2.5', 'd.holds = 2.5', V_GUARD),
    ('joint: a hinge has no end', 'play', "pkg/phys/src/joints", 'enable_limit: j.limited, lower_angle: j.low, upper_angle: j.high, enable_spring', 'enable_limit: false, lower_angle: j.low, upper_angle: j.high, enable_spring', V_HELD),
    ('joint: an old number names the next joint', 'play', "pkg/play/src/joined", 'if t & TICK_BITS == number >> 40 { .Some(j) } else { .None }', '.Some(j)', V_HELD),
    ('joint: two that stand are joined', 'play', "pkg/play/src/joined", '!(s.is_loose(a) || s.is_loose(b)) || ', '', V_REFUSED),
    ('joint: a force is given at once', 'play', "pkg/phys/src/world", 'w.inner.apply_force_to_center(id, v3(force), true)?;', 'w.inner.apply_linear_impulse_to_center(id, v3(force.scale(0.016666668)), true)?;', V_FORCE),
    ('shown: a new stuff is not painted', 'stage', "pkg/stage/src/took", '    if a.patterns != b.patterns ||', '    if false ||', F_PAINT),
    ('once: every file has its own dots', 'props', "pkg/props/src/shelf", '{ s.files[k].look.pictures[i].rgba = [] }', '{}', "files with the same pictures"),
    ('once: a refused file takes them with it', 'props', "pkg/props/src/shelf", 's.files.truncate(s.files.len() - 1); s.once_each(); fail', 's.files.truncate(s.files.len() - 1); fail', "a file that is refused takes no picture"),
    ('once: after a fold they lie where they lay', 'props', "pkg/props/src/shelf", '{ s.fold(); s.once_each() }', '{ s.fold() }', "copies for afar wear|a file that is refused takes no picture"),
]

def main():
    word = sys.argv[1] if len(sys.argv) > 1 else ""
    part, parts = map(int, sys.argv[2].split("/")) if len(sys.argv) > 2 else (1, 1)
    # By package, so that each half builds as little anew as can be.
    todo = sorted((p for p in PLANTS if word in p[0]), key=lambda p: p[1])
    todo = todo[len(todo) * (part - 1) // parts:len(todo) * part // parts]
    top, caught = tempfile.mkdtemp(prefix="props-plant-"), 0
    try:
        d = top + "/copy"
        shutil.copytree(".", d, ignore=lambda at, names: [n for n in names if n in (".git", "out", "bin", "private", "site")], symlinks=True)
        for name, package, file, find, put, tests in todo:
            path = f"{d}/{file}.blood"; whole = open(path).read(); why = ""
            if whole.count(find) != 1: ok, why = False, f"NOT PLANTED: its text is there {whole.count(find)} times"
            else:
                open(path, "w").write(whole.replace(find, put))
                keys = [x for t in tests.split("|") for x in ("-k", t)]
                r = subprocess.run(["blood", "test", "pkg/" + package, *keys], cwd=d, capture_output=True, text=True, env=dict(os.environ, BLOOD_NO_VERDICT_CACHE="1"))
                open(path, "w").write(whole)
                out = r.stdout + r.stderr
                ran = re.search(r"executed=(\d+) .*failed=(\d+) .*refused=(\d+)", out)
                ok = bool(ran) and int(ran[1]) >= 1 and int(ran[2]) >= 1 and ran[3] == "0" and ("assert failed" in out or "fail_msg" in out or "fail cases" in out)
                why = "" if ok else "\n".join(out.splitlines()[-12:])
            caught += ok
            print(("caught:   " if ok else "SURVIVED: ") + name + ("\n" + why if why else ""), flush=True)
    finally: shutil.rmtree(top)
    print(f"planted={len(todo)} caught={caught} survived={len(todo) - caught}")
    return 1 if caught < len(todo) else 0

if __name__ == "__main__": sys.exit(main())
