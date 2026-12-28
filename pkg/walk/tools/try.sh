#!/bin/sh
# Everything of the grey room that can be shown with no window and no sound, on this machine:
#   tours   each script of tapes/ is walked; its pictures are drawn into out/; the camera's eye is in no wall
#           and is moved no more than 275 mm between two looks, but for one cut
#   again   each tape of those is played again, and the hash of every tick is the one written
#   figure  the same tour with the capsule alone gives the same hash of the world; the figure is played again tick for tick; and
#           on the tapes of tapes/look/ its feet slide less than 1 cm/s in the mean (needs out/clips.anim: clips.sh; else
#           it says NOT RUN)
#   edit    the frames the window has run by the clock while a walking speed is changed in a copy of the game's sources,
#           then broken: the new speed holds, the broken one is refused, and the tape of all that plays again
# Usage: try.sh [--no-build]. About a minute, and the build. Exit 0 only if all of it held.
set -u
here=$(cd "$(dirname "$0")" && pwd)
root=$(cd "$here/../../.." && pwd)
out=$root/pkg/walk/out
tmp=$(cd "${TMPDIR:-/tmp}" && pwd -P)
scratch=$tmp/duniya-walk-$(printf '%s' "$root" | cksum | cut -d' ' -f1)
PATH=$HOME/.blood/bin:$PATH
export PATH
cd "$root" || exit 2
[ ! -x tools/quiet.sh ] || tools/quiet.sh wait
mkdir -p "$out/kept" "$scratch"
echo "load $(uptime | sed 's/.*load averages*: *//')"
if [ "${1:-}" != --no-build ]; then
    blood build --release --export-rt walk.main.main -o "$out/walk" > "$out/build.log" 2>&1 || { cat "$out/build.log"; echo "RED: not built"; exit 2; }
fi
toolchain=$(sed -n 's/^ *toolchain: *"\([^"]*\)".*/\1/p' workspace.blood)
walk() { "$out/walk" "root=$root" "out=$out" "scratch=$scratch" "toolchain=$toolchain" "$@" 2>&1; }
red=""
tour() {
    walk "script=pkg/walk/tapes/$1.pad" "name=$1" frame=small "shots=$2" > "$out/$1.txt" && walk "play=$out/$1.tape" "name=again" > "$out/$1-again.txt" || red="$red $1"
    # A look moves the eye by the turn (0.1 m at most, two looks a tick), the walk and 0.125 m; a cut only where crates come between.
    awk -v most=$([ "$1" = corner ] && echo 1 || echo 0) '/^camera /{ for (i = 2; i <= NF; i++) { split($i, a, "="); v[a[1]] = a[2] } ok = v["in_wall"] == 0 && v["jumps"] <= most && v["furthest_between_looks_mm"] <= 275 } END { exit !ok }' "$out/$1.txt" || red="$red $1-camera"
    grep -q "^replay ticks_that_differ=0 of [1-9]" "$out/$1-again.txt" || red="$red $1-again"
    sed -n "s/^\(ran ticks=[0-9]* chain=[0-9a-f]*\).*/$1: \1/p; s/^camera /$1: camera /p" "$out/$1.txt"; sed -n "s/^replay /$1: replay /p; s/^DIFF/$1: DIFF/p" "$out/$1-again.txt"
}
look() {
    n=look-$1; from=$2; pad=pkg/walk/tapes/look/$1.pad; shift 2
    walk "script=$pad" "name=$n" "from=$from" > "$out/$n.txt" || red="$red $n"
    walk "play=$out/$n.tape" "from=$from" name=again > "$out/$n-again.txt" || red="$red $n-again"
    grep -q "^figure ticks_that_differ=0 of [1-9]" "$out/$n-again.txt" || red="$red $n-figure-again"
    grep -q "not_a_number=false" "$out/$n.txt" || red="$red $n-not-a-number"
    python3 -I pkg/walk/tools/measure.py "$out/$n.fig" > "$out/$n-feet.txt"; head -1 "$out/$n-feet.txt"
    awk -v most="${1:-1}" 'NR == 1 { for (i = 1; i < NF; i++) if ($i == "mean" && $(i - 1) == "slide") { exit !($(i + 1) < most) } exit 1 }' "$out/$n-feet.txt" || red="$red $n-slides"
}
tour tour 30,82,128,218,423,473
tour pool 376,497,548,662
tour stairs 269,345,431,517,620,707
tour low 497,525,600,747,807,973,1174
tour corner 293,353,383,413,593,764

