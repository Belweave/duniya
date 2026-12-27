#!/bin/sh
# bbox3d's `World.load_state` takes a saved state in which one float was overwritten with a NaN,
# and a step later bodies have numbers that are not finite.
#
# The probe saves a small world, overwrites one named float of the saved bytes at a time, loads
# it into a new world, and reads every body before and after one step. Built and run in a new
# folder. Ends in REPRODUCED (at least one altered state was taken, showed nothing wrong through
# the body calls, and had a number that is not finite one step later) or NOT REPRODUCED; exit 0
# for both. Anything else is COULD NOT RUN, exit 1.
#
# Needs the network once, to fetch bbox3d v0.2.2 as its README says. Without it, set BBOX3D_SRC
# to the folder `pkg/bbox3d` of a checkout of bbox3d at v0.2.2 and that copy is built instead.
here=$(cd "$(dirname "$0")" && pwd -P)
command -v blood >/dev/null 2>&1 || PATH="$HOME/.blood/bin:$PATH"
tmp=$(mktemp -d "${TMPDIR:-/tmp}/repro.XXXXXX") || { echo "COULD NOT RUN: no temporary folder"; exit 1; }
trap 'rm -rf "$tmp"' EXIT
cp -R "$here/workspace.blood" "$here/package.lock" "$here/probe" "$tmp/" || { echo "COULD NOT RUN: no copy"; exit 1; }
cd "$tmp" || exit 1
echo "$(blood --version), $(uname -sm)"
if [ -n "$BBOX3D_SRC" ]; then
    cp -R "$BBOX3D_SRC" "$tmp/bbox3d" && rm package.lock || { echo "COULD NOT RUN: BBOX3D_SRC is not a folder that can be copied"; exit 1; }
    sed 's/members: \["probe"\]/members: ["probe", "bbox3d"]/' "$here/workspace.blood" > workspace.blood
    sed 's/, source: \.Git {[^}]*}//' "$here/probe/package.blood" > probe/package.blood
    echo "bbox3d $(sed -n 's/.*version: "\(.*\)".*/\1/p' bbox3d/package.blood), a local copy (BBOX3D_SRC)"
else
    (cd probe && blood pkg fetch </dev/null >/dev/null 2>&1) || { echo "COULD NOT RUN: bbox3d v0.2.2 could not be fetched (see BBOX3D_SRC in this script)"; exit 1; }
    echo "bbox3d v0.2.2, fetched"
fi
built=$(blood build --release probe.main -o out/probe </dev/null 2>&1) || { echo "$built" | tail -5; echo "COULD NOT RUN: the probe did not build"; exit 1; }
out=$(./out/probe 2>&1)
echo "$out"
case "$out" in
    *"nothing altered (byte 0): taken; after the load: all finite; one step later: all finite"*) ;;
    *) echo "COULD NOT RUN: the state that was not altered did not load and step cleanly"; exit 1 ;;
esac
case "$out" in
    *"hidden=0") echo "NOT REPRODUCED"; exit 0 ;;
    *"hidden="[1-9]*) echo "REPRODUCED"; exit 0 ;;
esac
echo "COULD NOT RUN: the probe did not say either way"
exit 1
