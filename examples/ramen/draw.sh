#!/bin/bash
# Builds the ramen stall and draws it, off screen, with no window and no sound:
#
#   examples/ramen/draw.sh           out/ramen.png and out/ramen.mp4 (10 seconds, 60 frames a second; needs ffmpeg)
#   examples/ramen/draw.sh --still   only the picture
#   examples/ramen/draw.sh --film    only the film
#
# Exit: 0 made and checked, 1 something is wrong with what was made, 2 not made.
set -uo pipefail
cd "$(dirname "$0")/../.." || exit 2
PATH=$HOME/.blood/bin:$PATH
what=${1:-both}
case $what in both|--still|--film) ;; *) echo "usage: draw.sh [--still | --film]" >&2; exit 2 ;; esac
[ "$what" = --still ] || command -v ffmpeg >/dev/null || { echo "ramen REFUSED: the film needs ffmpeg" >&2; exit 2; }
mkdir -p out
tools/quiet.sh wait

# Built to a new name and moved into place: a program copied over itself is killed at its next start on macOS (docs/lessons.md).
blood build ramen.main --release -o out/ramen.new >out/ramen-build.log 2>&1 || { cat out/ramen-build.log >&2; echo "ramen REFUSED: it does not build" >&2; exit 2; }
mv -f out/ramen.new out/ramen

if [ "$what" != --film ]; then
    out/ramen look --fine --out out || { echo "ramen RED: no picture" >&2; exit 1; }
fi
if [ "$what" != --still ]; then
    out/ramen film --fine | ffmpeg -y -loglevel error -f rawvideo -pix_fmt rgba -s 2560x1664 -framerate 60 -i - -an \
        -vf scale=out_color_matrix=bt709:out_range=tv,format=yuv420p -c:v libx264 -preset medium -crf 16 -x264-params aq-mode=3 \
        -colorspace bt709 -color_primaries bt709 -color_trc bt709 -movflags +faststart out/ramen-new.mp4 || { echo "ramen RED: no film" >&2; exit 1; }
    frames=$(ffprobe -v error -count_packets -select_streams v -show_entries stream=nb_read_packets -of csv=p=0 out/ramen-new.mp4 | tr -d ,)
    [ "$frames" = 600 ] || { echo "ramen RED: the film has $frames frames, not 600" >&2; exit 1; }
    mv -f out/ramen-new.mp4 out/ramen.mp4
fi
echo "ramen GREEN: $(ls out/ramen.png out/ramen.mp4 2>/dev/null | tr '\n' ' ')"
