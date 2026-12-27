#!/bin/sh
# Builds and runs the reproduction twice: with `--short`, as it does not trap, and as it does. No window. It builds in a
# temporary folder of its own with a copy of vendor/bgpu, because a workspace may not reach outside its folder.
# Exit: 0 bgpu is at fault as described; 1 it is mended (then `clusters` in frames_bgpu.blood may move to where one would
# look for it); 2 not made.
set -u
here=$(cd "$(dirname "$0")" && pwd)
root=$(cd "$here/../../.." && pwd)
work=$(mktemp -d) || exit 2
trap 'rm -rf "$work"' EXIT
mkdir -p "$work/buffer-sizes" && cp -R "$here/src" "$here/package.blood" "$work/buffer-sizes/" && cp "$here/workspace.blood" "$work/" && cp -R "$root/vendor/bgpu/pkg" "$work/bgpu" || exit 2
cd "$work" || exit 2
blood build buffer_sizes.main -o "$work/run" || exit 2
echo "== one array of the first group's three has no length"
"$work/run" --short || exit 2
echo "== none of the three has"
if "$work/run"; then echo "mended"; exit 1; fi
echo "traps, as described"
