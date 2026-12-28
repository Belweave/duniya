#!/usr/bin/env python3
"""Plant one fault at a time in what a new game stands on (pkg/kit, the parts of pkg/stage that make a place of it, and `duniya new`), and show that
the named test catches it. Only for what matters: a level that is none, a world that a light changes, a start in a wall, a picture from where the
player is not, a lamp that is not turned down, feet that slide, a hash that forgets a field, a file written over, a path cut in two.

Run from the repository root:  python3 pkg/kit/tools/plant.py [--trial] [WORD]
With WORD, only the plants whose name contains it. With --trial, those that only the built program shows (pkg/kit/tools/try.sh): two minutes or three
each, for each is a build. A plant is caught only if the test it names failed. Exit 1 if one survives. Each file is put back whatever happens."""
import os, subprocess, sys

ENV = dict(os.environ, BLOOD_NO_VERDICT_CACHE="1")
K, S, C, D = "pkg/kit/src/", "pkg/stage/src/", "pkg/cli/src/", "pkg/daemon/src/"
NONE = "a level that nobody could stand in is refused, and the words name the piece"
WORLD = "a level becomes a world: the same twice, each piece where it was said, and a start inside a wall is refused"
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
PLANTS = [
    ("two pieces may have one name", K + "level.blood", "if !p.name.is_empty() && l.pieces[k].name == p.name {", "if false {", "pkg/kit", NONE),
    ("a slab with its corners the wrong way round is taken", K + "level.blood", "if !is_size(p.half) {", "if false {", "pkg/kit", NONE),
    ("a line stays for ever", K + "say.blood", "if s.left > 0 { s.left -= 1 }", "", "pkg/kit", LINE),
    ("a prompt stays when nobody offers it", K + "say.blood", "    s.prompt = .None\n    s.dims.clear()", "    s.dims.clear()", "pkg/kit", LINE),
    ("a state's hash forgets what is in it", K + "do.blood", "api.mix_text(api.HASH_START, std.json.encode(g))", "api.mix(api.HASH_START, std.json.encode(g).len())", "pkg/kit", "a field that is added to a state changes its hash without being named"),
    ("one may begin inside a wall", S + "place.blood", "THICK * 0.9, camera.v3(0.0, 0.002, 0.0)) < 1.0 { fail", "THICK * 0.9, camera.v3(0.0, 0.002, 0.0)) < 0.0 { fail", "pkg/stage", WORLD),
    ("a lamp is a thing of the world", S + "place.blood", "    room.light = light_of(light)\n", "    room.light = light_of(light)\n    room.world.tick += light.lamps.len()\n", "pkg/stage", WORLD),
    ("a table is a roof", S + "roofs.blood", "under > ground + HEADROOM", "under > ground", "pkg/stage", ROOFS),
    ("a beam is a roof", S + "roofs.blood", "NARROWEST { return .None }", "0.0 { return .None }", "pkg/stage", ROOFS),
    ("what moves is a roof", S + "roofs.blood", "if !(p.kind is .Still || p.kind is .Air) { return .None }", "", "pkg/stage", ROOFS),
    ("the smallest roofs stay and not the largest", S + "roofs.blood", "if found[i].1 < found[least].1 { least = i }", "if found[i].1 > found[least].1 && found[i].1 < 1.0e29 { least = i }", "pkg/stage", MOST),
    ("a roof lies flat however it leans", S + "roofs.blood", "let q = kit.turn_of(p.turn)", "let q = kit.turn_of(kit.at(0.0, p.turn.y, 0.0))", "pkg/stage", LIES),
    ("a mark is drawn", S + "place.blood", "seen: !(p.kind is .Mark)", "seen: true", "pkg/stage", WORLD),
    ("a crate has the weight of its size and not the one it was given", S + "place.blood", "{ kg / volume } else { 1000.0 }", "{ 1000.0 + 0.0 * kg / volume } else { 1000.0 }", "pkg/stage", WORLD),
    ("a lamp that the game turns down burns on", S + "lit.blood", "        lamps[i].colour = lamps[i].colour.scale(k)\n", "", "pkg/stage", FRAME),
    ("a second place is put behind the first on the chip", S + "lit.blood", "    gfx.Frames.clear()\n", "", "pkg/stage", FRAME),
    ("the picture is taken from where the player was", S + "run.blood", "    let _ = try sim.phase_snapshot(mut r.room.world)\n", "", "pkg/stage", THERE),
    ("a foot that is down goes along with the body", S + "gait.blood", "    let z = long * (0.5 - k)\n", "    let z = long * 0.4 * (0.5 - k)\n", "pkg/stage", FEET),
    ("cloth can be made to lie there and be pushed", K + "shapes.blood", ".Cloth { .. } => if !(p.kind is .Air) {", ".Cloth { .. } => if false {", "pkg/kit", SHAPES),
    ("a lamp and an effect may have one name", K + "light.blood", "if !e.name.is_empty() && l.place_of(e.name) != .Some(EFFECTS_FROM + i) {", "if false {", "pkg/kit", BEGUN),
    ("an effect that waits begins by itself", S + "mood.blood", "if e.waits { 0.0 } else { 1.0 }", "1.0", "pkg/stage", WAITS),
    ("what the game begins jumps from tick to tick", S + "mood.blood", "    was + (now - was) * t\n", "    now + 0.0 * was * t\n", "pkg/stage", WAITS),
    ("a dawn never comes", S + "mood.blood", "let by_itself = if c.over > 0.0 {", "let by_itself = if c.over > 0.0 && false {", "pkg/stage", "a dawn comes by itself in its seconds"),
    ("each of forty bowls has a mesh of its own", S + "dressed.blood", "let solid = found(m.solids, key) ??", "let solid = found(m.solids, key + place) ??", "pkg/stage", FORTY),
    ("a pattern darkens what it lies on", S + "dressed.blood", "base: over_mean(plain.base, m.means[k.to_u64()])", "base: plain.base", "pkg/stage", WHOLE),
    ("a lantern stays when its lamp swings", S + "dressed.blood", "gfx.Place { position: from.add(q.turn(p.position.sub(from)))", "gfx.Place { position: from.add(p.position.sub(from))", "pkg/stage", SWINGS),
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
    ("a changed level is swapped in as if it were the same", D + "scene.blood", "if level_mark(said.level) != s.mark {", "if false {", "another level begins the place anew, and says so"),
    ("a changed lamp is not taken", D + "scene.blood", "    s.shown[0].room.light = stage.light_of(said.light)\n", "", "the picture is another one"),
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
