#!/usr/bin/env python3
"""Plant one fault at a time in pkg/scene and show that the named test catches it: that the player always gets back what was taken, that
nothing is left behind, that nothing is put anywhere at once, and that all of it is in the hash.

Run from the repository root:  python3 pkg/scene/tools/plant.py [WORD]
The runner is pkg/cli/tools/planting.py. Exit 1 if a fault survives; the tree is left as it was.
"""
import os, sys

sys.dont_write_bytecode = True
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", "cli", "tools"))
import planting

BODY = "the figure is taken at a run, from any side and with the stick held, goes to its place, stands there and is given back"
NOTHING = "when everything is given back nothing is left"
GONE = "a scene that is gone without giving back what it took loses it"
SKIP = "a skip ends when the figure is given back, and then the picture is the player's at once"
TWICE = "a scene that takes the picture while it is on its way back moves the camera and does not put it"
WORDS = "a view goes over word by word and comes out the same"
HASH = "control goes through text and back to the bit, and all of it is in the hash"

PLANTS = [
    ("a scene that is gone keeps what it took", "control.blood",
     "    if c.by != 0 && !alive { c.give_hands(LOST) }\n", "    let _ = alive\n", "test", GONE),
    ("something of a scene that is over stays in the state", "control.blood",
     "    if c.by == 0 && c.hands.now == 0.0 && c.eyes.now == 0.0 { c = Control {} }\n", "", "test", NOTHING),
    ("giving back does not end a skip", "control.blood",
     "    c.by = 0\n    c.hurry = false\n", "    c.by = 0\n", "test", SKIP),
    ("a skip changes how the figure is given back", "control.blood",
     "    if c.hurry { c.eyes.now = 0.0 }\n", "    if c.hurry { c.eyes.now = 0.0; c.hands.now = 0.0 }\n", "test", SKIP),
    ("the figure is the scene's from one tick to the next", "control.blood",
     "    let a = camera.eased(c.hands.now)\n", "    let a: f32 = if c.hands.to == 1.0 { 1.0 } else { 0.0 }\n", "test", BODY),
    ("the scene's camera is put at its first frame though the picture is half its own", "control.blood",
     "    if c.eyes.now == 0.0 { c.crane", "    if c.eyes.now < 1.0 { c.crane", "test", TWICE),
    ("a word of the view holds the wrong number", "view.blood",
     "        2 => two(f.eye.z, f.at.x),", "        2 => two(f.at.x, f.eye.z),", "test", WORDS),
    ("a wish to skip is not in the hash", "control.blood",
     "(if c.hurry { 1u64 } else { 0 }) << 32 | (match", "0u64 << 32 | (match", "test", HASH),
]

planting.main("scene", PLANTS)
