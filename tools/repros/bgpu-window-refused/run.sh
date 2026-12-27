#!/bin/sh
# bgpu-window at v0.1.3 is refused by Blood 0.0.24 (`view_escapes` in `describe_shell`), so no
# program that opens a window through it builds, on any system.
#
# Two steps. The first builds the few lines in probe/src/probe.blood, which have the shape of
# the refused line, under each Blood named (default: 0.0.24). The second, if a bgpu checkout is
# given as BGPU, checks its window package as it is. Ends in REPRODUCED or NOT REPRODUCED;
# exit 0 for both.
#
#     tools/repros/bgpu-window-refused/run.sh                 # the few lines, Blood 0.0.24
#     BLOODS="0.0.23 0.0.24" BGPU=vendor/bgpu tools/repros/bgpu-window-refused/run.sh
here=$(cd "$(dirname "$0")" && pwd -P)
command -v blood >/dev/null 2>&1 || PATH="$HOME/.blood/bin:$PATH"
bgpu=${BGPU:+$(cd "$BGPU" && pwd -P)}
tmp=$(mktemp -d "${TMPDIR:-/tmp}/repro.XXXXXX") || exit 1
trap 'rm -rf "$tmp"' EXIT
seen=no
for v in ${BLOODS:-0.0.24}; do
    mkdir -p "$tmp/$v/probe/src"
    printf 'Workspace {\n    members: ["probe"]\n    toolchain: "%s"\n}\n' "$v" > "$tmp/$v/workspace.blood"
    cp "$here/probe/package.blood" "$tmp/$v/probe/" && cp "$here/probe/src/probe.blood" "$tmp/$v/probe/src/"
    out=$(cd "$tmp/$v" && BLOOD_NO_VERDICT_CACHE=1 blood test probe </dev/null 2>&1)
    is=$(cd "$tmp/$v" && blood --version)
    counts=$(echo "$out" | grep -oE 'executed=[0-9]+ passed=[0-9]+ failed=[0-9]+ skipped=[0-9]+ refused=[0-9]+' | tail -1)
    why=$(echo "$out" | grep -oE 'rejected [a-z_]+' | head -1)
    echo "the few lines, $is, $(uname -sm): ${counts:-no counts} ${why}"
    case "$v:$why" in 0.0.24:"rejected view_escapes") seen=yes ;; esac
    [ -n "$counts" ] || echo "$out"
done
if [ -n "$bgpu" ]; then   # a copy, so the checkout is untouched and the Blood is the one named
    mkdir -p "$tmp/bgpu" && cp -R "$bgpu/pkg" "$tmp/bgpu/pkg"
    printf 'Workspace {\n    members: ["pkg/*"]\n    toolchain: "0.0.24"\n}\n' > "$tmp/bgpu/workspace.blood"
    out=$(cd "$tmp/bgpu" && blood check pkg/bgpu-window </dev/null 2>&1)
    echo "bgpu-window as it is at $(cd "$bgpu" && git describe --tags 2>/dev/null), $(cd "$tmp/bgpu" && blood --version):"
    echo "$out" | grep -E 'rejected|^ *at |^ *[0-9]+ \||refused|^ok' | sed 's/^/    /'
    sed -i.bak 's/for list in \[i.requests, i.events\] {/for list in [i.requests.clone(), i.events.clone()] {/' "$tmp/bgpu/pkg/bgpu-window/wayland.blood"
    echo "the same with line 138 changed to clone both lists:"
    (cd "$tmp/bgpu" && blood check pkg/bgpu-window </dev/null 2>&1) | grep -E 'rejected|refused|^ok' | sed 's/^/    /'
fi
if [ "$seen" = yes ]; then echo "REPRODUCED"; else echo "NOT REPRODUCED"; fi
