#!/bin/sh
# A host keeps text in a std.hot box. Image one pushes a literal, a clone of a literal and a
# text built at run time; the host unloads image one, loads image two and reads them again.
# Ends in REPRODUCED (the host reads other text, or dies reading) or NOT REPRODUCED; exit 0 for both.
cd "$(dirname "$0")" || exit 1
command -v blood >/dev/null 2>&1 || PATH="$HOME/.blood/bin:$PATH"
case "$(uname -s)" in Darwin) ext=dylib ;; *) ext=so ;; esac
out="$PWD/out"
rm -rf "$out" && mkdir -p "$out"
echo "$(blood --version), $(uname -sm)"

build() {
    blood build "$@" </dev/null >"$out/build.log" 2>&1 && return 0
    cat "$out/build.log"
    echo "COULD NOT RUN: blood build $* failed"
    exit 1
}
build host.main --export-rt -o "$out/host"
build image.one --dev --emit dylib --state-type image.State -o "$out/one.$ext"
build image.two --dev --emit dylib --state-type image.State -o "$out/two.$ext"

"$out/host" "$out/one.$ext" "$out/two.$ext" >"$out/host.txt" 2>&1
code=$?
cat "$out/host.txt"
# Only the lines after the unload count.
after=$(awk 'seen { print } /^image one unloaded/ { seen = 1 }' "$out/host.txt")
if echo "$after" | grep -q 'DIFFERENT$'; then echo "REPRODUCED"; exit 0; fi
if [ "$code" -ge 128 ]; then echo "REPRODUCED (the host died reading the text: exit $code)"; exit 0; fi
if [ "$code" = 0 ] && [ "$(echo "$after" | grep -c 'same$')" = 3 ]; then echo "NOT REPRODUCED"; exit 0; fi
echo "COULD NOT RUN: the host exited $code without reading the text either way"
exit 1
