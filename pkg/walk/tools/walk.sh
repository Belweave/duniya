#!/bin/sh
# TEST BOX: the grey room. With no word it builds the room and OPENS A WINDOW to walk about in (gamepad, or keyboard and
# mouse); Escape opens the pause menu, which can end it. It is heard on the
# machine's own loudspeaker; --quiet plays without. The other forms open no window and make no sound.
#
#   walk.sh                                    play. What you did is written to pkg/walk/out/session.tape and .log
#   walk.sh --replay [FILE.tape] [--shots T,T]  play a tape again and hold every tick against its .log (the last session's
#                                              unless named); --shots draws those ticks into pkg/walk/out/replay-T.png
#   walk.sh --script FILE [--name N] [--shots T,T] [--swap K:DIR]
#                                              the pad does what FILE says; writes out/N.tape, .log and out/N-T.png
#        with either: --body capsule  the capsule of the world is drawn and not the figure that follows it
#                     --view side|other|front --sheet FROM:EVERY:N   pictures beside one another, out/N-VIEW.png
#                     --from X,Z,YAW  the walker begins there: give the same to --replay
#        with --shots: --size WxH   how large the pictures are (1920x1200)
#                     --menu N   the pause menu is open in them, at its entry N, from 0
#                     --device keys|pad   whose buttons the prompts name (pad)
#                     --words no   nothing is written over them; also with --pace
#        with any form: --frame deferred|small   what draws: the deferred frame with the room's lamps and the torch (the default;
#                     it needs Metal, and without it the small one draws and this terminal says so), or the small renderer
#                     --with FILE.glb   (or .fbx) a model somebody brings stands in the light, to walk round and to push; as often as wanted. Or a
#                     list, FILE.txt, of lines such as `barrel.glb at=1,0,2 turned=0.5 loose`. --replay wants the same words. No window: add --script
#   walk.sh --pace [FILE.tape]                 no window and no picture: a tape's frames through the deferred path, sixty a second;
#                                              says what each part took and how many came late (tools/quiet.sh run ...)
#        with pictures or --pace: --without PART,PART   the deferred frame without contact, soft-shadows, occlusion, shadows, fog,
#                     reflections or transparents: to see what one gives, or costs
#   walk.sh --quiet                            plays with no sound, and opens no sound device
#   walk.sh --listen [FILE.tape] [--from-tick N] [--ticks N]
#                                              no window and no device: what a tape sounds like (the last session's unless named; from tick 1,
#                                              1200 ticks), as out/N.wav, a picture of it, and what the judge finds, a receipt
#   walk.sh --clean                            remove out/ and the build stores of the game half
#
# While the window is open, change a number in pkg/walk/game/src/game.blood and save: the new code runs some seconds later
# and you stay where you are. This terminal says so, or says why not.
#
# Exit: 0 done, every tick as written, the camera out of every wall; 1 not so; 2 not built, or a wrong word; 3 a session that was
# made in another room, which is not played.
set -u
here=$(cd "$(dirname "$0")" && pwd)
root=$(cd "$here/../../.." && pwd)
tmp=$(cd "${TMPDIR:-/tmp}" && pwd -P)
# Outside the checkout: Blood takes every .blood file under a member's folder for that member's.
scratch=$tmp/duniya-walk-$(printf '%s' "$root" | cksum | cut -d' ' -f1)
out=$root/pkg/walk/out
PATH=$HOME/.blood/bin:$PATH
export PATH

usage() { sed -n '2,36p' "$0" | sed 's/^# \{0,1\}//'; exit 2; }
what=play; file=""; name=""; shots=""; swap=""; more=""; listen=""; with=""; first=1; ticks=1200
while [ $# -gt 0 ]; do
    case "$1" in
        --replay) what=replay; name=${name:-replay}; case "${2:-}" in ''|--*) ;; *) file=$2; shift ;; esac; shift ;;
        --quiet) more="$more quiet=yes"; shift ;;
        --listen) what=replay; listen=yes; name=${name:-listen}; case "${2:-}" in ''|--*) ;; *) file=$2; shift ;; esac; shift ;;
        --from-tick) first=${2:-}; [ -n "$first" ] || usage; shift 2 ;;
        --ticks) ticks=${2:-}; [ -n "$ticks" ] || usage; shift 2 ;;
        --pace) what=replay; more="$more pace=yes"; name=${name:-pace}; case "${2:-}" in ''|--*) ;; *) file=$2; shift ;; esac; shift ;;
        --script) what=script; file=${2:-}; [ -n "$file" ] || usage; name=${name:-script}; shift 2 ;;
        --name) name=${2:-}; [ -n "$name" ] || usage; shift 2 ;;
        --shots) shots=${2:-}; [ -n "$shots" ] || usage; shift 2 ;;
        --swap) swap=${2:-}; [ -n "$swap" ] || usage; shift 2 ;;
        --body|--view|--sheet|--from|--frame|--without|--size|--menu|--device|--words) [ -n "${2:-}" ] || usage; more="$more ${1#--}=$2"; shift 2 ;;
        --with) [ -f "${2:-}" ] || { echo "walk REFUSED no_file: ${2:-} is not there: give the path of a .glb or an .fbx file, or of a list"; exit 2; }
            case "$2" in /*) w=$2 ;; *) w=$(pwd)/$2 ;; esac; with="$with
$w"; shift 2 ;;
        --clean)
            for o in "$HOME"/.cache/blood/v1/ws/*/origin; do
                [ -f "$o" ] && grep -q "\"physical_path\":\"$scratch/" "$o" && rm -rf "$(dirname "$o")"
            done
            rm -rf "$scratch" "$out"; echo "cleaned: $scratch, pkg/walk/out and the game half's build stores"; exit 0 ;;
        *) usage ;;
    esac
done
[ -z "$listen" ] || more="$more listen=$first:$ticks"
[ "$what" = replay ] && file=${file:-$out/session.tape}
mkdir -p "$out/kept" "$scratch"
cd "$root" || exit 2
if ! blood build --release --export-rt walk.main.main -o "$out/walk" > "$out/build.log" 2>&1; then
    cat "$out/build.log" >&2; echo "walk REFUSED: it was not built: see pkg/walk/out/build.log"; exit 2
fi
toolchain=$(sed -n 's/^ *toolchain: *"\([^"]*\)".*/\1/p' workspace.blood)
set -- "root=$root" "out=$out" "scratch=$scratch" "toolchain=$toolchain"
[ "$what" = replay ] && set -- "$@" "play=$file"
[ "$what" = script ] && set -- "$@" "script=$file"
[ -n "$name" ] && set -- "$@" "name=$name"
[ -n "$shots" ] && set -- "$@" "shots=$shots"
[ -n "$swap" ] && set -- "$@" "swap=$swap"
IFS='
'; for w in $with; do set -- "$@" "with=$w"; done; unset IFS
# shellcheck disable=SC2086  # none of these words holds a space
exec "$out/walk" "$@" $more
