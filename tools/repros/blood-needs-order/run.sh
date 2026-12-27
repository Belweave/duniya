#!/bin/sh
# What a deriver is handed as a function's `needs` row depends on what was built before.
#
# One deriver writes out the `needs` row of a function in the order it came. The same source is
# built twice: once in a folder where an earlier version of the file (two of the six services)
# was built first, and once in a folder that has built nothing. Ends in REPRODUCED (the two rows
# differ) or NOT REPRODUCED; exit 0 for both.
here=$(cd "$(dirname "$0")" && pwd -P)
command -v blood >/dev/null 2>&1 || PATH="$HOME/.blood/bin:$PATH"
echo "$(blood --version), $(uname -sm)"
tmp=$(mktemp -d "${TMPDIR:-/tmp}/repro.XXXXXX") || exit 1
trap 'rm -rf "$tmp"' EXIT
row() {   # row FOLDER: the row the deriver saw, from the failing assert
    out=$(cd "$1" && BLOOD_NO_VERDICT_CACHE=1 blood test probe </dev/null 2>&1)
    echo "$out" | grep -F ' != ' | sed 's/ != .*//' | head -1
    echo "$out" | grep -qE 'executed=1 ' || { echo "$out" >&2; echo "COULD NOT RUN" >&2; }
}
for kind in after-an-earlier-build fresh; do
    mkdir -p "$tmp/$kind/probe/src"
    cp "$here/workspace.blood" "$tmp/$kind/" && cp "$here/probe/package.blood" "$tmp/$kind/probe/"
done
cp "$here/steps/1-two-services.blood" "$tmp/after-an-earlier-build/probe/src/probe.blood"
first=$(row "$tmp/after-an-earlier-build")
cp "$here/steps/2-six-services.blood" "$tmp/after-an-earlier-build/probe/src/probe.blood"
second=$(row "$tmp/after-an-earlier-build")
cp "$here/steps/2-six-services.blood" "$tmp/fresh/probe/src/probe.blood"
fresh=$(row "$tmp/fresh")
echo "written:                      Watch Helm Sessions Counter Zebra Apple"
echo "two services, built first:    $first"
echo "six, after that build:        $second"
echo "six, in a folder built fresh: $fresh"
[ -n "$second" ] && [ -n "$fresh" ] || { echo "COULD NOT RUN: a build gave no row"; exit 1; }
if [ "$second" = "$fresh" ]; then echo "NOT REPRODUCED"; else echo "REPRODUCED"; fi
