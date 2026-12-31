#!/usr/bin/env bash
# Makes the scenes of pkg/fbx/tools/recipes again, each as FBX and as GLB, with Baku (`ba`). The ones in Git were made so.
#   pkg/fbx/tools/make.sh [FOLDER]        pkg/fbx/tests unless told otherwise
set -euo pipefail
root=$(cd "$(dirname "$0")/../../.." && pwd)
to=${1:-$root/pkg/fbx/tests}
mkdir -p "$to"; to=$(cd "$to" && pwd)
command -v ba >/dev/null || { echo "make.sh: Baku (ba) is not here; the files in Git are the same scenes" >&2; exit 2; }
name=fbx-make-$$
# An FBX holds the path it was written to, three times: so they are made in a folder of no one, and even that is taken out below.
there=/tmp/duniya-fbx-scenes
mkdir "$there" || { echo "make.sh: $there is there already: another run, or what one left; look at it, and take it away" >&2; exit 2; }
trap 'ba --session "$name" session.shutdown >/dev/null 2>&1 || true; rm -rf "$there"' EXIT
ba --session "$name" session.reset --width 64 --height 64 --fps 30 >/dev/null
ba --session "$name" script.run --path "$root/pkg/fbx/tools/recipes/scenes.js" --root "$there" --params "{\"dir\":\"$there\"}"
# What a program writes of the machine it ran on goes: in an FBX the folder, by words of the same length, and in a picture its EXIF.
python3 - "$there" <<'END'
import pathlib, struct, sys
here = pathlib.Path(sys.argv[1])
for f in here.glob("*.fbx"):
    b = f.read_bytes()
    # A Mac writes it with what /tmp stands for.
    for was in (str(here.resolve()).encode() + b"/", str(here).encode() + b"/"): b = b.replace(was, b"/made-in-baku".ljust(len(was) - 1, b"-") + b"/")
    f.write_bytes(b)
for f in here.glob("*.png"):
    b = f.read_bytes(); out, at = b[:8], 8
    while at + 12 <= len(b):
        end = at + 12 + struct.unpack(">I", b[at:at + 4])[0]
        if b[at + 4:at + 8] != b"eXIf": out += b[at:end]
        at = end
    f.write_bytes(out)
END
cp "$there"/*.fbx "$there"/*.glb "$there"/*.png "$to"; chmod 644 "$to"/*
ls -l "$to"
