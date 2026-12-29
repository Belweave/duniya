#!/usr/bin/env python3
"""The iPhone's step of the gate (D-184): everything is built once, side by side, for the simulator, for a phone and as its twin for this Mac; then `same.py` holds the
world and `seen.py` the picture and the window. Its last line is `GREEN: `, `RED: ` or `NOT RUN: ` with the reason, as when this Mac has no simulator.
Exit: 0 green, 1 red, 3 not run."""
import subprocess, sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[3]
sys.dont_write_bytecode = True
sys.path.insert(0, str(Path(__file__).parent))
import phone, same, seen
from simulator import NoSimulator, Simulator


def main():
    try:
        # One simulator for both, and it is asked for first: without it nothing need be built.
        with Simulator():
            for m in ("props", "sounds"): subprocess.run([sys.executable, "-B", str(ROOT / f"examples/pump-house/make/{m}.py")], check=True, capture_output=True)
            made = phone.main(["--both", "--program", "phone_same.start", "same"]) or phone.main(["--both", "--mac", *[str(ROOT / f"examples/{g}/app.json") for g in same.GAMES]])
            if made == 3: print("NOT RUN: this Mac has no SDK for an iPhone"); return 3
            if made: print("RED: a program for a phone was not made"); return 1
            for part in (same, seen):
                if (code := part.main(["--no-build"])): return code
    except NoSimulator as e: print(f"NOT RUN: {e}"); return 3
    print("GREEN: a phone's program computes and shows on the simulator what a Mac does. No phone was asked")
    return 0


if __name__ == "__main__": sys.exit(main())
