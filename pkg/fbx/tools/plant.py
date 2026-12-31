#!/usr/bin/env python3
"""Plant one fault at a time in the FBX reader and in the layer that gives it to a level, and show that the named test catches it.

Run from the repository root:  python3 pkg/fbx/tools/plant.py [WORD]
With WORD, only the plants whose name contains it. Everything happens in copies under a temporary folder, two at a time, for the machine is shared: this
tree is not touched. A plant is caught only if the test it names is what failed. The last line counts; exit 1 if one survives.
"""
import concurrent.futures, os, queue, re, shutil, subprocess, sys, tempfile
from pathlib import Path

UPRIGHT = "the same figure from every program stands upright"
PLACED = "rotation orders, pre- and post-rotation, pivots and offsets place a node as the format says"
OFFSET = "the offset of a mesh moves the mesh and not what hangs below its node"
CUT = "polygons of every shape are cut without overlap"
SAID = "what was turned into something else is said, and a GLB that was kept says it again"
PAINTS = "materials: Phong, Lambert, PBR names of other programs, pictures inside, beside and missing"
DAMAGE = "damaged bytes give an answer or a refusal with a place and a next step, never a trap"
SKIN = "a skin: bones, bind pose, more than four weights, points without any, bones that nothing points to"
LAYERS = "layers of a take lie over each other"
NAMES = "a take called after who moves in it has its own name"
RESTS = "a take that rests is a clip as well, as long as it was"
GIVES = "a take that rests gives way to one of its name that moves"
UNPACKED = "packed normals that many nodes unpack are counted"
DOT = "one polygon with a great many corners in one point is no work"
SLIDER = "a slider with a great many shapes is no work"
CROWD = "a file of nothing but small nodes is held against the memory"
BITS = "the same FBX gives the same GLB to the bit on every machine"
CAR = "a car as FBX is the car as GLB"
ELL = "nodes in nodes, polygons of six corners, two surfaces, a picture and painted corners"
ARM = "an arm with a skin and two takes stands and moves the same"
FACE = "a face with two shapes grows the same"
FOUND = "a picture is found beside the FBX, in the folders people use, and by no path of another machine"
CAME = "a picture that came, went or was changed gives the FBX another stamp"
HANDED = "an FBX of a folder is read as a GLB, everything else as it is"
F, B = "fbx", "bring"
# (what the fault is, package, file, text to find, text to put, what must catch it)
PLANTS = [
    ("the unit is not read", F, "scene", "a.unit = if k > 1.0e-6 && k < 1.0e9 { k * 0.01 } else { 0.01 }", "a.unit = 0.01", UPRIGHT),
    ("the sign of an axis is not read", F, "scene", '''if s.setting("${name}Sign", 1.0) < 0.0 { a.sign[i] = -1.0 }''', "", UPRIGHT),
    ("a left hand is not seen", F, "scene", "a.hand = if turned.size() < 0.0 { -1.0 } else { 1.0 }", "a.hand = 1.0", SAID),
    ("a mirrored face keeps its order", F, "mesh", "g.idx.push(if mirrored { z } else { y })\n                g.idx.push(if mirrored { y } else { z })", "g.idx.push(y)\n                g.idx.push(z)", UPRIGHT),
    ("a face that is a hole is closed", F, "mesh", "open.data[x] != 0.0 { tally.holes += 1; continue }", "open.data[x] != 0.0 { tally.holes += 1 }", SAID),
    ("a layer's second list is passed over", F, "mesh", '!= "Direct" { l.idx =', '== "nothing" { l.idx =', ELL),
    ("pictures stand on their heads", F, "mesh", "1.0 - fine(uv.data[x * 2 + 1], 1.0)", "fine(uv.data[x * 2 + 1], 1.0)", ELL),
    ("painted colours are taken as they stand", F, "mesh", "if i % 4 != 3 { g.color[i] = from_srgb(std.f32.max(g.color[i], 0.0)) }", "", ELL),
    ("the weakest bones are kept", F, "skin", "if k.weights[c] < k.weights[low] { low = c }", "if k.weights[c] > k.weights[low] { low = c }", SKIN),
    ("a take keeps the name of who moves in it", F, "moves", "(often.lookup(plain[i]) ?? 0) == 1", "false", ARM),
    ("two takes have one name", F, "moves", "(often.lookup(plain[i]) ?? 0) == 1", "true", NAMES),
    ("a take that rests is dropped", F, "moves", "clip.tracks = rest\n", "return\n", RESTS),
    ("a take that holds has no length", F, "moves", "clip.tracks[0].times.push(clip.duration)", "clip.tracks[0].times.push(0.0)", RESTS),
    ("a take that rests keeps its name from one that moves", F, "moves", "if resting && same > 1 {", "if false {", GIVES),
    ("a mesh that many nodes show is not counted again", F, "mesh", "    w.left -= cost\n", "", UNPACKED),
    ("every corner asks every other in its point", F, "mesh", "for i in a..std.num.min(b, a + 256) {", "for i in a..b {", DOT),
    ("every shape of a slider asks all others at every moment", F, "moves", "d.share(stops, p, h)", "d.at(p, h)", SLIDER),
    ("a missing picture is not told", F, "paint", 'u.r.warn(called("picture", last), "it lies neither', 'let _ = ("", "it lies neither', PAINTS),
    ("a picture with bytes behind its end goes on so", F, "paint", "    if png { let _ = mend(mut data) }\n", "", CAME),
    ("what was said is not in the GLB", F, "write", 'maker: "Duniya, from FBX", said: u.r.said.clone(), left', 'maker: "Duniya, from FBX", left', SAID),
    ("a node may end past the file", F, "tree", "if end > top.end || end < body || size > end - body {", "if end < body || size > end - body {", DAMAGE),
    ("nodes are not charged for", F, "tree", "    r.charge(96)?\n", "", CROWD),
    ("a picture is looked for above the game's folder", B, "bring", 'p != ".." && ', "", FOUND),
    ("an FBX has the stamp of its own file alone", B, "bring", "        for w in wants { b.push_u64_le(", "        for w in wants { let _ = (", CAME),
    ("a GLB called .fbx is read as an FBX", B, "bring", '|| raw.len() >= 4 && raw[0..4] == b"glTF" ', "", HANDED),
    ("pictures beside it are not looked for", B, "bring", "let .Some(at) = place_of(name, w) else { continue }", "let .Some(at) = Option<str>.None else { continue }", CAME),
]


