#!/bin/sh
# Builds the small program sense.try.main and looks at the test room from six views on this machine's own chip, off
# screen: no window, no sound. Prints each view's report as text, a line of what is held equal on every chip, the
# checks, and a last line that starts `try GREEN` or `try RED`. Writes the pictures (plain and marked), and the fit
# view's report as text and JSON, under pkg/sense/out/ and nowhere else.
#
#   pkg/sense/tools/try.sh [--width N] [--height N]
#   pkg/sense/tools/try.sh --plant NAME   spoil one thing first; the check named for it must go red. The plants:
#                                         no-light one-colour no-things wall-gone crate-gone roof grain-grown
#                                         walker-turned camera-nudged ball-nudged no-marks
#                                         Its pictures go to pkg/sense/out/plant-NAME/.
#   pkg/sense/tools/try.sh --time         what a device and a look cost here: no pictures kept, one line of times
#
# Exit: 0 GREEN; 3 RED (a check failed; with --plant that is the wanted end, and the last line says by which check);
# 4 a plant was not caught; 1 the run stopped (no adapter, say); 2 it was not built or the options were wrong.
set -u

here=$(cd "$(dirname "$0")" && pwd)
root=$(cd "$here/../../.." && pwd)
out="$root/pkg/sense/out"
mkdir -p "$out"

cd "$root" || { echo "try REFUSED: cannot enter $root"; exit 2; }
if ! blood build sense.try.main --release -o "$out/try" >"$out/build.log" 2>&1; then
    cat "$out/build.log" >&2
    echo "try REFUSED: blood build sense.try.main --release failed: see pkg/sense/out/build.log"
    exit 2
fi

if [ "${1:-}" = "--time" ]; then
    shift
    exec python3 - "$out/try" "$@" <<'PY'
import os, subprocess, sys, time
prog, rest = sys.argv[1], sys.argv[2:]
def run(*args):
    best, line = None, ""
    for _ in range(3):
        start = time.monotonic()
        done = subprocess.run([prog, *args, *rest], capture_output=True, text=True)
        took = (time.monotonic() - start) * 1000.0
        if done.returncode != 0:
            print("try REFUSED: %s ended with %d: %s" % (" ".join(args), done.returncode, done.stdout.strip() or done.stderr.strip()))
            sys.exit(1)
        line = done.stdout.strip()
        best = took if best is None else min(best, took)
    return best, line
start, _ = run("--no-device")
device, _ = run("--looks", "0")
one, line = run("--looks", "1")
many, _ = run("--looks", "11")
read, _ = run("--looks", "11", "--what", "read")
rays, _ = run("--looks", "10", "--what", "rays")
chip = line.split('chip="')[1].rstrip('"') if 'chip="' in line else "?"
size = line.split("size=")[1].split()[0] if "size=" in line else "?"
load = "%.2f %.2f %.2f" % os.getloadavg()
print("try time size=%s chip=\"%s\" | start-up %.0f ms | making the device %.0f ms | the first look %.0f ms | each later look %.1f ms, of which reading the picture into a report %.1f ms | a look by rays with no chip %.0f ms | best of 3 runs each, the whole program timed from outside | load %s"
      % (size, chip, start, device - start, one - device, (many - one) / 10.0, (read - one) / 10.0, (rays - device) / 10.0, load))
PY
fi

if [ -n "${DUNIYA_DRAW_LOCK:-}" ] && [ -x "$root/bin/gate" ]; then
    "$root/bin/gate" lock-run "$DUNIYA_DRAW_LOCK" "$out/try" --out pkg/sense/out "$@"
else
    "$out/try" --out pkg/sense/out "$@"
fi
