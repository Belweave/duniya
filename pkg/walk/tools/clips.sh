#!/bin/sh
# Makes the clips of the grey room's figure: pkg/walk/out/clips.anim, from open motion data (tools/motion/SOURCES.md).
# Nothing it reads or writes is in Git. The data's licences are in that file and in pkg/walk/clips.txt.
#
#   clips.sh               takes the data that lies in tools/motion/data, and fetches what is missing or wrong (about 30 MB, from
#                          Zenodo and the Internet Archive; it says so before it does)
#   clips.sh --from DIR    takes the data from another checkout of this repository, DIR, and fetches nothing
#
# The files' SHA-256 sums are held either way. About ten seconds after the builds. Exit 0 when the file was made.
set -eu
here=$(cd "$(dirname "$0")" && pwd)
root=$(cd "$here/../../.." && pwd)
tmp=$(cd "${TMPDIR:-/tmp}" && pwd -P)
work=$tmp/duniya-walk-$(printf '%s' "$root" | cksum | cut -d' ' -f1)/clips
out=$root/pkg/walk/out
PATH=$HOME/.blood/bin:$PATH
export PATH
cd "$root"
motion=tools/motion
case "${1:-}" in
    --from) from=${2:?"clips.sh --from DIR"}
        [ -d "$from/$motion/data" ] || { echo "clips REFUSED: $from/$motion/data is not there"; exit 2; }
        mkdir -p $motion/data; cp -R "$from/$motion/data/." $motion/data/; verify=--verify ;;
    "") verify="" ;;
    *) sed -n '2,9p' "$0" | sed 's/^# \{0,1\}//'; exit 2 ;;
esac
if ! sh $motion/fetch.sh --verify > /dev/null 2>&1; then
    [ -z "$verify" ] || { echo "clips REFUSED: the data is not what $motion/SOURCES.md says"; exit 1; }
    echo "fetching the motion data"; sh $motion/fetch.sh
fi
mkdir -p "$out" "$work/runs" $motion/build
blood build motion.main --release -o $motion/build/motion > "$out/build.log" 2>&1 || { cat "$out/build.log"; exit 2; }
blood build --release --export-rt walk.main.main -o "$out/walk" > "$out/build.log" 2>&1 || { cat "$out/build.log"; exit 2; }
$motion/build/motion pkg/walk/runs.txt $motion/data/100style $motion/data/cmu "$work/runs"
rm -f "$work/100style"; ln -s "$root/$motion/data/100style" "$work/100style"
"$out/walk" "root=$root" "out=$out" "scratch=$work" toolchain=none "cook=$work"
rm -r "$work"
