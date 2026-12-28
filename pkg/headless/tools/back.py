#!/usr/bin/env python3
"""What does a tick cost in which a session has to go back and play 8 ticks again? Eight players in the gym, one thread.

  blood build headless.back.main --release -o pkg/headless/build/back
  tools/quiet.sh run pkg/headless/tools/back.py [SEATS]

Two runs in turn, seven times each: one that goes back at every tick and one that never does. The time is the processor's own for the whole program, less that of
a run of no ticks; the middle of seven. Both runs have to end in the same hash, or the time is of nothing."""
import os, resource, statistics, subprocess, sys

here = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
program = os.path.join(here, "build", "back")
seats = sys.argv[1] if len(sys.argv) > 1 else "8"
TICKS, ROUNDS = 5000, 7


def took(back, ticks):
    before = resource.getrusage(resource.RUSAGE_CHILDREN)
    p = subprocess.run([program, seats, str(back), str(ticks)], capture_output=True, text=True, check=True)
    after = resource.getrusage(resource.RUSAGE_CHILDREN)
    return after.ru_utime + after.ru_stime - before.ru_utime - before.ru_stime, p.stderr.strip()


times, hashes = {0: [], 8: []}, set()
nothing = statistics.median(took(0, 1)[0] for _ in range(5))
for _ in range(ROUNDS):
    for back in times:
        t, h = took(back, TICKS)
        times[back].append((t - nothing) * 1e6 / TICKS)
        hashes.add(h)
if len(hashes) != 1:
    sys.exit(f"RED: going back came to another world: {hashes}")
for back, each in times.items():
    print(f"{seats} seats, {back} ticks back at every tick: {statistics.median(each):.0f} us a tick (from {min(each):.0f} to {max(each):.0f}), hash {next(iter(hashes))}")
