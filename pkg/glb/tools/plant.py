#!/usr/bin/env python3
"""Plant one fault at a time and show that the named test catches it.

Run from the repository root:  python3 pkg/glb/tools/plant.py [WORD]
With WORD, only the plants whose name contains it. Everything happens in copies under a temporary folder, two at a time, for the machine is shared: this
tree is not touched. A plant is caught only if the test it names is what failed. The last line counts; exit 1 if one survives.
"""
import concurrent.futures, os, queue, re, shutil, subprocess, sys, tempfile

BITS = "a brought model has the same bits on every machine"
CHARGED = "what a file asks for is charged before it is taken, and no more than allowed is taken"
SMALL = "a small file cannot ask for much, whichever way it asks"
WHOLE = "one of everything comes out as it went in"
AWKWARD = "strips, values put right, small numbers, moved pictures, matrices and curves are worked out"
TOLD = "every extension that is not read is told, known by name or not, wherever it stands"
REFUSED = "what cannot be read is refused with a code, a place and what to do"
DAMAGE = "a damaged file never traps and never takes more than allowed"
WAYS = "pictures that lie in two ways have two lists of coordinates, and a third way is told"
J = "judge: "
SOUND = J + "a sound thing is sound"
FAULTY = J + "inside out, open to the side"
NUMBERS = J + "numbers that are none"
RIGHT = J + "what is right for a room"
PAIR = J + "a pair that cannot be seen"
PAINT = J + "the picture and the paint"
HANGS = J + "what hangs"
SLOW = J + "a small file that shows"
# (what the fault is, file, text to find, text to put, what must catch it)
PLANTS = [
    ("points are not charged for", "access", "    charge(mut r, a.count * a.width * 4, by)?\n    let out: Vec<f32>", "    let out: Vec<f32>", SMALL),
    ("corners are not charged for", "access", "    charge(mut r, a.count * a.width * 4, by)?\n    let out: Vec<u32>", "    let out: Vec<u32>", SMALL),
    ("the JSON is not charged for", "read", "    charge(mut r, json_cost(json), At {})?\n", "", "the JSON is charged for before it is read"),
    ("a name is charged once and not for each part", "parts", "MESH_BYTES + name.len()", "MESH_BYTES", SMALL),
    ("a picture's dots are not charged for", "read", "    charge(mut r, dots * 4, at)?\n", "", CHARGED),
    ("what a decoder holds is not charged for", "read", "    charge(mut r, work, at)?\n", "    r.left += work\n", CHARGED),
    ("a morph without data is not charged for", "parts", "            charge(mut r, n * 12, at)?\n            q.pos", "            q.pos", SMALL),
    ("flat triangles are not charged for", "parts", "        charge(mut r, g.idx.len() * each, at)?\n", "", CHARGED),
    ("a curve's keys are not charged for", "scene", "    charge(mut r, all * (width + 1) * 4, at)?\n", "", CHARGED),
    ("the joints of a skin are not charged for", "scene", "256 + named + joints * 68", "256 + named", CHARGED),
    ("an object may be as wide as it likes", "read", "            if keys.len() > MAX_NAMES { fail wide(if in_list", "            if false { fail wide(if in_list", "the JSON is charged for before it is read"),
    ("an extension inside a part is passed over", "read", 'if keys[k] == "extensions" { note_extensions(values[k], key, i, in_list, mut seen, mut more)? } else {', 'if keys[k] == "extensions" {} else {', TOLD),
    ("an extension that is only declared is passed over", "read", 'if !must && !listed(READ, name) {', 'if false {', TOLD),
    ("a required extension that is not read is let through", "read", "if must && !listed(READ, name) {", 'if must && name.contains("draco") {', REFUSED),
    ("a view may end past its buffer", "access", "if start + len > b.len() {", "if start > b.len() {", DAMAGE),
    ("numbers may lie past their view", "access", "offset + s * (count - 1) + tight > len {", "offset + s * (count - 1) > len {", REFUSED),
    ("a corner may name a vertex that is not there", "parts", "if i.to_u64() >= n { fail", "if i.to_u64() > n { fail", REFUSED),
    ("small numbers lose their sign", "access", "if v < all * 0.5 { v } else { v - all }", "v", "signed small numbers keep their sign"),
    ("a value put right goes to the wrong place", "access", "fill(r.buffers[s.value_buffer], Accessor { at: s.value_at + j * s.value_stride, ..a }, to, 1,", "fill(r.buffers[s.value_buffer], Accessor { at: s.value_at + j * s.value_stride, ..a }, 0, 1,", AWKWARD),
    ("every other triangle of a strip is inside out", "parts", "(raw[i + 1], raw[i], raw[i + 2])", "(raw[i], raw[i + 1], raw[i + 2])", AWKWARD),
    ("the edges of a picture are the wrong way about", "read", '"wrapS", by)?', '"wrapT", by)?', WHOLE),
    ("the clear coat's roughness is lost", "read", '"clearcoatRoughnessFactor"', '"clearcoatRoughness"', WHOLE),
    ("the second coordinates are the first again", "parts", 's.uv2 = attribute(p, "TEXCOORD_$second_set", at)?', "s.uv2 = s.uv", WHOLE),
    ("a turned picture is turned the other way", "read", "b: sin * s[1], c: -(sin * s[0])", "b: -(sin * s[1]), c: sin * s[0]", WAYS),
    ("a third way of lying is not told", "read", "                if !second { warn(", "                if false { warn(", WAYS),
    ("a mirrored tangent loses its side", "parts", 'mend(mut r, mut g.tan, 0.0, "tangents", at)', 'for f in mut g.tan { f = f.abs() }', WHOLE),
    ("a joint past the skin is let through", "scene", "if top[k].to_u64() >= have {", "if top[k].to_u64() > have {", "a mesh finds its joints in its skin, or is refused; without a skin it is rigid"),
    ("the weakest joints are kept", "parts", "if w > best && w.is_finite()", "if (best == 0.0 || w < best) && w > 0.0 && w.is_finite()", "of more than four joints the strongest four are kept"),
    ("what the scene does not hold is shown", "scene", "m.nodes[i].shows = 0; hidden += 1", "hidden += 1", "what the shown scene does not hold shows nothing, and that is told"),
    ("a mended number is not told", "parts", "    if bad > 0 { warn(", "    if false { warn(", "a position that is no number is refused, other numbers that are none are mended and told"),
    ("false bounds are not told", "parts", "(p - l[c]).abs() > slack || (q - h[c]).abs() > slack", "false", "declared bounds that are not those of the points are told"),
    ("the last bit of a turn is another", "vec", "Quat { x: q.x / l, y: q.y / l, z: q.z / l, w: q.w / l }", "Quat { x: q.x * (1.0 / l), y: q.y * (1.0 / l), z: q.z * (1.0 / l), w: q.w * (1.0 / l) }", BITS),
    (J + "points of one place stay apart", "solid", "sub(q).length_sq() <= eps * eps && j < best", "sub(q).length_sq() < 0.0 && j < best", SOUND),
    (J + "a coarse neighbour is not joined to a fine one", "judge", "if f.s.rims().len() < STITCHED {", "if false {", J + "a fine neighbour"),
    (J + "a triangle that is there twice is kept", "solid", "        if j != NO_INDEX {\n            twice", "        if false {\n            twice", HANGS),
    (J + "what looks inwards is not told", "judge", "    if wrong.len() > 0 {", "    if false {", FAULTY),
    (J + "a lining counts as inside out", "judge", "        if !bare { continue }\n", "", RIGHT),
    (J + "an inner wall counts as inside out", "judge", "        if !bare { continue }\n", "", SOUND),
    (J + "a sky counts as inside out", "judge", "size().length() > size * 0.98 { room", "size().length() > size * 9.8 { room", RIGHT),
    (J + "a leaf counts as a hole", "judge", "if q.gape > q.area * 0.25 || q.full() < 0.01 || f.both(q)", "if f.both(q)", RIGHT),
    (J + "both sides are drawn, and it is told all the same", "joined", "both: k.double_sided || clear", "both: false", RIGHT),
    (J + "a hole is not told", "judge", "    if bad.len() > 0 {\n", "    if false {\n", FAULTY),
    (J + "what is open underneath counts as a hole", "judge", "normalize_or_zero().y < -0.7", "normalize_or_zero().y < -7.0", RIGHT),
    (J + "a toy is held to the size of the thing", "judge", "known is .Some(q) && !toy", "known is .Some(q)", RIGHT),
    (J + "centimetres are taken for inches", "judge", "        if o < off {", "        if o < off && best == k {", FAULTY),
    (J + "z up is not seen", "judge", "    if lies { r.note", "    if false { r.note", FAULTY),
    (J + "numbers that are none are let through", "judge", "    if m.problem() is .Some(t) {", "    if m.problem() is .Some(t) && t.len() > 900 {", NUMBERS),
    (J + "a place that is none is let through", "judge", "if !p.is_finite() {", "if false {", NUMBERS),
    (J + "a pair in one plane is not told", "clash", "if area <= 0.0 || gap > near ||", "if true ||", FAULTY),
    (J + "a pair under the feet is told", "clash", "(normal[i].y < -0.6 && at.y < floor)", "false", PAIR),
    (J + "a pair that nobody sees is told", "clash", "if tree.sky(q, near, mut w) {", "if true {", PAIR),
    (J + "two shades of one colour are told", "clash", " || f.ink[i].shade_of(f.ink[j])", "", PAIR),
    (J + "the picture of a surface is not looked at", "clash", "        color = color.mul(q)\n", "", PAINT),
    (J + "what is cut out is told", "clash", "gone: k.alpha is .Mask && alpha < k.cutoff", "gone: false", PAINT),
    (J + "a mirrored picture is not", "clash", "if t > 1.0 { 2.0 - t } else { t }", "t - std.f32.floor(t)", PAINT),
    (J + "the paint of the points is not looked at", "clash", "        color = color.mul(s.scale(1.0 / 3.0))\n", "", PAINT),
    (J + "bodies that cross do not touch", "touch", "len, true, mut w).0 >= 0.0 { return true }", "len, true, mut w).0 >= 9.0e9 { return true }", HANGS),
    (J + "what hangs is not told", "judge", "    if air.len() > 0 { r.notes", "    if false { r.notes", HANGS),
    (J + "what is hidden is not told", "judge", "    if lost.len() > 0 {", "    if false {", HANGS),
    (J + "a skin is judged as it lies in the file", "joined", "let skinned = bones.len() > 0 && g.joints.len() > 0\n    for i in 0..g.vertex_count() { f.s", "let skinned = false\n    for i in 0..g.vertex_count() { f.s", J + "a skinned mesh"),
    (J + "a mirror turns a body inside out", "joined", "let turned = g.vertex_count() > 0 &&", "let turned = false &&", J + "a skinned mesh"),
    (J + "one mesh may be shown a million times", "judge", "    if tris > JUDGED {", "    if false {", SLOW),
    (J + "steps have no end", "tree", "    if w.left == 0 { return false }\n    w.left -= 1\n", "", SLOW),
    (J + "a tree grows as deep as it likes", "tree", "wide > 0.0 && k.1 < DEEP", "wide > 0.0", "tree: rays"),
    (J + "the nearer box is thrown away", "tree", "if t.enter(k, o, inv, far) < 0.0 { continue }\n        if t.count[k] == 0 {\n            let c", "if t.enter(k, o, inv, far) <= 0.0 { continue }\n        if t.count[k] == 0 {\n            let c", "tree: rays"),
]

