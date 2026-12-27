#!/bin/sh
# Draws the proof place of the deferred path off screen (no window, no sound), checks the pictures, times every part of
# the frame on the chip against chapter 13's lines, and ends GREEN or RED with a line a check. About a minute and a half
# on a MacBook M3 when the program has to be built, and longer if it has to wait for the machine to be quiet.
#
#   pkg/gfx/tools/frame.sh             pictures and times
#   pkg/gfx/tools/frame.sh --no-time   pictures only: for a busy machine, or one that is not the M3
#   pkg/gfx/tools/frame.sh --film      only the silent films, for a person to judge ghosting, shimmer and rain (needs ffmpeg)
#   pkg/gfx/tools/frame.sh --small     half the width and height each way, so a quarter of the dots: for llvmpipe; never timed
#
# Pictures go to pkg/gfx/out/frame-*.png, the films to pkg/gfx/out/frame*.mp4.
# Exit: 0 GREEN, 1 RED, 2 not made, 3 the pictures passed and the times were NOT JUDGED (the machine was not quiet).
set -u

here=$(cd "$(dirname "$0")" && pwd)
root=$(cd "$here/../../.." && pwd)
out="$root/pkg/gfx/out"
PATH=$HOME/.blood/bin:$PATH
export PATH
mkdir -p "$out"
cd "$root" || { echo "frame REFUSED: cannot enter $root"; exit 2; }

# Built to a new name and moved into place: a program copied over itself is killed at its next start on macOS (docs/lessons.md).
if ! blood build gfx.look.main --release -o "$out/proof.new" >"$out/build-proof.log" 2>&1; then
    cat "$out/build-proof.log" >&2
    echo "frame REFUSED: blood build gfx.look.main --release failed: see pkg/gfx/out/build-proof.log"
    exit 2
fi
mv -f "$out/proof.new" "$out/proof"
exec python3 -I "$here/frame.py" "$out/proof" "$@"
