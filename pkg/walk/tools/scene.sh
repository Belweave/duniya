#!/bin/sh
# The grey scene of the room, with no window and no sound, on this machine:
#   watched  each tape of tapes/scene/ is walked, through play, the scene and play: the jumps at both hand-overs are within the bound
#            of src/handover.blood, and the camera's eye is in no wall; it is played again, and every tick has the hash that was written
#   skipped  the same tapes with the button that ends a scene, at several ticks: played again to the same hashes; and played again with the
#            button taken out, so that the scene is watched: from the tick on at which the scene has given everything back, every tick has the
#            hash of the one who skipped
#   frames   one skip through the frames of the window, run by the clock: how late the one picture is; its tape plays again
#   hashes   those of tapes/scene/hashes.txt, which every machine must give
# Usage: scene.sh [--no-build] [--write | --plants]. Under a minute, and the build. --write records the hashes anew. --plants puts one fault
# at a time into a copy of the game half and shows that the check named for it goes red. Exit 0 only if all of it held.
set -u
here=$(cd "$(dirname "$0")" && pwd)
root=$(cd "$here/../../.." && pwd)
out=$root/pkg/walk/out
at=scene; own=$out/$at
tapes=pkg/walk/tapes/scene
tmp=$(cd "${TMPDIR:-/tmp}" && pwd -P)
scratch=$tmp/duniya-walk-$(printf '%s' "$root" | cksum | cut -d' ' -f1)
PATH=$HOME/.blood/bin:$PATH
export PATH
cd "$root" || exit 2
build=yes; write=""; plants=""; game=""
for w in "$@"; do case $w in --no-build) build="";; --write) write=yes;; --plants) plants=yes;; *) echo "no word is called $w"; exit 2;; esac; done
[ ! -x tools/quiet.sh ] || tools/quiet.sh wait
mkdir -p "$out/kept" "$scratch"; rm -rf "$own"; mkdir -p "$own"
echo "load $(uptime | sed 's/.*load averages*: *//')"
if [ -n "$build" ]; then
    blood build --release --export-rt walk.main.main -o "$out/walk" > "$out/build.log" 2>&1 || { cat "$out/build.log"; echo "RED: not built"; exit 2; }
fi
toolchain=$(sed -n 's/^ *toolchain: *"\([^"]*\)".*/\1/p' workspace.blood)
walk() { "$out/walk" "root=$root" "out=$out" "scratch=$scratch" "toolchain=$toolchain" ${game:+"game=$game"} "$@" 2>&1; }
# The tapes, where each begins, and the ticks at which one skips: while the picture is on its way there, in the middle, while the gate
# goes up, as the figure steps back, and while the picture is on its way back.
starts="walk:1.6,8.4,-1.5708 run:3,9.2,-1.7 round:-4.15,2.94,0 out:-4.3,10.2,2.16 back:-1.6,5,3.1416"
moments="150 260 420 520 600 700"

