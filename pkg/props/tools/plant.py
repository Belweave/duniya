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
# (what the fault is, package, file, text to find, text to put, what must catch it)
PLANTS = [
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
    ("wet: two of one file are wet alike", "stage", S_PARTS, "s.brought[n][i].material = mine", "s.materials[from.to_u64()] = s.materials[mine.to_u64()]", RAIN),
    ("long: an animal is its rest's triangles", "props", SHAPE, "(asked is .ByRule && b.jointed) { return b.long", "(asked is .ByRule && false) { return b.long", LONG),
    ("long: its slab is as wide as it is long", "props", SHAPE, "let half = std.f32.max(if along_x { wide_x } else { wide_z }, r)", "let half = r", LONG),
    ("swap: the parts a game moves are not told", "stage", "pkg/stage/src/took", 'if p.model is .Some(m) { for n in m.parts {', 'if p.model is .Some(m) && m.parts.is_empty() { for n in m.parts {', TOLD),
    ("swap: what of a model is another is not told", "stage", "pkg/stage/src/took", 'if x == "model" {', 'if x == "mode" {', TOLD),
    ("a log does not say with which models", "walk", WITH, '["${f.hash} ${f.name}" for f in r.shelf.files]', "[]", R_MARK),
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