def copies(d):
    """The packages that these two stand on, and no others."""
    have = {re.search(r'^\s*name:\s*"([^"]+)"', p.read_text(), re.M)[1]: p.parent for p in [*Path("pkg").glob("*/package.blood"), *Path("vendor").glob("*/pkg/*/package.blood")]}
    todo, used, blood = ["bring", "fbx"], {}, set()
    while todo:
        n = todo.pop()
        if n in used or n in blood: continue
        if n not in have: blood.add(n); continue
        used[n] = have[n]
        todo += re.findall(r'Dep\s*\{\s*name:\s*"([^"]+)"', re.sub(r"//.*", "", (have[n] / "package.blood").read_text()))
    for f in used.values(): shutil.copytree(f, d / f, ignore=shutil.ignore_patterns("program", "out", "tools"))
    # Only what these need: an entry that nobody in the copy uses is refused.
    locked = [re.search(r'    LockedDep \{\n      name: "' + n + r'"\n.*?\n    \}\n', Path("package.lock").read_text(), re.S) for n in sorted(blood)]
    (d / "package.lock").write_text("Lock {\n  deps: [\n" + "".join(m[0] for m in locked if m) + "  ]\n}\n")
    pin = re.search(r'toolchain: "[^"]+"', Path("workspace.blood").read_text())[0]
    (d / "workspace.blood").write_text("Workspace {\n    members: [\n" + "".join(f'        "{f}",\n' for f in used.values()) + "    ]\n    " + pin + "\n}\n")


def tested(d, *words):
    r = subprocess.run(["blood", "test", *words], cwd=d, capture_output=True, text=True, env=dict(os.environ, BLOOD_NO_VERDICT_CACHE="1"))
    return r.stdout + r.stderr


def one(free, plant):
    name, package, file, find, put, test = plant
    d = free.get()
    path = d / f"pkg/{package}/src/{file}.blood"
    whole = path.read_text()
    try:
        if whole.count(find) != 1: return name, False, f"NOT PLANTED: its text is there {whole.count(find)} times"
        path.write_text(whole.replace(find, put))
        where = "pkg/bring" if test in (CAR, ELL, ARM, FACE, FOUND, CAME, HANDED) else "pkg/fbx"
        out = tested(d, where, "-k", test)
        ran = re.search(r"executed=(\d+) .*failed=(\d+) .*refused=(\d+)", out)
        ok = bool(ran) and ran[1] == "1" and ran[2] == "1" and ran[3] == "0"
        return name, ok, "" if ok else "\n".join(out.splitlines()[-12:])
    finally:
        path.write_text(whole)
        free.put(d)


def main():
    word = sys.argv[1] if len(sys.argv) > 1 else ""
    todo = [p for p in PLANTS if word in p[0]]
    top, caught = Path(tempfile.mkdtemp(prefix="fbx-plant-")), 0
    try:
        free = queue.Queue()
        for i in range(2): (top / str(i)).mkdir(); copies(top / str(i)); free.put(top / str(i))
        out = tested(top / "0", "pkg/fbx", "pkg/bring")
        if " failed=0 " not in out or " refused=0" not in out: print("RED: the tests do not pass without a fault\n" + out[-2000:]); return 1
        with concurrent.futures.ThreadPoolExecutor(2) as pool:
            for name, ok, why in pool.map(lambda p: one(free, p), todo):
                caught += ok
                print(("caught:   " if ok else "SURVIVED: ") + name + ("\n" + why if why else ""), flush=True)
    finally:
        shutil.rmtree(top)
    print(f"planted={len(todo)} caught={caught} survived={len(todo) - caught}")
    return 1 if caught < len(todo) else 0


sys.exit(main())
