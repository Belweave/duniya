#!/bin/sh
# same.sh: do this machine and the others compute the same world? One command, on macOS or Linux.
#
# Builds the headless program of `sim` (the package pkg/headless) in release and runs both test
# rooms, each on its committed tape and with both halves, the host's and a stand-in game's:
#     tape/world.tape   10,000 ticks of sim.testworld     to pkg/sim/out/hashes-<host>.txt
#     tape/level.tape    6,000 ticks of sim.testlevel     to pkg/sim/out/level-<host>.txt
# One hash every 100 ticks and a final one. For each room it then checks this machine against
# itself: a second run is the same file; a run that goes back with `Rewind.seek` and replays is the
# same file; the tape the generator makes is the committed one; the budgets of memory hold; and a
# planted fault is caught and a cut file refused (a comparison that cannot fail proves nothing).
# Last, it compares its files with every other machine's in pkg/sim/out (commit yours, so the next
# machine has them) and says CROSS same or CROSS DIFFERENT for each.
#
# The last line is `GREEN: <host>` or `RED: ...`. Exit 0 only when GREEN.
#
#   SIM_HOST=lab-2 pkg/sim/tools/same.sh  the name in the file name, if the kind of machine (tools/host.sh) will not do
set -eu
here=$(cd "$(dirname "$0")" && pwd -P)
sim=$(cd "$here/.." && pwd -P)
root=$(cd "$sim/../.." && pwd -P)
PATH=$HOME/.blood/bin:$PATH
export PATH
host=${SIM_HOST:-$(sh "$root/tools/host.sh")}
case $host in '' | *[!A-Za-z0-9._-]*) echo "RED: the name \`$host\` will not do in a file name: set SIM_HOST"; exit 2 ;; esac

cd "$root"
[ -f vendor/bbox3d/pkg/bbox3d/package.blood ] || git submodule update --init vendor/bbox3d
build=$sim/build
out=$sim/out
headless=$build/headless
mkdir -p "$build" "$out"
rm -f "$build"/same-*.txt

echo "== build (release): $(blood --version), $(uname -sm)"
blood build headless.main --release -o "$headless" || { echo "RED: the headless program did not build"; exit 1; }

red=0
cross=0
check() {
    # check WHAT COMMAND...: the command must succeed.
    what=$1; shift
    if "$@" > "$build/same-last.txt" 2>&1; then echo "ok: $what: $(tail -n 1 "$build/same-last.txt")"; else echo "FAILED: $what"; cat "$build/same-last.txt"; red=1; fi
}
must_fail() {
    # must_fail WHAT WANTED COMMAND...: the command must fail, and say WANTED.
    what=$1; wanted=$2; shift 2
    if "$@" > "$build/same-last.txt" 2>&1; then echo "FAILED: $what: it passed, and it must not"; red=1
    elif grep -q "$wanted" "$build/same-last.txt"; then echo "ok: $what: $(grep "$wanted" "$build/same-last.txt" | head -n 1)"
    else echo "FAILED: $what: it failed without saying \`$wanted\`"; cat "$build/same-last.txt"; red=1; fi
}

room() {
    # room R PREFIX TAPE TICKS AT TO PLANT CAUGHT: the room R on its tape, all of it.
    r=$1; prefix=$2; tape=$sim/tape/$3; ticks=$4; at=$5; to=$6; plant=$7; caught=$8
    mine=$out/$prefix-$host.txt
    echo "== the room \`$r\`: tape/$3, $ticks ticks"
    [ -f "$tape" ] || { echo "RED: tape/$3 is not there"; exit 1; }
    "$headless" --room "$r" < "$tape" > "$build/same-run.txt" || { echo "RED: the run failed"; exit 1; }
    cp "$build/same-run.txt" "$mine"

    echo "-- this machine against itself"
    "$headless" --room "$r" < "$tape" > "$build/same-again.txt" 2> /dev/null || true
    check "a second run is the same file" sh "$here/compare.sh" "$mine" "$build/same-again.txt"
    "$headless" --room "$r" --rewind "$at:$to" < "$tape" > "$build/same-rewind.txt" 2> /dev/null || true
    check "going back from tick $at to $to and replaying is the same file" sh "$here/compare.sh" "$mine" "$build/same-rewind.txt"
    "$headless" --room "$r" --gen-tape > "$build/same-made.tape" 2> /dev/null || true
    check "the tape the generator makes here is the committed one" cmp "$tape" "$build/same-made.tape"
    check "the budgets of memory hold, sleeping on" "$headless" --room "$r" --budget < "$tape"
    if [ "$r" = world ]; then check "the budget of none holds for the whole tick, sleeping off" "$headless" --budget --no-sleep < "$tape"; fi

    echo "-- the comparison can fail (rule 3)"
    "$headless" --room "$r" --plant "$plant" < "$tape" > "$build/same-planted.txt" 2> /dev/null || true
    must_fail "a fault planted after tick $plant is caught in its window" "DIFFERENT at tick $caught" sh "$here/compare.sh" "$mine" "$build/same-planted.txt"
    head -n 40 "$mine" > "$build/same-short.txt"
    must_fail "a short file is refused" "is short" sh "$here/compare.sh" "$mine" "$build/same-short.txt"
    "$headless" --room "$r" --no-game < "$tape" > "$build/same-no-game.txt" 2> /dev/null || true
    must_fail "a run without the game half is not taken for one with it" "not of the same world" sh "$here/compare.sh" "$mine" "$build/same-no-game.txt"

    echo "-- against other machines, from their files in pkg/sim/out"
    others=0
    for theirs in "$out/$prefix"-*.txt; do
        [ -f "$theirs" ] || continue
        [ "$theirs" = "$mine" ] && continue
        other=${theirs##*/$prefix-}
        other=${other%.txt}
        others=$((others + 1))
        if sh "$here/compare.sh" "$theirs" "$mine" > "$build/same-last.txt" 2>&1; then echo "CROSS same: $r: $other and $host: $(tail -n 1 "$build/same-last.txt")"
        else echo "CROSS DIFFERENT: $r: $other and $host"; sed 's/^/    /' "$build/same-last.txt"; cross=$((cross + 1)); fi
    done
    [ "$others" -gt 0 ] || echo "no other machine's file is in pkg/sim/out yet: commit $prefix-$host.txt and run this on the next machine"
    echo "$(sed -n 2p "$mine")"
    echo "$(tail -n 1 "$mine")"
}

room world hashes world.tape 10,000 7000 6350 4242 4300
room level level level.tape 6,000 3500 2850 2121 2200

echo "== $host: $(uname -srm), $(blood --version)"
if [ "$red" -ne 0 ]; then echo "RED: $host: a check of this machine against itself failed"; exit 1; fi
if [ "$cross" -ne 0 ]; then echo "RED: $host agrees with itself and differs from another machine in $cross comparison(s): see \"If two machines differ\" in pkg/sim/README.md"; exit 1; fi
echo "GREEN: $host"
