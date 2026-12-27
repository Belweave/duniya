#!/bin/sh
# clean.sh OUT: removes try.sh's scratch folder OUT and the build stores Blood keeps for the
# packages assembled in it (under ~/.cache/blood/v1/ws). try.sh calls it; nothing else should.
out=${1:-}
case "$out" in */duniya-play-*) ;; *) echo "clean.sh: '$out' is not a scratch folder of try.sh"; exit 2 ;; esac
for o in "$HOME"/.cache/blood/v1/ws/*/origin; do
    [ -f "$o" ] && grep -q "\"physical_path\":\"$out/" "$o" && rm -rf "$(dirname "$o")"
done
rm -rf "$out"
exit 0
