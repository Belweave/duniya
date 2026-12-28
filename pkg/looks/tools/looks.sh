#!/bin/sh
# looks.sh: every part of the look on one small stage, with it and without it. Off screen; no window, no sound.
#
#   pkg/looks/tools/looks.sh draw [FOLDER [NAME]]   the pictures, 1920x1200 from 1280x800 (default out/looks). NAME is how the wanted stages' names begin
#   tools/quiet.sh run pkg/looks/tools/looks.sh cost [NAME]
#                                                     THE TABLE: what each part adds to its frame in milliseconds of the chip, with the frame
#                                                     without it beside it. On a machine that does nothing else
#
# Exit: 0 done, 1 stopped, 2 not built or a wrong word, 3 a picture is black or flat.
cd "$(dirname "$0")/../../.." || exit 2
PATH=$HOME/.blood/bin:$PATH
mkdir -p out
# Built to a new name and moved into place: a program copied over itself is killed at its next start on macOS (docs/lessons.md).
blood build looks.main --release -o out/looks.new >out/looks-build.log 2>&1 || { cat out/looks-build.log >&2; exit 2; }
mv -f out/looks.new out/looks-program
case "${1:-}" in
    draw) exec out/looks-program draw "${2:-out/looks}" ${3:+"$3"} ;;
    cost) exec out/looks-program cost ${2:+"$2"} ;;
    *) sed -n '2,11p' "$0" >&2; exit 2 ;;
esac
