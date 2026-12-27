#!/bin/sh
# Making a body with a box on it in a running bbox3d world allocates, also when the caller keeps
# one hull for all of them and the world already has that hull. A ball costs nothing.
#
# The probe makes and removes 200 bodies in each of four ways and counts
# `std.perf.heap_allocs()`: the hull made each time, one hull kept, one hull kept while another
# body in the world has it, and a ball.
# Built and run in a new folder. Ends in REPRODUCED or NOT REPRODUCED with why; exit 0 for both.
# Anything else is COULD NOT RUN, exit 1.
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
if [ -n "${BBOX3D_SRC:-}" ]; then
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
last=$(echo "$out" | tail -n 1)
# num NAME: the number after NAME= in the probe's last line.
num() { echo "$last" | sed -n "s/.*$1=\([0-9][0-9]*\).*/\1/p"; }
each=$(num each); kept=$(num kept); shared=$(num shared); ball=$(num ball)
[ -n "$each" ] && [ -n "$kept" ] && [ -n "$shared" ] && [ -n "$ball" ] || { echo "COULD NOT RUN: the probe did not say either way"; exit 1; }
if [ "$shared" -gt 0 ] && [ "$ball" -eq 0 ]; then echo "REPRODUCED"; exit 0; fi
if [ "$shared" -eq 0 ]; then echo "NOT REPRODUCED: a box from a kept hull that the world already has asked for no memory"; exit 0; fi
echo "NOT REPRODUCED: a ball allocates too ($ball a body), so it is not the hull"; exit 0
