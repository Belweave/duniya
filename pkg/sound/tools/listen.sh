#!/bin/sh
# Judges a sound file for one who cannot hear it, and says that nobody listened. Makes no sound and opens no device.
#
#   pkg/sound/tools/listen.sh FILE.wav [--out DIR]   the report, and a picture of it in DIR (pkg/sound/out if not given)
#   pkg/sound/tools/listen.sh --scene FILE.wav       makes the test scene: footsteps round the listener, a wall that opens
#
# It builds the small program host.sound_tool.main. Only the receipt goes to standard output.
# Exit: 0 it was judged, whatever was found; 2 it was not.
set -u
here=$(cd "$(dirname "$0")" && pwd)
root=$(cd "$here/../../.." && pwd)
bin="$root/pkg/sound/out/sound-tool"
mkdir -p "$root/pkg/sound/out"
if ! (cd "$root" && blood build host.sound_tool.main --release -o "$bin") >"$root/pkg/sound/out/build.log" 2>&1; then
    cat "$root/pkg/sound/out/build.log" >&2
    echo "refused listen: build
what: the tool could not be built
next: read pkg/sound/out/build.log"
    exit 2
fi
if [ "${1:-}" = --scene ]; then shift; exec "$bin" scene "$@"; fi
if [ $# -eq 1 ]; then set -- "$1" --out "$root/pkg/sound/out"; fi
exec "$bin" listen "$@"