# One tape, all of it. Whatever does not hold is a line of its own in NAME.red.
one() {
    n=$1; from=$2; red=$own/$n.red; : > "$red"; : > "$own/$n.hashes"
    walk "script=$tapes/$n.pad" "name=$at/$n" "from=$from" > "$own/$n.txt" || echo "$n" >> "$red"
    grep -q "^handover times=2 .*within_bound=true" "$own/$n.txt" || echo "$n-jumps" >> "$red"
    grep -q "^camera .* in_wall=0 " "$own/$n.txt" || echo "$n-in-wall" >> "$red"
    grep -E "^(handover|play) " "$own/$n.txt" | sed "s/^/$n: /" > "$own/$n.say"
    walk "play=$own/$n.tape" "from=$from" "name=$at/$n-again" > "$own/$n-again.txt" || echo "$n-again" >> "$red"
    grep -q "^replay ticks_that_differ=0 of [1-9]" "$own/$n-again.txt" || echo "$n-again" >> "$red"
    sed -n "s/^ran \(ticks=[0-9]* chain=[0-9a-f]*\).*/$n \1/p" "$own/$n.txt" >> "$own/$n.hashes"
    for k in $moments; do
        s=$n-skip-$k
        # Each line of a pad script is a number of ticks and what is held: one line a tick, and the button in five of them.
        awk -v k="$k" '/^#/ || NF == 0 { next } { n = $1; $1 = ""; for (i = 0; i < n; i++) { t++; print "1" $0 (t >= k && t < k + 5 ? " east" : "") } }' "$tapes/$n.pad" > "$own/$s.pad"
        walk "script=$own/$s.pad" "name=$at/$s" "from=$from" > "$own/$s.txt" || echo "$s" >> "$red"
        # At the last of them the figure may be the player's again: then the picture comes at once, and no tick is left to pass over.
        [ "$k" = 700 ] || grep -q "^skipped ticks_not_shown=[1-9]" "$own/$s.txt" || echo "$s-not-skipped" >> "$red"
        grep -q "^handover .*within_bound=true" "$own/$s.txt" || echo "$s-jumps" >> "$red"
        walk "play=$own/$s.tape" "from=$from" "name=$at/$s-again" > "$own/$s-again.txt" || echo "$s-again" >> "$red"
        grep -q "^replay ticks_that_differ=0 of [1-9]" "$own/$s-again.txt" || echo "$s-again" >> "$red"
        walk "play=$own/$s.tape" "from=$from" skip=no "name=$at/$s-watched" > "$own/$s-watched.txt" || echo "$s-another-world" >> "$red"
        grep -q "^watched differs=[1-9].* scene_until=[1-9][0-9][0-9].* same_world_after=true" "$own/$s-watched.txt" || echo "$s-another-world" >> "$red"
        sed -n "s/^ran \(ticks=[0-9]* chain=[0-9a-f]*\).*/$s \1/p" "$own/$s.txt" >> "$own/$n.hashes"
        echo "$n: skipped at $k: $(sed -n 's/^skipped //p' "$own/$s.txt"); against the one who watches: $(sed -n 's/^watched //p' "$own/$s-watched.txt")" >> "$own/$n.say"
    done
}
# A fault in gate.blood of a copy: what it is, the text, what is put for it, and the line that must come of it. Two at a time, each
# with a build folder of its own: two builds in one take each other's sources.
plant() {
    scratch=$scratch/plant-$1; game=$scratch/faulty; mkdir -p "$scratch"; own=$out/scene/plant-$1; at=scene/plant-$1; mkdir -p "$own"; rm -rf "$game"; cp -R pkg/walk/game/src "$game"
    python3 -I -c 'import sys; p, a, b = sys.argv[1:]; s = open(p).read(); assert s.count(a) == 1, a; open(p, "w").write(s.replace(a, b))' "$game/gate.blood" "$3" "$4" || { echo "NOT PLANTED: $2"; : > "$out/scene/survived"; return; }
    one walk 1.6,8.4,-1.5708 && one out -4.3,10.2,2.16
    if grep -qx -- "$5" "$own"/*.red; then echo "caught:   $2 ($5)"; else echo "SURVIVED: $2; red: $(cat "$own"/*.red | tr '\n' ' ')"; : > "$out/scene/survived"; fi
    rm -rf "$scratch"
}
if [ -n "$plants" ]; then
    moments=260
    plant 1 "the picture is given back in a tenth of a second" ".GivePicture => to.give_eyes(1.8)" ".GivePicture => to.give_eyes(0.1)" walk-jumps &
    plant 2 "the picture is taken at once" "to.take_eyes(c.inst, high(), 1.8)" "to.take_eyes(c.inst, high(), 0.0)" walk-jumps &
    wait
    plant 3 "whoever skips has the gate up at once" "{ g.control.skip() }" "{ g.control.skip(); if g.gate == 0 { g.gate = GATE_TICKS } }" walk-skip-260-another-world &
    plant 4 "a skip ends the scene there and then" "{ g.control.skip() }" "{ g.scripts.drop(g.scene) }" walk-skip-260-another-world &
    wait
    [ ! -e "$out/scene/survived" ] || { echo "RED: not every fault was caught"; exit 1; }
    echo "GREEN: every fault was caught"; exit 0
fi
# The first makes the game's image, the others find it kept.
walk "script=$tapes/walk.pad" name=scene/first from=1.6,8.4,-1.5708 > "$own/first.txt" || { cat "$own/first.txt"; echo "RED: the first tape did not run"; exit 1; }
for s in $starts; do one "${s%%:*}" "${s#*:}" & done
# By the clock, with nobody at the screen: to the mark, a third of a second of the scene, the button, and on.
printf '10\n110 left=0,1\n20\n5 east\n700\n60 left=0,1\n30\n' > "$own/frames.pad"
walk "live=$own/frames.pad" from=1.6,8.4,-1.5708 name=scene/frames > "$own/frames.txt" || echo frames > "$own/frames.red"
wait
walk "play=$own/frames.tape" from=1.6,8.4,-1.5708 name=scene/frames-again > "$own/frames-again.txt" || echo frames-again >> "$own/frames.red"
grep -q "^replay ticks_that_differ=0 of [1-9]" "$own/frames-again.txt" || echo frames-again >> "$own/frames.red"
walk "play=$own/frames.tape" from=1.6,8.4,-1.5708 skip=no name=scene/frames-watched > "$own/frames-watched.txt" || echo frames-another-world >> "$own/frames.red"
grep -q "^watched differs=[1-9].* scene_until=[1-9][0-9][0-9].* same_world_after=true" "$own/frames-watched.txt" || echo frames-no-scene >> "$own/frames.red"
grep -q "^skipped ticks_not_shown=[1-9]" "$own/frames-again.txt" || echo frames-not-skipped >> "$own/frames.red"

: > "$own/hashes.txt"
for s in $starts; do n=${s%%:*}; cat "$own/$n.say"; cat "$own/$n.hashes" >> "$own/hashes.txt"; done
grep "^no window" "$own/frames.txt" | sed 's/^/frames: /'
sed -n 's/^watched /frames: /p' "$own/frames-watched.txt"
red=$(cat "$own"/*.red 2>/dev/null | tr '\n' ' ')
if [ -n "$write" ]; then cp "$own/hashes.txt" "$tapes/hashes.txt"; echo "written: $tapes/hashes.txt"
elif ! cmp -s "$own/hashes.txt" "$tapes/hashes.txt"; then red="$red other-hashes"; diff "$tapes/hashes.txt" "$own/hashes.txt" | head -20; fi
if [ -n "$red" ]; then echo "RED: did not hold: $red"; exit 1; fi
echo "GREEN: $(wc -l < "$own/hashes.txt" | tr -d ' ') tapes: both hand-overs within the bound, every tape plays again, whoever skips has the world of whoever watches"
