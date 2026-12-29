#!/bin/sh
# The grey room as an app that needs nothing of ours: makes out/Grey Room.app and proves it with no window and no sound.
#
#   ship.sh            makes it; plays five tours' tapes in it, in a sandbox, to the development build's hashes and one picture;
#                      makes it once more with models in it, and plays a tape that pushes one;
#                      goes through the window's frames without one, draws the window's first picture off screen, and lets the development build play the session that was kept
#   ship.sh --plants   the same, then faults that must be caught: a pack that lies outside the bundle, a game half with one other
#                      number, and those of pkg/ship/tools/plant.py on the finished bundle
#   ship.sh --start    times cold and warm starts of the bundle that is there (hold the machine quiet: tools/quiet.sh run)
#   ship.sh --clean    removes the app, the proof and the scratch folders
#
# Wants out/clips.anim of pkg/walk (tools/clips.sh). The last line is GREEN or RED. About a minute, and the first build.
set -u
plants=${1:-}
here=$(cd "$(dirname "$0")" && pwd); root=$(cd "$here/../../.." && pwd); cd "$root" || exit 2
PATH=$HOME/.blood/bin:$PATH; export PATH
out=$root/pkg/walk/out; app="$root/out/Grey Room.app"; proof=$root/out/proof; json=pkg/walk/app/app.json
scratch=$(cd "${TMPDIR:-/tmp}" && pwd -P)/duniya-walk-ship-$(printf '%s' "$root" | cksum | cut -d' ' -f1)
case "${1:-}" in
    ''|--plants) ;;
    --start) exec python3 pkg/ship/tools/start.py "$app" ;;
    --clean) for o in "$HOME"/.cache/blood/v1/ws/*/origin; do [ -f "$o" ] && grep -q "\"physical_path\":\"$scratch/" "$o" && rm -rf "$(dirname "$o")"; done
        python3 pkg/ship/tools/ship.py --clean; rm -rf "$app" "$proof" "$scratch"; exit 0 ;;
    *) sed -n '2,15p' "$0" | sed 's/^# \{0,1\}//'; exit 2 ;;
esac
[ -f "$out/clips.anim" ] || { echo "RED: no clips: pkg/walk/tools/clips.sh makes them"; exit 2; }
[ ! -x tools/quiet.sh ] || tools/quiet.sh wait
red=""
mkdir -p "$out/kept" "$scratch"
blood build --release --export-rt walk.main.main -o "$out/walk" > "$out/build.log" 2>&1 || { cat "$out/build.log"; echo "RED: the development build was not built"; exit 2; }
version=$(sed -n 's/^ *toolchain: *"\([^"]*\)".*/\1/p' workspace.blood)
# A scratch of its own for each: two that assemble the half in one folder break each other.
walk() { s=$1; shift; mkdir -p "$scratch/$s"; "$out/walk" "root=$root" "out=$out" "scratch=$scratch/$s" "toolchain=$version" "$@" > "$out/ship-$s.txt" 2>&1; }
tours="tour pool stairs low corner"
walk tour script=pkg/walk/tapes/tour.pad name=ship-tour || red="$red development-tour"
for t in pool stairs low corner; do walk $t "script=pkg/walk/tapes/$t.pad" "name=ship-$t" & done; wait
# The pictures are of the tape: a script's look is rounded only on its way to the tape.
walk drawn "play=$out/ship-tour.tape" name=ship-tour frame=small shots=60,268 || red="$red development-pictures"
set --; for t in $tours; do [ -f "$out/ship-$t.tape" ] || red="$red development-$t"; set -- "$@" "$out/ship-$t.tape"; done
[ -z "$red" ] || { echo "RED:$red"; exit 1; }

python3 pkg/ship/tools/ship.py $json || { echo "RED: not shipped"; exit 1; }
python3 pkg/ship/tools/alone.py "$app" "$@" --pictures "60,268=$out" --pad pkg/walk/tapes/round.pad || red="$red alone"
# What its window shows first, drawn by the app itself through the deferred frame, off screen.
rm -rf "$proof/home-first"; mkdir -p "$proof/home-first"
env -i HOME="$proof/home-first" PATH=/usr/bin:/bin "$app/Contents/MacOS/$(plutil -extract CFBundleExecutable raw "$app/Contents/Info.plist")" first > "$out/ship-first.txt" 2>&1
grep '^picture first.png' "$out/ship-first.txt" || tail -2 "$out/ship-first.txt"
grep -q '^picture first.png frame=deferred .*kept=true' "$out/ship-first.txt" || red="$red first-picture"
walk back "play=$proof/session.tape" name=ship-back || red="$red session-played-by-the-development-build"
grep -E '^(NOTE|DIFFERS|figure ticks|replay)' "$out/ship-back.txt" | sed 's/^/the kept session, played by the development build: /'
grep -q '^replay ticks_that_differ=0 of [1-9]' "$out/ship-back.txt" && grep -q '^figure ticks_that_differ=0 of [1-9]' "$out/ship-back.txt" || red="$red session-differs"

