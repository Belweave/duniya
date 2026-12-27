#!/bin/sh
# Counts the heap allocations inside bbox3d's `World.step` once a small scene has settled.
# Needs the network once, to fetch bbox3d v0.2.2 as its README says. Ends in REPRODUCED (the
# step still allocates after step 600) or NOT REPRODUCED; exit 0 for both.
cd "$(dirname "$0")" || exit 1
command -v blood >/dev/null 2>&1 || PATH="$HOME/.blood/bin:$PATH"
echo "$(blood --version), $(uname -sm)"
(cd probe && blood pkg fetch </dev/null >/dev/null 2>&1)
blood build --release probe.main -o out/probe </dev/null >/dev/null 2>&1 || { echo "COULD NOT RUN: the probe did not build"; exit 1; }
out=$(./out/probe 2>&1)
echo "$out"
case "$out" in
    *"enable_sleep=true: 0 allocations"*) echo "NOT REPRODUCED"; exit 0 ;;
    *"enable_sleep=true: "*" allocations"*) echo "REPRODUCED"; exit 0 ;;
esac
echo "COULD NOT RUN: the probe did not say either way"
exit 1
