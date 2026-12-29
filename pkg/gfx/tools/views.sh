#!/bin/sh
# What one, two and four views of a frame take the chip, whole, with less, and as a drawing, on 1920 by 1200 (or --wide W --high H). It needs a quiet machine and waits for one (tools/quiet.sh: exit 75 if it
# never was). A picture of each setting is left in pkg/gfx/out/views.
#
#   pkg/gfx/tools/views.sh [--rounds 5]
set -u
root=$(cd "$(dirname "$0")/../../.." && pwd)
PATH=$HOME/.blood/bin:$PATH
export PATH
cd "$root" && mkdir -p pkg/gfx/out/views || exit 2
blood build gfx.look.main --release -o pkg/gfx/out/views/look >pkg/gfx/out/build-views.log 2>&1 || { cat pkg/gfx/out/build-views.log >&2; exit 2; }
exec tools/quiet.sh run pkg/gfx/out/views/look frame views --wide 1920 --high 1200 --out pkg/gfx/out/views "$@"
