#!/usr/bin/env python3
"""Plant one fault at a time in pkg/camera's hand-over and show that the named test catches it. The rest of the camera is held by its
own tests and, against real physics, by pkg/walk/tools/plant.py.

Run from the repository root:  python3 pkg/camera/tools/plant.py [WORD]
The runner is pkg/cli/tools/planting.py. Exit 1 if a fault survives; the tree is left as it was.
"""
import os, sys

sys.dont_write_bytecode = True
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", "cli", "tools"))
import planting

JERK = "control goes to another camera and back with no jump, from every side and while the player turns"
ROUND = "who has control has exactly their own picture, and half way it is as far from what is looked at"
SIGHT = "a picture on its way is drawn in before a wall, and lets go of it where the other's picture begins"
LONG = "a hand-over takes the long way round where the short one is walled off, and the short one where nothing is"

PLANTS = [
    ("the short way round is asked anew for every picture", "camera.blood",
     "if h.begun { h.turn + turned_in(off - h.turn) } else { turned_in(off) }", "turned_in(off)", "test", JERK),
    ("the picture goes over at an even speed", "camera.blood",
     "    a * a * (3.0 - 2.0 * a)", "    a", "test", JERK),
    ("the look stick counts in full while the picture goes over", "camera.blood",
     "    left * left\n", "    1.0 + 0.0 * left\n", "test", JERK),
    ("the eye goes straight, through what is looked at", "camera.blood",
     "    Pose { eye: at.sub(look.ahead().scale(reach)), look", "    let _ = (at, reach)\n    Pose { eye: player.pose.eye.add(other.pose.eye.sub(player.pose.eye).scale(a)), look", "test", ROUND),
    ("a picture on its way does not ask what is in its way", "camera.blood",
     "    let short = 1.0 - part_of(way, free(inside, ball, way))", "    let short = 0.0 * part_of(way, free(inside, ball, way))", "test", SIGHT),
    ("the short way round is taken whatever is in it", "camera.blood",
     "    let c = size(turn) + 2.0 * drawn_in", "    let c = size(turn) + 0.0 * drawn_in", "test", LONG),
]

planting.main("camera", PLANTS)
