#!/usr/bin/env python3
"""Plant one fault at a time in pkg/grip and show that the named test catches it, for the reason named.

Run from the repository root:  python3 pkg/grip/tools/plant.py [WORD]
With WORD, only the plants whose name contains it are run. What "caught" means is in
pkg/phys/tools/planting.py, which runs them. The last line is `planted=N caught=N survived=0` when
every fault was caught; the tree is left as it was.
"""
import os, sys

sys.dont_write_bytecode = True  # leave no __pycache__ in the tree
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", "phys", "tools"))
import planting

SAME = "a body that is given one reading after another does what the one with the whole move does, to the last bit"
PUT = "a body that is put elsewhere is not thrown there"
KEPT = "a body can be kept and gone on from, and one that walks already takes the camera in its stride"
MEMORY = "a reading of the body asks for no memory"
KIT = "measured speeds, pushes and joins match the Blender kit at 24 and 60 frames a second"

# (what the fault is, file, text to find, text to put, the test that must catch it, why it fails)
PLANTS = [
    ("of two frames as slow as each other the last digit decides", "joins.blood", "speed[i + 1] * (1.0 + SAME)", "speed[i + 1]", KIT, "count 4 want 5"),
    ("the feet come down once in a while too soon", "live.blood", "b.feet += dt * cadence_of(speed", "b.feet += 1.0000001 * dt * cadence_of(speed", SAME, "apart(s"),
    ("the feet do not catch the weight of who brakes", "live.blood", "let caught = 1.0 + 0.6 *", "let caught = 1.0 + 0.0 *", SAME, "apart(s"),
    ("the push is read a tick late", "live.blood", "b.answer(g, i, b.x0, b.v1, acc)", "b.answer(g, i, b.x0, b.v0, acc)", SAME, "apart(s"),
    ("whoever is put elsewhere is thrown there", "live.blood", "        b.x0.v[k] += by\n        b.x1.v[k] += by\n", "", PUT, "most < 0.8"),
    ("one who walks begins from a stand", "live.blood", "pose.eye.sub(speed.scale(", "pose.eye.sub(speed.scale(0.0 * ", KEPT, "kept.pace"),
    ("the curve does not go through what was answered", "live.blood", "std.f64.clamp(u, 0.0, 1.0))", "0.9 * std.f64.clamp(u, 0.0, 1.0))", KEPT, "1.0e-12"),
    ("a reading asks for memory", "live.blood", "    let o: view Operator = g.operator\n", "    let o: view Operator = g.operator\n    let more: Vec<f64> = Vec.with_capacity<f64>(4)\n    more.push(1.0)\n", MEMORY, "heap_budget_exceeded"),
]

planting.main("pkg/grip", "pkg/grip/src/", PLANTS)
