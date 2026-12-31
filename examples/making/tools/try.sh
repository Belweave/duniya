#!/bin/sh
# The way from a small program to a thing, as its user goes it: in a folder of one's own that has nothing of the engine in it. Every example of this folder and the bucket of the guide's page `making` are made, each twice.
#
#   examples/making/tools/try.sh            RED when one is refused, has a fault, comes out otherwise the second time, or has other bytes than examples/making/same.txt, which holds for every kind of machine
#   examples/making/tools/try.sh --record   writes same.txt anew: for whoever changed a shape and meant to. Say why in the commit
#
# Planted faults: a number changed in src/wheel.blood: RED at `same`. another number in the guide's bucket: RED at `same`. `cos` made `sin` in forge's sin_cos_of: RED: ship, stair, tree and wheel have faults.
cd "$(dirname "$0")/../../.." || exit 1
root=$(pwd)
me="${DUNIYA_BIN:-$root/bin/duniya}"
[ -x "$me" ] || { echo "RED: there is no $me: build it first"; exit 1; }
at=$(mktemp -d "${TMPDIR:-/tmp}/making.XXXXXX") || exit 1
trap 'rm -rf "${at:?}"' EXIT
mkdir -p "$at/things/make" && : >"$at/duniya.project"
cp examples/making/src/*.blood "$at/things/make/" && rm "$at/things/make/making_tests.blood"
cd "$at" || exit 1
"$me" guide making | sed -n '/^    \/\/\/ A bucket/,/^    }$/p' | sed 's/^    //' >things/make/bucket.blood
[ -s things/make/bucket.blood ] || { echo "RED: the page \`making\` has no bucket"; exit 1; }
bad=0
for f in things/make/*.blood; do
    n=$(basename "$f" .blood)
    said=$("$me" thing-make "$f" 2>&1)
    case "$said" in "ok thing-make"*) ;; *) echo "RED: $n: $(echo "$said" | head -4)"; bad=1; continue ;; esac
    if echo "$said" | grep "FAULT" | grep -v '"tree" ends at'; then echo "RED: $n has a fault"; bad=1; fi
    again=$("$me" thing-make "$f" --bare 2>&1)
    echo "$again" | grep -q "^written" && { echo "RED: $n came out otherwise the second time"; bad=1; }
    echo "$again" | sed -n 's/^  file //p'
done >"$at/said"
grep "RED" "$at/said" && exit 1
grep "^things/" "$at/said" | sort >"$at/same.txt"
if [ "${1:-}" = --record ]; then cp "$at/same.txt" "$root/examples/making/same.txt"; echo "written: examples/making/same.txt, $(wc -l <"$at/same.txt" | tr -d ' ') things"; exit 0; fi
diff "$root/examples/making/same.txt" "$at/same.txt" || { echo "RED: other bytes than examples/making/same.txt, made on x86-64 Linux: see which above"; exit 1; }
# What is wrong is said, and nothing is written then.
printf 'namespace broken\npub fn make(mut shop: forge.Shop) { shop.give(forge.model("x")) \n' >things/make/broken.blood
printf 'namespace made_of\npub fn make(mut shop: forge.Shop) { let m = forge.model("made-of"); m.part("a", forge.box(glb.Vec3.ONE).of("cheese")); shop.give(m) }\n' >things/make/cheese.blood
"$me" thing-make things/make/broken.blood 2>&1 | grep -q "not_built" || { echo "RED: a program that is none was built"; exit 1; }
"$me" thing-make things/make/cheese.blood 2>&1 | grep -q "cheese" || { echo "RED: a stuff that nobody explained was taken"; exit 1; }
[ ! -e things/made-of.glb ] || { echo "RED: a refused thing was written"; exit 1; }
echo "GREEN: $(wc -l <"$at/same.txt" | tr -d ' ') things made twice in a folder of their own, sound, with the same bytes as on the other machines"
