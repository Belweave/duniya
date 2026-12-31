#!/bin/sh
# Look at one GLB or FBX file: what is in it, what was left behind, what the judge says, what nobody checked.
#   pkg/glb/tools/look-at.sh FILE.glb|FILE.fbx [--picture OUT.png [--clip NAME]] [--max-mb N]     NAME: a clip's, a part of it, or `first`
# The picture needs a graphics chip and opens no window.
# Builds bin/look-at if a source is newer. Exit 0: read. 1: refused. 2: called wrongly. 3: read, but no picture could be made.
here=$(pwd)
cd "$(dirname "$0")/../../.." || exit 2
command -v blood >/dev/null 2>&1 || PATH="$HOME/.blood/bin:$PATH"
if [ ! -x bin/look-at ] || [ -n "$(find pkg/glb/src pkg/fbx/src pkg/bring/src pkg/lookat pkg/props/src pkg/phys/src pkg/core/src pkg/gfx/src vendor/bgpu vendor/bbox3d package.lock workspace.blood -newer bin/look-at -print -quit)" ]; then
    mkdir -p bin
    out=$(blood build --release lookat.main -o bin/look-at 2>&1) || { echo "$out" | tail -20; echo "REFUSED build: bin/look-at could not be built"; exit 2; }
fi
root=$(pwd)
cd "$here" && exec "$root/bin/look-at" "$@"
