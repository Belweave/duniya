#!/usr/bin/env python3
"""Hold what the reader says of GLB files against what the files declare, read here a second time by other code.

Run from the repository root, after look-at.sh has built its program:
    python3 -I pkg/glb/tools/compare.py FILE.glb ...
One line a file, and a last line that counts. Exit 1 if one differs. The files stay where they are and nothing is written.
"""
import json, re, struct, subprocess, sys

def declared(path):
    b = open(path, "rb").read()
    n = struct.unpack_from("<I", b, 12)[0]
    j = json.loads(b[20:20 + n])
    acc = j.get("accessors", [])
    meshes = []
    for m in j.get("meshes", []):
        for p in m["primitives"]:
            a = acc[p["attributes"]["POSITION"]]
            corners = acc[p["indices"]]["count"] if "indices" in p else a["count"]
            big = {5120: 127, 5121: 255, 5122: 32767, 5123: 65535}.get(a["componentType"], 1) if a.get("normalized") else 1
            # Without normals each triangle gets three points of its own.
            meshes.append((a["count"] if "NORMAL" in p["attributes"] else corners, corners // 3, [v / big for v in a["min"]], [v / big for v in a["max"]]))
    clips = []
    for c in j.get("animations", []):
        inputs = [acc[c["samplers"][k["sampler"]]["input"]] for k in c["channels"]]
        curved = any(s.get("interpolation") == "CUBICSPLINE" for s in c["samplers"])
        clips.append((len(c["channels"]), max(a["max"][0] for a in inputs), None if curved else sum(a["count"] for a in inputs)))
    return dict(meshes=meshes, clips=clips, nodes=len(j.get("nodes", [])), joints=[len(s["joints"]) for s in j.get("skins", [])], pictures=len(j.get("images", [])))

def said(path):
    r = subprocess.run(["bin/look-at", path], capture_output=True, text=True)
    if r.returncode: return None, r.stdout.strip().split("\n")[0]
    nums = lambda s: [float(x) for x in s.split(",")]
    meshes = [(int(m[1]), int(m[2]), nums(m[3]), nums(m[4])) for m in re.finditer(r'^mesh .*? points=(\d+) triangles=(\d+) low=(\S+) high=(\S+)', r.stdout, re.M)]
    clips = [(int(m[2]) + int(m[3]), float(m[1]), int(m[4])) for m in re.finditer(r'^clip .*? seconds=(\S+) tracks=(\d+) morph_tracks=(\d+) keys=(\d+)', r.stdout, re.M)]
    g = lambda k: int(re.search(rf"^in it:.* {k}=(\d+)", r.stdout, re.M)[1])
    return dict(meshes=meshes, clips=clips, nodes=g("nodes"), joints=[int(x) for x in re.findall(r"^skeleton .*? joints=(\d+)", r.stdout, re.M)], pictures=g("pictures")), r.stdout.count("\nwarning")

def near(a, b): return all(abs(x - y) <= 1e-5 * max(1, abs(x), abs(y)) for x, y in zip(a, b))
def differs(want, got):
    out = [k for k in ("nodes", "joints", "pictures") if want[k] != got[k]]
    if len(want["meshes"]) != len(got["meshes"]): return out + ["meshes"]
    for i, (w, g) in enumerate(zip(want["meshes"], got["meshes"])):
        if w[:2] != g[:2]: out.append(f"mesh {i} counts {w[:2]} and {g[:2]}")
        if not near(w[2], g[2]) or not near(w[3], g[3]): out.append(f"mesh {i} bounds {w[2:]} and {g[2:]}")
    if len(want["clips"]) != len(got["clips"]): return out + ["clips"]
    for i, (w, g) in enumerate(zip(want["clips"], got["clips"])):
        if w[0] != g[0] or not near([w[1]], [g[1]]) or (w[2] is not None and w[2] != g[2]): out.append(f"clip {i} {w} and {g}")
    return out

bad = 0
for path in sys.argv[1:]:
    want, (got, more) = declared(path), said(path)
    out = [f"refused: {more}"] if got is None else differs(want, got)
    bad += bool(out)
    m = want["meshes"]
    print(("DIFFERS " if out else "same    ") + path.rsplit("/", 1)[-1] + f" | meshes {len(m)} points {sum(x[0] for x in m)} triangles {sum(x[1] for x in m)} nodes {want['nodes']} joints {want['joints']} pictures {want['pictures']} clips {len(want['clips'])}" + (f" warnings {more}" if got else "") + "".join("\n    " + x for x in out))
print(f"files={len(sys.argv) - 1} same={len(sys.argv) - 1 - bad} differ={bad}")
sys.exit(bad > 0)
