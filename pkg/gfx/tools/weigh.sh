#!/bin/sh
# What each part of the picture moves between the chip and memory in a frame, and what its pictures hold: counted by the renderer's own lists, not measured, and held to the letter by
# `weight_tests.blood`, which also holds it against what the chip says it has. A chip that draws in tiles pays for these bytes more than for its sums.
#
#   pkg/gfx/tools/weigh.sh                                      an iPhone's screen held sideways, 2556 by 1179, with 1,064,960 dots reckoned
#   pkg/gfx/tools/weigh.sh --wide 1920 --high 1200 --dots 600000
set -u
root=$(cd "$(dirname "$0")/../../.." && pwd)
PATH=$HOME/.blood/bin:$PATH
export PATH
cd "$root" && mkdir -p pkg/gfx/out || exit 2
blood build gfx.look.main -o pkg/gfx/out/weigh >pkg/gfx/out/build-weigh.log 2>&1 || { cat pkg/gfx/out/build-weigh.log >&2; exit 2; }
exec pkg/gfx/out/weigh frame weigh "$@"
