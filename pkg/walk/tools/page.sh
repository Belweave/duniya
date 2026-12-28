#!/bin/sh
# The grey room as a page: makes out/page, a folder any plain web server can serve, says its size by part, and proves it in a real
# browser with no window and no sound.
#
#   page.sh            makes it; plays six tours' tapes in it to the development build's hashes; draws two ticks and holds them against the same
#                      frame drawn natively; made-up keys, mouse and pad; what a visitor is told who cannot play; loading and frame times
#   page.sh --make     only makes the folder, held by its rules
#   page.sh --look     serves the folder at an address on this machine alone, until Ctrl-C; makes it first if it is not there
#   page.sh --long     the same as with no word, and two minutes of walking round with the memory looked at
#   page.sh --plants   the same as with no word, then faults that must be caught, each in a browser (pkg/page/tools/plant.py)
#   page.sh --clean    removes the page, the proof and the scratch folders
#
# Wants out/clips.anim of pkg/walk (tools/clips.sh). Without a browser the page is made and held by its rules, and the last line says that it
# was not played. The last line is GREEN or RED. About three minutes beside other work; the plants are four more.
set -u
here=$(cd "$(dirname "$0")" && pwd); root=$(cd "$here/../../.." && pwd); cd "$root" || exit 2
PATH=$HOME/.blood/bin:$PATH; export PATH
out=$root/pkg/walk/out; page=$root/out/page; proof=$root/out/page-proof; json=pkg/walk/app/app.json
scratch=$(cd "${TMPDIR:-/tmp}" && pwd -P)/duniya-walk-page-$(printf '%s' "$root" | cksum | cut -d' ' -f1)
case "${1:-}" in
    ''|--make|--look|--long|--plants) ;;
    --clean) for o in "$HOME"/.cache/blood/v1/ws/*/origin; do [ -f "$o" ] && grep -q "\"physical_path\":\"$scratch/" "$o" && rm -rf "$(dirname "$o")"; done
        python3 pkg/page/tools/page.py --clean; rm -rf "$page" "$proof" "$scratch" "$out"/page-*; exit 0 ;;
    *) sed -n '2,17p' "$0" | sed 's/^# \{0,1\}//'; exit 2 ;;
esac
[ -f "$out/clips.anim" ] || { echo "RED: no clips: pkg/walk/tools/clips.sh makes them"; exit 2; }
if [ "${1:-}" = --make ] || { [ "${1:-}" = --look ] && [ ! -f "$page/index.html" ]; }; then python3 pkg/page/tools/page.py $json || { echo "RED: not made"; exit 1; }; fi
[ "${1:-}" != --make ] || { echo "GREEN: $page is made; it was not played"; exit 0; }
if [ "${1:-}" = --look ]; then
    port=${DUNIYA_PORT:-8460}
    echo "Open http://127.0.0.1:$port/ in Chrome, Edge or Brave. Ctrl-C ends it."
    exec python3 -m http.server --bind 127.0.0.1 -d "$page" "$port"
fi
[ ! -x tools/quiet.sh ] || tools/quiet.sh wait
red=""
mkdir -p "$out/kept" "$scratch"
blood build --release --export-rt walk.main.main -o "$out/walk" > "$out/build.log" 2>&1 || { cat "$out/build.log"; echo "RED: the development build was not built"; exit 2; }
version=$(sed -n 's/^ *toolchain: *"\([^"]*\)".*/\1/p' workspace.blood)
# A scratch of its own for each: two that assemble the half in one folder break each other.
walk() { s=$1; shift; mkdir -p "$scratch/$s"; "$out/walk" "root=$root" "out=$out" "scratch=$scratch/$s" "toolchain=$version" "$@" > "$out/page-$s.txt" 2>&1; }
rm -f "$out"/page-*.tape "$out"/page-*.log
walk tour script=pkg/walk/tapes/tour.pad name=page-tour || red="$red development-tour"
for t in pool stairs low corner round; do walk $t "script=pkg/walk/tapes/$t.pad" "name=page-$t" & done
python3 pkg/page/tools/page.py --twin $json > "$out/page-made.txt" 2>&1 || red="$red not-made"
wait
cat "$out/page-made.txt"
for t in tour pool stairs low corner round; do [ -f "$out/page-$t.tape" ] || red="$red development-$t"; done
[ -z "$red" ] || { echo "RED:$red"; exit 1; }
twin=$(sed -n 's/^twin //p' "$out/page-made.txt")

more=""; [ "${1:-}" != --long ] || more=memory
# shellcheck disable=SC2086  # no part, or one word
python3 pkg/walk/tools/page_check.py all $more --twin "$twin"; ended=$?
if [ $ended = 3 ]; then echo "GREEN: $page is made and held by its rules; NOT PLAYED, for there is no browser here"; exit 0; fi
[ $ended = 0 ] || red="$red page_check"
if [ "${1:-}" = --plants ]; then python3 pkg/page/tools/plant.py --page "$page" --twin "$twin" || red="$red plants"; fi
if [ -n "$red" ]; then echo "RED:$red"; exit 1; fi
echo "GREEN: $page plays as the program does: any plain web server can serve it (page.sh --look shows it here)"
