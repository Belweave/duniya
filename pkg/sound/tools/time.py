#!/usr/bin/env python3
"""How long one block takes with 64 placed voices, each moving, in a stone room. Makes no sound.

    tools/quiet.sh run python3 pkg/sound/tools/time.py [VOICES] [KIND]

The mixer reads no clock, so it is timed from outside: a program mixes many blocks and then three times as many, and the
difference is the blocks' own time, without the program's start. Five rounds; it prints the median and the slowest.
A block is 128 samples, 2.667 ms of sound. One core is used.
"""
import os, statistics, subprocess, sys, time

FEW, MANY, ROUNDS = 1000, 3000, 5
os.chdir(os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", ".."))
TOOL = "pkg/sound/out/sound-tool"


def run(blocks, voices):
    began = time.perf_counter()
    said = subprocess.run([TOOL, "mix", str(blocks), voices, kind], capture_output=True, text=True, check=True).stdout.strip()
    return time.perf_counter() - began, said


if not os.path.exists(TOOL):
    sys.exit("build it first: pkg/sound/tools/listen.sh does, with any file")
voices = sys.argv[1] if len(sys.argv) > 1 else "64"
kind = sys.argv[2] if len(sys.argv) > 2 else "placed"  # near, filtered, made, bell: what each is stands in pkg/host/sound_tool
run(FEW, voices)
each = []
for _ in range(ROUNDS):
    few, many = run(FEW, voices), run(MANY, voices)
    each.append((many[0] - few[0]) / (MANY - FEW) * 1e6)
print(many[1])
print(f"one block: median {statistics.median(each):.0f} us, slowest round {max(each):.0f} us, of the 2667 it lasts; load {os.getloadavg()[0]:.1f}")
