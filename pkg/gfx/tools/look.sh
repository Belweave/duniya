#!/bin/sh
# Builds the small program gfx.look.main, draws the test scene off screen (no window, no sound) and writes
# pkg/gfx/out/look.png, look-depth.png and look-ids.png. Prints ONE line on standard output: the size, a hash of
# the pixel bytes of all three pictures, and what the picture check says. Everything else goes to standard error.
#
#   pkg/gfx/tools/look.sh [--width N] [--height N]
#   pkg/gfx/tools/look.sh --fault no-light     the planted fault: every light put out. Writes look-fault-no-light*.png,
#                                              prints check=FAIL-black and exits 3.
#
# Exit: 0 the picture is a picture; 3 it is black or flat; 1 the run stopped (no adapter, say); 2 it was not made.
set -u

here=$(cd "$(dirname "$0")" && pwd)
root=$(cd "$here/../../.." && pwd)
out="$root/pkg/gfx/out"
mkdir -p "$out"

cd "$root" || { echo "look REFUSED: cannot enter $root"; exit 2; }
if ! blood build gfx.look.main --release -o "$out/look" >"$out/build.log" 2>&1; then
    cat "$out/build.log" >&2
    echo "look REFUSED: blood build gfx.look.main --release failed: see pkg/gfx/out/build.log"
    exit 2
fi
if [ -n "${DUNIYA_DRAW_LOCK:-}" ] && [ -x "$root/bin/gate" ]; then
    "$root/bin/gate" lock-run "$DUNIYA_DRAW_LOCK" "$out/look" --out pkg/gfx/out "$@"
else
    "$out/look" --out pkg/gfx/out "$@"
fi
