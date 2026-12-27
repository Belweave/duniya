#!/bin/sh
# bgpu v0.1.3 on Metal: timestamps resolved in the submission of the pass that wrote them are
# sometimes the frame before's, so a pass ends before it begins.
#
# The probe draws 4000 frames of one render pass (one triangle, 64x64, no window) that writes its
# begin and end timestamps, resolves them in the same encoder, submits and waits. It counts the
# frames whose end is earlier than their begin, the frames whose begin is the frame before's, and
# the frames whose begin was not there yet. It is a race: the counts differ from run to run.
# FRAMES=N draws another number of frames.
#
#     run.sh                 # ends in REPRODUCED where the fault is
#     run.sh --workaround    # resolves after poll() instead: ends in NOT REPRODUCED
#
# Built and run in a new folder that is removed at the end. Ends in REPRODUCED or NOT REPRODUCED
# with why; exit 0 for both. Anything else is COULD NOT RUN, exit 1.
#
# Needs the network once, to fetch bgpu v0.1.3 as its README says. Without it, set BGPU_SRC to a
# checkout of bgpu at v0.1.3 (the folder that holds `pkg`) and that copy is built instead.
here=$(cd "$(dirname "$0")" && pwd -P)
command -v blood >/dev/null 2>&1 || PATH="$HOME/.blood/bin:$PATH"
how=""
case "$#:${1:-}" in 0:) ;; 1:--workaround) how="--workaround" ;; *) echo "COULD NOT RUN: the only option is --workaround"; exit 1 ;; esac
# ISSUE.md carries the probe's source, and what is sent must be what was run.
sed -n '/^```blood$/,/^```$/p' "$here/ISSUE.md" | sed '1d;$d' | cmp -s - "$here/probe/src/main.blood" || { echo "COULD NOT RUN: the program in ISSUE.md is not probe/src/main.blood"; exit 1; }
tmp=$(mktemp -d "${TMPDIR:-/tmp}/repro.XXXXXX") || { echo "COULD NOT RUN: no temporary folder"; exit 1; }
trap 'rm -rf "$tmp"' EXIT
cp -R "$here/workspace.blood" "$here/probe" "$tmp/" || { echo "COULD NOT RUN: no copy"; exit 1; }
cd "$tmp" || exit 1
echo "$(blood --version), $(uname -sm)"
if [ -n "${BGPU_SRC:-}" ]; then
    mkdir -p vendor/bgpu && cp -R "$BGPU_SRC/pkg" vendor/bgpu/pkg || { echo "COULD NOT RUN: BGPU_SRC has no folder pkg that can be copied"; exit 1; }
    echo "bgpu $(git -C "$BGPU_SRC" describe --tags --always 2>/dev/null || echo "of an unknown version"), a local copy (BGPU_SRC)"
else
    GIT_TERMINAL_PROMPT=0 git clone -q --depth 1 --branch v0.1.3 https://github.com/Joseluk/bgpu.git vendor/bgpu </dev/null >/dev/null 2>&1 \
        || { echo "COULD NOT RUN: bgpu v0.1.3 could not be fetched (see BGPU_SRC in this script)"; exit 1; }
    echo "bgpu v0.1.3 ($(git -C vendor/bgpu rev-parse --short HEAD)), fetched"
fi
built=$(blood build --release probe.main -o out/probe </dev/null 2>&1) || { echo "$built" | tail -5; echo "COULD NOT RUN: the probe did not build"; exit 1; }
out=$(./out/probe ${FRAMES:-4000} $how 2>&1)
echo "$out"
last=$(echo "$out" | tail -n 1)
# num NAME: the number after NAME= in the probe's last line.
num() { echo "$last" | sed -n "s/.*[: ]$1=\([0-9][0-9]*\).*/\1/p"; }
frames=$(num frames); early=$(num end_before_begin); again=$(num begin_of_frame_before); unwritten=$(num unwritten)
[ -n "$frames" ] && [ -n "$early" ] && [ -n "$again" ] && [ -n "$unwritten" ] || { echo "COULD NOT RUN: the probe did not say either way"; exit 1; }
[ "$frames" -gt 1 ] || { echo "COULD NOT RUN: one frame has no frame before it to compare with"; exit 1; }
[ "$unwritten" -lt "$frames" ] || { echo "COULD NOT RUN: no frame's begin was written at all"; exit 1; }
if [ $((early + again + unwritten)) -gt 0 ]; then echo "REPRODUCED"; exit 0; fi
echo "NOT REPRODUCED: all $frames frames ended after they began, and began after the frame before"