def copy_to(d):
    os.makedirs(d + "/pkg")
    for p in ("core", "glb"): shutil.copytree("pkg/" + p, f"{d}/pkg/{p}")
    # Only what this package needs: an entry that nobody in the copy uses is refused.
    image = re.search(r'    LockedDep \{\n      name: "image"\n.*?\n    \}\n', open("package.lock").read(), re.S)[0]
    open(d + "/package.lock", "w").write("Lock {\n  deps: [\n" + image + "  ]\n}\n")
    pin = re.search(r'toolchain: "[^"]+"', open("workspace.blood").read())[0]
    open(d + "/workspace.blood", "w").write('Workspace {\n    members: ["pkg/*"]\n    ' + pin + "\n}\n")

def run(d, test):
    # The named test alone: what else would fail is not asked.
    r = subprocess.run(["blood", "test", "pkg/glb", "-k", test], cwd=d, capture_output=True, text=True, env=dict(os.environ, BLOOD_NO_VERDICT_CACHE="1"))
    return r.stdout + r.stderr

def one(free, plant):
    name, file, find, put, test = plant
    d = free.get()
    path = f"{d}/pkg/glb/src/{file}.blood"
    whole = open(path).read()
    try:
        if whole.count(find) != 1: return name, False, f"NOT PLANTED: its text is there {whole.count(find)} times"
        open(path, "w").write(whole.replace(find, put))
        out = run(d, test)
        ran = re.search(r"executed=(\d+) .*failed=(\d+) .*refused=(\d+)", out)
        ok = bool(ran) and ran[1] == "1" and ran[2] == "1" and ran[3] == "0"
        return name, ok, "" if ok else "\n".join(out.splitlines()[-12:])
    finally:
        open(path, "w").write(whole)
        free.put(d)

def main():
    word = sys.argv[1] if len(sys.argv) > 1 else ""
    todo = [p for p in PLANTS if word in p[0]]
    top, caught = tempfile.mkdtemp(prefix="glb-plant-"), 0
    try:
        free = queue.Queue()
        for i in range(2): copy_to(f"{top}/{i}"); free.put(f"{top}/{i}")
        r = subprocess.run(["blood", "test", "pkg/glb"], cwd=f"{top}/0", capture_output=True, text=True)
        out = r.stdout + r.stderr
        if r.returncode or " failed=0 " not in out or " refused=0" not in out: print("RED: the tests do not pass without a fault\n" + out[-2000:]); return 1
        with concurrent.futures.ThreadPoolExecutor(2) as pool:
            for name, ok, why in pool.map(lambda p: one(free, p), todo):
                caught += ok
                print(("caught:   " if ok else "SURVIVED: ") + name + ("\n" + why if why else ""), flush=True)
    finally:
        shutil.rmtree(top)
    print(f"planted={len(todo)} caught={caught} survived={len(todo) - caught}")
    return 1 if caught < len(todo) else 0

sys.exit(main())
