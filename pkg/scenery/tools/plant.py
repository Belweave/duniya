#!/usr/bin/env python3
"""Plant one fault at a time in pkg/scenery's shapes, surfaces, kept pictures and effects, and show that the named test catches it. What the
effects' pools do on the chip is held by pkg/gfx/tools/plant.py.

Run from the repository root:  python3 pkg/scenery/tools/plant.py [WORD]
The runner is pkg/cli/tools/planting.py. Exit 1 if a fault survives; the tree is left as it was.
"""
import os, sys

sys.dont_write_bytecode = True
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", "cli", "tools"))
import planting

TURNS = "every shape turns its triangles the way its normals point, and every point has a normal and a tangent of one metre and a place on a picture"
BOX = "a rounded box is as large as it was asked to be, and none of its edges is sharp"
PIPE = "a pipe is as thick all along as it was asked to be, round corners too"
KIT = "a kit lays a shape where it is put and turned, on the mesh of its material, and strews the same way twice"
SEAM = "every surface meets itself at its picture's sides, and is not one flat colour"
KEPT = "a surface that was painted is taken from the folder the next time, and painted again when the file is broken or the rule was changed"
SAME = "an effect is the same again for the same place and time, and another a tick later"
NONE = "an effect with no weight is dark and has nothing in it, and all of them together are within what a frame can hold"
FLAME = "a flame's light wavers about 1, never by a third and more, with no jump, and two fires do not waver together"

PLANTS = [
    ("a box's sides are seen from inside", "shapes.blood",
     "let (a, b, c, d) = (base + j * 6 + i, base + j * 6 + i + 1, base + (j + 1) * 6 + i + 1, base + (j + 1) * 6 + i)", "let (a, d, c, b) = (base + j * 6 + i, base + j * 6 + i + 1, base + (j + 1) * 6 + i + 1, base + (j + 1) * 6 + i)", "test", TURNS),
    ("a box's edges are sharp", "shapes.blood",
     "            s.normals.push(n)\n            s.tangents.push(along)\n            s.uvs.push([a, b])", "            s.normals.push(out)\n            s.tangents.push(along)\n            s.uvs.push([a, b])", "test", BOX),
    ("a pipe is thicker than it was asked to be", "shapes.blood",
     "s.points.push(path[k].add(out.scale(r)))", "s.points.push(path[k].add(out.scale(r * 1.02)))", "test", PIPE),
    ("a shape that is turned keeps its place", "scenery.blood",
     "k.batches[m].points.push(q.turn(p).add(at))", "k.batches[m].points.push(p.add(at))", "test", KIT),
    ("a brick wall does not meet itself", "surfaces.blood", "laid(u, v, 6.0, 18.0, 0.5)", "laid(u, v, 6.5, 18.0, 0.5)", "test", SEAM),
    ("a floor of slabs does not meet itself", "surfaces.blood", "laid(u, v, 4.0, 4.0, 0.5)", "laid(u, v, 4.5, 4.0, 0.5)", "test", SEAM),
    ("a kept picture is taken whatever its rule paints now", "kept.blood",
     "const PROBES: u32 = 256", "const PROBES: u32 = 0", "test", KEPT),
    ("a kept picture is taken though a bit of it is broken", "kept.blood",
     "<< 32 != sum { return .None }", "<< 32 != sum && false { return .None }", "test", KEPT),
    ("a fire's lamp does not move with the time", "effects.blood",
     "let k = flicker(seconds, how.seed)", "let k = flicker(0.0 * seconds, how.seed)", "test", SAME),
    ("rain does not fall", "effects.blood",
     "look: .Drops, within: .AroundCamera { half: gfx.v3(half, half * 0.7, half) }, count, weight: k, velocity: way, travelled: way.scale(seconds)", "look: .Drops, within: .AroundCamera { half: gfx.v3(half, half * 0.7, half) }, count, weight: k, velocity: way, travelled: way.scale(3.25)", "test", SAME),
    ("a fire that is out still gives light", "effects.blood",
     "let k = flicker(seconds, how.seed) * std.f32.clamp(how.weight, 0.0, 1.0)", "let k = flicker(seconds, how.seed)", "test", NONE),
    ("all fires waver at one pace", "effects.blood",
     "(0.88 + 0.24 * std.f32.rem_euclid(seed.to_f32() * 0.618034, 1.0))", "1.0", "test", FLAME),
]

planting.main("scenery", PLANTS)
