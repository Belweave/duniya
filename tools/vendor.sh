#!/bin/sh
# The two libraries under vendor/: the commits this repository names, and on them our own patches (vendor/patches/NAME.patch belongs to vendor/NAME;
# each says at its top why it is there and when it goes).
#
#   tools/vendor.sh          lays on each patch that is not on yet, and fails if a library differs from its commit by anything else
#   tools/vendor.sh --get    gets the commits first: for a new checkout, or after a library moved
#
# Safe to run twice; tools/check.sh runs it first. Planted fault: a line added to a file of vendor/bgpu that no patch names: RED.
cd "$(dirname "$0")/.." || exit 1
on() { patch -p1 -R -f -s -F0 --dry-run -d "vendor/$1" <"vendor/patches/$1.patch" >/dev/null 2>&1; }
each() { for p in vendor/patches/*.patch; do [ -f "$p" ] && basename "$p" .patch; done; }
if [ "${1:-}" = --get ]; then
    for n in $(each); do [ -f "vendor/$n/README.md" ] && on "$n" && patch -p1 -R -f -s -F0 -d "vendor/$n" <"vendor/patches/$n.patch"; done
    git submodule update --quiet --init --recursive || { echo "RED: could not get the two libraries under vendor/"; exit 1; }
elif [ $# -gt 0 ]; then echo "tools/vendor.sh [--get]"; exit 2; fi
for n in $(each); do
    on "$n" || patch -p1 -N -f -s -F0 -d "vendor/$n" <"vendor/patches/$n.patch" || { echo "RED: vendor/patches/$n.patch does not go on vendor/$n: the library moved, or was changed by hand"; exit 1; }
done
for n in bgpu bbox3d; do
    # A copy without Git's own files (private/tools/mini-run.sh) cannot be held against its commit.
    got=$(git -C "vendor/$n" status --porcelain 2>/dev/null) || continue
    [ "$(git -C "vendor/$n" rev-parse --show-prefix 2>/dev/null)" = "" ] || continue
    got=$(echo "$got" | sed 's/^...//' | sort); want=$(sed -n 's|^+++ b/||p' "vendor/patches/$n.patch" 2>/dev/null | sort)
    [ "$got" = "$want" ] || { echo "RED: vendor/$n differs from its commit in more than our patch:"; echo "$got"; exit 1; }
done
echo "ok: the libraries are their commits, with $(each | wc -l | tr -d ' ') patch of ours"