if [ -f "$out/clips.anim" ]; then
    walk script=pkg/walk/tapes/tour.pad name=bare body=capsule > "$out/bare.txt" || red="$red bare"
    bare=$(sed -n 's/^ran .*chain=\([0-9a-f]*\).*/\1/p' "$out/bare.txt"); with=$(sed -n 's/^ran .*chain=\([0-9a-f]*\).*/\1/p' "$out/tour.txt")
    echo "the world of the tour: with the figure $with, with the capsule alone $bare"
    [ -n "$bare" ] && [ "$bare" = "$with" ] || red="$red figure-changes-the-world"
    for t in tour pool stairs low corner; do grep -q "^figure ticks_that_differ=0 of [1-9]" "$out/$t-again.txt" || red="$red $t-figure-again"; done
    lane=-9,2.2,1.5708; foot=-3,-10.6,1.5708
    for n in walk run turn90 turn180 aside; do look $n $lane; done
    # At a run a turn of the capsule in a quarter of a second pulls the feet.
    look runturn90 $lane 3; look runturn180 $lane 3
    # One who is sent back plants a foot and turns, by a clip of that: chapter 15.
    grep -q "Walk_turn" "$out/look-turn180-feet.txt" || red="$red walk-turn-not-chosen"
    grep -q "Run_turn" "$out/look-runturn180-feet.txt" || red="$red run-turn-not-chosen"
    for n in stairs slope; do look $n $foot; done
    look down $foot; look step -8,1.6,3.1416; look wade -7.5,2.2,0
    # A foot that comes down from a jump, and one that runs into a wall, are moved by what they meet.
    look fall $foot 6; look wall -7,2.2,-1.5708 3
else
    echo "NOT RUN: the figure. pkg/walk/tools/clips.sh makes its clips"
fi

# A copy, so that no source of the checkout is touched.
rm -rf "$scratch/edit" "$out/edit.tape" "$out/edit.log" "$out/edit.txt"; mkdir -p "$scratch/edit"; cp pkg/walk/game/src/*.blood "$scratch/edit/"
walk "live=pkg/walk/tapes/round.pad" "game=$scratch/edit" name=edit > "$out/edit.txt" &
pid=$!
until grep -q '^tick 18[0-9] ' "$out/edit.txt" 2>/dev/null || ! kill -0 $pid 2>/dev/null; do sleep 0.1; done
sed 's/^pub const WALK: f32 = 1.5/pub const WALK: f32 = 0.8/' "$scratch/edit/game.blood" > "$scratch/edit.new" && mv "$scratch/edit.new" "$scratch/edit/game.blood"
until grep -q 'tick [0-9]* .*kept' "$out/edit.txt" || ! kill -0 $pid 2>/dev/null; do sleep 0.1; done
sed 's/^pub const WALK: f32 = 0.8/pub const WALK: f32 = oops/' "$scratch/edit/game.blood" > "$scratch/edit.new" && mv "$scratch/edit.new" "$scratch/edit/game.blood"
wait $pid || red="$red edit"
walk "play=$out/edit.tape" "game=$scratch/edit" name=again > "$out/edit-again.txt" || red="$red edit-again"
cut -c1-420 "$out/edit.txt" | sed 's/^/edit: /'
grep -E "^(replay|DIFF)" "$out/edit-again.txt" | sed 's/^/edit played again: /'
grep -q "^replay ticks_that_differ=0 of [1-9]" "$out/edit-again.txt" || red="$red edit-again"
grep -q "^NOT TAKEN" "$out/edit.txt" || red="$red broken-edit-not-refused"
first=$(sed -n 's/^tick 18[0-9] speed=//p' "$out/edit.txt"); last=$(sed -n 's/^tick [0-9]* speed=//p' "$out/edit.txt" | tail -1)
awk -v a="$first" -v b="$last" 'BEGIN { exit !(a > 1.4 && b < 0.9 && b > 0.7) }' || red="$red speed($first,$last)"
if [ -n "$red" ]; then echo "RED: did not hold:$red"; exit 1; fi
echo "GREEN: tours, tapes and the edit held; speed $first m/s before the edit, $last after"
