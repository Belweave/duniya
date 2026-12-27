#!/bin/sh
# fetch.sh: gets the motion-capture files named in SOURCES.md into data/, and checks each against its SHA-256 there.
# Files that are present and right are not fetched again.
#
#   fetch.sh            fetch what is missing or wrong, then check all. A first fetch is about 30 MB and takes some minutes:
#                       the Internet Archive wants its requests one at a time and slowly
#   fetch.sh --verify   only check; fetch nothing
#
# Exit 0 if every file is there with the sum SOURCES.md gives, 1 if not.
set -eu
here=$(cd "$(dirname "$0")" && pwd -P)
data=$here/data
verify=0
case "${1:-}" in --verify) verify=1 ;; "") ;; *) echo "usage: fetch.sh [--verify]" >&2; exit 2 ;; esac
archive=https://zenodo.org/api/records/8127870/files/100STYLE.zip/content

# The rows of the two tables. 100STYLE: file, path in the archive, sum. CMU: file, capture, sum.
style() { sed -nE 's/^\| `([A-Za-z0-9_]+\.bvh)` \| `([A-Za-z0-9_/.]+)` \| [0-9]+ \| `([0-9a-f]{64})` \|$/\1 \2 \3/p' "$here/SOURCES.md"; }
cmu() { sed -nE 's/^\| `([0-9_]+\.(asf|amc))` \| `([0-9]{14})` \| [0-9]+ \| `([0-9a-f]{64})` \|$/\1 \3 \4/p' "$here/SOURCES.md"; }
sum_of() { if command -v sha256sum >/dev/null 2>&1; then sha256sum "$1"; else shasum -a 256 "$1"; fi | cut -d' ' -f1; }
right() { [ -f "$1" ] && [ "$(sum_of "$1")" = "$2" ]; }
[ "$(style | wc -l)" -gt 0 ] && [ "$(cmu | wc -l)" -gt 0 ] || { echo "fetch.sh: no files are listed in SOURCES.md" >&2; exit 1; }

if [ $verify -eq 0 ]; then
    # What comes from outside lands in a fresh folder and is moved into data/ only once its sum is right.
    incoming=$(mktemp -d "$here/.incoming.XXXXXX")
    trap 'rm -rf "$incoming"' EXIT
    keep() { # FOLDER FILE SUM
        if right "$incoming/$2" "$3"; then mkdir -p "$data/$1"; mv "$incoming/$2" "$data/$1/$2"
        else echo "fetch.sh: $2 came with another sum than SOURCES.md gives; it is not kept" >&2; return 1; fi
    }
    wanted=$(style | while read -r file member sum; do right "$data/100style/$file" "$sum" || echo "$member"; done)
    if [ -n "$wanted" ]; then
        echo "fetch.sh: $(echo "$wanted" | wc -l | tr -d ' ') files of 100STYLE, from Zenodo by byte range" >&2
        # shellcheck disable=SC2086
        python3 -I "$here/zip_range.py" "$archive" "$incoming" $wanted
        style | while read -r file member sum; do [ ! -f "$incoming/$file" ] || keep 100style "$file" "$sum" || true; done
    fi
    first=1
    cmu | while read -r file capture sum; do
        if right "$data/cmu/$file" "$sum"; then continue; fi
        for try in 1 2 3; do
            [ $first -eq 1 ] || sleep $((try * 8))
            first=0
            echo "fetch.sh: $file" >&2
            curl -sSfL --compressed -m 60 -A curl -o "$incoming/$file" "https://web.archive.org/web/${capture}id_/http://mocap.cs.cmu.edu/subjects/${file%%[_.]*}/$file" || continue
            if keep cmu "$file" "$sum"; then break; fi
        done
    done
fi
bad=0
for row in $(style | sed 's/ .* /,/; s/^/100style\//') $(cmu | sed 's/ .* /,/; s/^/cmu\//'); do
    right "$data/${row%%,*}" "${row##*,}" || { echo "fetch.sh: ${row%%,*} is missing or does not have the sum SOURCES.md gives"; bad=1; }
done
[ $bad -eq 0 ] || exit 1
echo "fetch.sh: $(( $(style | wc -l) + $(cmu | wc -l) )) files have the sums SOURCES.md gives"
