#!/bin/sh
# TEST BOX: a film of the figure going round the grey room, from the player's camera: pkg/walk/out/film.mp4, 30 pictures a
# second, no sound. It opens no window. Needs out/walk (walk.sh, try.sh), out/clips.anim (clips.sh) and ffmpeg.
#
#   film.sh [SCRIPT.pad]     the pad does what the script says (tapes/look/film.pad unless named)
#
# Its motion is of the 100STYLE dataset by Ian Mason (CC BY 4.0) and of the CMU Graphics Lab Motion Capture Database
# (mocap.cs.cmu.edu, made with funding from NSF EIA-0196217): say so wherever it is shown. It is written into the file too.
set -eu
here=$(cd "$(dirname "$0")" && pwd)
root=$(cd "$here/../../.." && pwd)
tmp=$(cd "${TMPDIR:-/tmp}" && pwd -P)
scratch=$tmp/duniya-walk-$(printf '%s' "$root" | cksum | cut -d' ' -f1)
out=$root/pkg/walk/out
cd "$root"
[ -f "$out/clips.anim" ] || { echo "film REFUSED: pkg/walk/tools/clips.sh makes the clips first"; exit 2; }
rm -rf "$scratch/film"; mkdir -p "$scratch/film" "$out/kept"
toolchain=$(sed -n 's/^ *toolchain: *"\([^"]*\)".*/\1/p' workspace.blood)
"$out/walk" "root=$root" "out=$out" "scratch=$scratch" "toolchain=$toolchain" "script=${1:-pkg/walk/tapes/look/film.pad}" name=film "film=$scratch/film"
ffmpeg -loglevel error -y -framerate 30 -i "$scratch/film/%05d.png" -an -c:v libx264 -crf 18 -pix_fmt yuv420p -movflags +faststart \
    -metadata title="TEST BOX: duniya, a grey room" \
    -metadata comment="Motion: the 100STYLE dataset, Ian Mason, CC BY 4.0; and mocap.cs.cmu.edu, created with funding from NSF EIA-0196217" "$out/film.mp4"
rm -r "$scratch/film"
echo "film $out/film.mp4"
