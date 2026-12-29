#!/bin/sh
# The two libraries under vendor/: the commits this repository names, and on them our own patches (vendor/patches/NAME.patch belongs to vendor/NAME;
# each says at its top why it is there and when it goes).
#
#   tools/vendor.sh          lays on each patch that is not on yet, and fails if a library differs from its commit by anything else
#   tools/vendor.sh --get    gets the commits first: for a new checkout, or after a library moved
#
# Safe to run twice; tools/check.sh runs it first. A patch that has changed since it was laid on is taken off as it was then and laid on as it is now.
# Planted faults: a line added to a file of vendor/bgpu that no patch names, and one in a file that it does name: RED, and nothing is taken off.
cd "$(dirname "$0")/.." || exit 1
lay() { patch -p1 -f -s -F0 -d "vendor/$1" "$3" <"$2"; }
own_git() { [ -f "vendor/$1/README.md" ] && [ "$(git -C "vendor/$1" rev-parse --show-prefix 2>/dev/null || echo none)" = "" ]; }
changed() { git -C "vendor/$1" status --porcelain | sed 's/^...//' | sort; }
named() { sed -n 's|^+++ b/||p' "$1" 2>/dev/null | sort; }
# Whether this patch is what is on: it would come off to the last line, and no other file differs.
on() { patch -p1 -R -f -s -F0 --dry-run -d "vendor/$1" <"$2" >/dev/null 2>&1 && { ! own_git "$1" || [ "$(changed "$1")" = "$(named "$2")" ]; }; }
# What was laid on is kept beside the library's own Git, where no status sees it.
kept() { own_git "$1" && echo "$(git -C "vendor/$1" rev-parse --absolute-git-dir)/duniya.patch"; }
# Takes ours off, as it is or as it was: by the copy that was kept, or else by an older one of this repository.
off() {
    own_git "$1" && [ -n "$(changed "$1")" ] || return 0
    t=$(mktemp) || return 1
    for c in here kept $(git log --all --format=%H -- "vendor/patches/$1.patch" 2>/dev/null); do
        case $c in here) cp "vendor/patches/$1.patch" "$t" ;; kept) cp "$(kept "$1")" "$t" 2>/dev/null || continue ;; *) git show "$c:vendor/patches/$1.patch" >"$t" 2>/dev/null || continue ;; esac
        [ -s "$t" ] && on "$1" "$t" && { lay "$1" "$t" -R; break; }
    done
    rm -f "$t"
}
each() { for p in vendor/patches/*.patch; do [ -f "$p" ] && basename "$p" .patch; done; }
if [ "${1:-}" = --get ]; then
    for n in $(each); do off "$n"; done
    git submodule update --quiet --init --recursive || { echo "RED: could not get the two libraries under vendor/"; exit 1; }
elif [ $# -gt 0 ]; then echo "tools/vendor.sh [--get]"; exit 2; fi
for n in $(each); do
    p=vendor/patches/$n.patch
    if ! on "$n" "$p"; then
        off "$n"
        # Tried dry first: a patch that goes on by half leaves its scraps in the library.
        lay "$n" "$p" --dry-run >/dev/null 2>&1 && lay "$n" "$p" -N || { echo "RED: $p does not go on vendor/$n: the library moved, or was changed by hand"; ! own_git "$n" || changed "$n"; exit 1; }
    fi
    k=$(kept "$n") && cp "$p" "$k"
done
for n in bgpu bbox3d; do
    # A copy without Git's own files (private/tools/mini-run.sh) cannot be held against its commit.
    own_git "$n" || continue
    [ "$(changed "$n")" = "$(named "vendor/patches/$n.patch")" ] || { echo "RED: vendor/$n differs from its commit in more than our patch:"; changed "$n"; exit 1; }
done
echo "ok: the libraries are their commits, with $(each | wc -l | tr -d ' ') patch of ours"
