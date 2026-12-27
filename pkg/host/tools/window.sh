#!/bin/sh
# Builds the small program host.demo.main, opens a window, shows gfx's test scene with one body turning, and closes
# it again. Prints ONE line on standard output: frames presented, the size, input events seen, and what the picture
# check says of the one frame it read back from the window, which it writes to pkg/host/out/window.png. No sound.
#
#   pkg/host/tools/window.sh --seconds N [--width N] [--height N] [--focus]
#
# The program reads no clock. This script keeps the seconds: it starts the program, waits, and makes the file the
# program looks for once a frame. If the program is still there 5 seconds after that, the script kills it and says so.
# Without --focus the window does not take the keyboard, so it does not steal keys from whoever is typing; with it,
# Escape closes the window early.
#
# Exit: 0 it showed frames and closed itself; 1 the run stopped (no adapter, no window); 2 it was not made or the
# options were wrong; 3 it closed itself but showed no frame, or the frame read back is black, flat or missing;
# 4 it did not close and was killed.
set -u

seconds=""
rest=""
while [ $# -gt 0 ]; do
    case "$1" in
        --seconds) seconds="${2:-}"; shift 2 || { echo "window REFUSED: --seconds needs a number"; exit 2; } ;;
        --focus) rest="$rest --focus"; shift ;;
        --width|--height) rest="$rest $1 ${2:-}"; shift 2 || { echo "window REFUSED: $1 needs a number"; exit 2; } ;;
        *) echo "window REFUSED: unknown option $1 (usage: window.sh --seconds N [--width N] [--height N] [--focus])"; exit 2 ;;
    esac
done
case "$seconds" in
    ''|*[!0-9]*) echo "window REFUSED: give --seconds N, a whole number from 1 to 20"; exit 2 ;;
esac
if [ "$seconds" -lt 1 ] || [ "$seconds" -gt 20 ]; then echo "window REFUSED: --seconds $seconds is out of range (1 to 20)"; exit 2; fi

here=$(cd "$(dirname "$0")" && pwd)
root=$(cd "$here/../../.." && pwd)
out="$root/pkg/host/out"
mkdir -p "$out"

cd "$root" || { echo "window REFUSED: cannot enter $root"; exit 2; }
if ! blood build host.demo.main --release -o "$out/window" >"$out/build.log" 2>&1; then
    cat "$out/build.log" >&2
    echo "window REFUSED: blood build host.demo.main --release failed: see pkg/host/out/build.log"
    exit 2
fi

stop="$out/stop.$$"
rm -f "$stop"
# shellcheck disable=SC2086
rm -f "$out/window.png"
"$out/window" --stop-file "$stop" --shot pkg/host/out/window.png $rest >"$out/window.line" &
pid=$!

# The seconds asked for, in tenths, unless the program ends sooner by itself.
tenths=$((seconds * 10))
while [ "$tenths" -gt 0 ] && kill -0 "$pid" 2>/dev/null; do
    sleep 0.1
    tenths=$((tenths - 1))
done
: >"$stop"
grace=50
while kill -0 "$pid" 2>/dev/null; do
    if [ "$grace" -le 0 ]; then
        kill -9 "$pid" 2>/dev/null
        wait "$pid" 2>/dev/null
        rm -f "$stop"
        echo "window REFUSED: it did not close within 5 seconds of being asked, and was killed"
        exit 4
    fi
    sleep 0.1
    grace=$((grace - 1))
done
wait "$pid"
code=$?
rm -f "$stop"

line=$(cat "$out/window.line")
if [ -z "$line" ]; then echo "window REFUSED: the program ended with exit $code and said nothing"; exit 1; fi
echo "$line"
if [ "$code" -ne 0 ]; then exit "$code"; fi
case "$line" in
    "window frames=0 "*) exit 3 ;;
    *" check=ok "*) exit 0 ;;
esac
exit 3