# The same room with models in it: the app carries them, and has the development build's world. They are made here, in code, and are nobody's.
models=$scratch/models; list=$models/models.txt; mkdir -p "$models"
blood build --release props.maker.main -o "$scratch/made" > "$out/build-made.log" 2>&1 && "$scratch/made" "$models" 128 > /dev/null || red="$red models-not-made"
printf 'crate.glb at=0.9,0,1.4 loose\nbarrel.glb at=-1.2,0,2 loose\ntable.glb at=-3,0,4 turned=0.4\nplant.glb at=3,0,1\nlantern.glb at=-3,0.77,4 loose\n' > "$list"
echo "Made by pkg/props (src/made.blood), under Duniya's own licence." > "$models/credits.txt"
printf '10\n170 left=-0.56,0.83\n40\n' > "$models/to-it.pad"
walk with "script=$models/to-it.pad" name=ship-with "with=$list" || red="$red development-with-models"
python3 pkg/ship/tools/ship.py $json --out "$proof/with" --models "$list" > "$proof/with.txt" 2>&1 || { tail -5 "$proof/with.txt"; red="$red models-not-shipped"; }
grep -E 'bytes  pack .*(glb|all)' "$proof/with.txt"
carried=$(python3 pkg/ship/tools/alone.py "$proof/with/Grey Room.app" "$out/ship-with.tape" 2>&1) || red="$red models-not-carried"
echo "$carried" | grep -E '^(ship-with|NOT HELD|GREEN|RED)' | sed 's/^/with models: /'

if [ "$plants" = --plants ]; then
    one=$out/ship-tour.tape; planted=$proof/planted
    must() { want=$1; name=$2; shift 2; "$@" > "$proof/$name.txt" 2>&1; got=$?
        if [ $got = "$want" ]; then echo "as it must: $name: $(grep -E 'NOT HELD|GREEN' "$proof/$name.txt" | head -1 | cut -c1-230)"; else echo "NOT AS IT MUST: $name ended $got, not $want"; tail -5 "$proof/$name.txt"; red="$red $name"; fi; }
    rm -rf "$planted"; mkdir -p "$planted"; cp -Rc "$app" "$planted/"
    rm "$planted/Grey Room.app/Contents/Resources/clips.anim"; ln -s "$out/clips.anim" "$planted/Grey Room.app/Contents/Resources/clips.anim"
    must 1 needs-a-file-outside python3 pkg/ship/tools/alone.py "$planted/Grey Room.app" "$one"
    must 0 the-same-with-the-sandbox-off python3 pkg/ship/tools/alone.py "$planted/Grey Room.app" "$one" --open
    rm -rf "$planted"; mkdir -p "$planted/half"; cp pkg/walk/game/src/*.blood "$planted/half/"
    sed 's/^pub const WALK: f32 = 1.5/pub const WALK: f32 = 1.6/' pkg/walk/game/src/game.blood > "$planted/half/game.blood"
    cmp -s pkg/walk/game/src/game.blood "$planted/half/game.blood" && red="$red the-number-was-not-planted"
    must 0 another-half-is-shipped python3 pkg/ship/tools/ship.py $json --half "$planted/half" --out "$planted"
    must 1 another-half-plays-otherwise python3 pkg/ship/tools/alone.py "$planted/Grey Room.app" "$one"
    rm -rf "$planted"
    # The app with one of its models gone, and with another one in its place under the same name.
    mkdir -p "$planted"; cp -Rc "$proof/with/Grey Room.app" "$planted/"; inside="$planted/Grey Room.app/Contents/Resources"
    rm "$inside/crate.glb"
    must 1 a-model-is-missing python3 pkg/ship/tools/alone.py "$planted/Grey Room.app" "$out/ship-with.tape" --open
    "$scratch/made" "$scratch/other" 64 > /dev/null; cp "$scratch/other/crate.glb" "$inside/crate.glb"
    must 1 another-model-is-another-room python3 pkg/ship/tools/alone.py "$planted/Grey Room.app" "$out/ship-with.tape" --open
    rm -rf "$planted"
    python3 pkg/ship/tools/plant.py --bundle "$app" || red="$red bundle-rules"
fi
if [ -n "$red" ]; then echo "RED:$red"; exit 1; fi
echo "GREEN: $app stands alone"
