#!/bin/sh
# bgpu v0.1.3 on a Mac: a program holds the back ends for Vulkan, Direct3D 12 and OpenGL, the writers of their shaders, the
# readers of GLSL and SPIR-V and the writer of traces, whether it can use them or not.
#
# The probe opens a device and makes one compute pipeline from WGSL. It is built five times with `--release`: from bgpu as it is,
# and from copies in which `without.py` put what the probe never uses behind a constant that is false. Each is run, and its size
# said. The program is in ISSUE.md too.
#
#     run.sh                  # ends in REPRODUCED where bgpu as it is comes out at least a tenth larger than it need be
#     run.sh WORKSPACE ENTRY  # the same sizes of another program: a workspace that has bgpu in vendor/bgpu. It is not run
#
# Built in a new folder that is removed at the end. Ends in REPRODUCED or NOT REPRODUCED with why; exit 0 for both. Anything
# else is COULD NOT RUN, exit 1. bgpu is fetched at its tag; set BGPU_SRC to a checkout of it and that copy is built instead.
here=$(cd "$(dirname "$0")" && pwd -P)
command -v blood >/dev/null 2>&1 || PATH="$HOME/.blood/bin:$PATH"
no() { echo "COULD NOT RUN: $1"; exit 1; }
[ "$(uname -s)" = Darwin ] || no "it is about a Mac"
sed -n '/^```blood$/,/^```$/p' "$here/ISSUE.md" | sed '1d;$d' | cmp -s - "$here/probe/src/main.blood" || no "the program in ISSUE.md is not probe/src/main.blood"
tmp=$(mktemp -d "${TMPDIR:-/tmp}/repro.XXXXXX") || no "no temporary folder"
trap 'rm -rf "$tmp"; for o in "$HOME"/.cache/blood/v1/ws/*/origin; do [ -f "$o" ] && grep -q "$(basename "$tmp")/" "$o" && rm -rf "$(dirname "$o")"; done' EXIT
echo "$(blood --version), $(uname -sm)"
entry=${2:-probe.main}
mkdir "$tmp/as-it-is" || no "no copy"
if [ -n "${1:-}" ]; then cp -R "$1/." "$tmp/as-it-is/" || no "no copy of $1"
else
    cp -R "$here/workspace.blood" "$here/probe" "$tmp/as-it-is/" || no "no copy"
    if [ -n "${BGPU_SRC:-}" ]; then mkdir -p "$tmp/as-it-is/vendor/bgpu" && cp -R "$BGPU_SRC/pkg" "$tmp/as-it-is/vendor/bgpu/pkg" || no "BGPU_SRC has no folder pkg that can be copied"
    else GIT_TERMINAL_PROMPT=0 git clone -q --depth 1 --branch v0.1.3 https://github.com/Joseluk/bgpu.git "$tmp/as-it-is/vendor/bgpu" </dev/null >/dev/null 2>&1 || no "bgpu v0.1.3 could not be fetched (see BGPU_SRC in this script)"; fi
fi
make() { n=$1; shift
    [ $# = 0 ] || { cp -R "$tmp/as-it-is" "$tmp/$n" && python3 "$here/without.py" "$tmp/$n/vendor/bgpu/pkg" "$@"; } > "$tmp/$n.txt" 2>&1 || return
    (cd "$tmp/$n" && blood build --release "$entry" -o "$tmp/$n.bin" </dev/null) >> "$tmp/$n.txt" 2>&1; }
say() { n=$1; [ -x "$tmp/$n.bin" ] || { tail -5 "$tmp/$n.txt"; no "$n was not built"; }
    printf '%-34s %9s bytes, of it code %s' "$2" "$(stat -f %z "$tmp/$n.bin")" "$(size -m "$tmp/$n.bin" | sed -n 's/.*__text: \([0-9]*\).*/\1/p')"
    if [ "$entry" = probe.main ]; then ran=$(perl -e 'alarm 20; exec @ARGV' "$tmp/$n.bin" 2>&1) || no "$n: $ran"; echo "; $ran"; else echo; fi; }
# The copies are of bgpu as it is before it is built.
make no-dx12 Dx12 & make metal-only Dx12 Vulkan Gles & make metal-wgsl Dx12 Vulkan Gles readers & wait
make metal-wgsl-no-traces Dx12 Vulkan Gles readers traces & make as-it-is & wait
say as-it-is "bgpu as it is"
say no-dx12 "without Direct3D 12"
say metal-only "Metal alone"
say metal-wgsl "and WGSL alone"
say metal-wgsl-no-traces "and no traces"
a=$(stat -f %z "$tmp/as-it-is.bin"); b=$(stat -f %z "$tmp/metal-wgsl-no-traces.bin")
if [ $((a * 10)) -gt $((b * 11)) ]; then echo "REPRODUCED: $((a - b)) bytes, $(((a - b) * 100 / a)) of 100, that the program never uses"
else echo "NOT REPRODUCED: at most a tenth is not used"; fi
