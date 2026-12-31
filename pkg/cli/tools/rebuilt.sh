#!/bin/sh
# A program that is built anew while its daemon runs: the next call is answered by the new one, in the same world, and `status` says so.
#
# A new game in a scratch folder, made with a copy of bin/duniya. The world goes some ticks, the copy is written anew, and the world goes on: another process, the
# tick and the hash of one that was never stopped. Then once more with nothing changed: the same process. No window, no sound.
# The last line is `GREEN: ...` or `RED: ...`. Leaves nothing running and no scratch.
#
#   pkg/cli/tools/rebuilt.sh          DUNIYA_BIN names another program than bin/duniya
cd "$(dirname "$0")/../../.." || exit 1
ROOT=$(pwd)
BIN=${DUNIYA_BIN:-bin/duniya}
[ -x "$BIN" ] || { echo "RED: there is no $BIN: build it first"; exit 1; }
SCRATCH="${XDG_CACHE_HOME:-${TMPDIR:-/tmp}}"
mkdir -p "$SCRATCH" || exit 1
T=$(mktemp -d "$SCRATCH/duniya-rebuilt.XXXXXX") || exit 1
T=$(cd "$T" && pwd -P)
# The copy stands beside links to the engine's folders: a program finds them round itself.
mkdir -p "$T/engine/bin" && for d in "$ROOT"/*; do [ "$(basename "$d")" = bin ] || ln -s "$d" "$T/engine/"; done
cp "$BIN" "$T/engine/bin/duniya"
D="$T/engine/bin/duniya"
tidy() { [ -d "$T/yard" ] && (cd "$T/yard" && "$D" daemon-stop >/dev/null 2>&1); rm -rf "$T"; }
trap tidy EXIT
red() { echo "RED: $*"; exit 1; }
get() { python3 -I -c 'import json, sys
r = json.loads(sys.stdin.read())
if not r.get("ok"): sys.exit(str(r.get("error")))
r = r["result"]
print(r[sys.argv[1]] if sys.argv[1] in r else r)' "$1"; }
(cd "$T" && "$D" new yard --json >/dev/null) || red "no new game"
cd "$T/yard" || exit 1
"$D" load --json >/dev/null || red "it does not load"
"$D" step 40 --json >/dev/null || red "it does not step"
first=$("$D" status --json | get pid) || red "status: $first"
[ "$("$D" status --json | get pid)" = "$first" ] || red "another process with nothing changed"
cp "$D" "$D.new" && mv "$D.new" "$D"
hash=$("$D" step 20 --json | get hash) || red "after it was built anew: $hash"
second=$("$D" status --json | get pid)
why=$("$D" status --json | get why)
[ "$second" != "$first" ] || red "the daemon of the earlier build, pid $first, answers still"
case "$why" in *"in place of pid $first"*"earlier build"*) ;; *) red "status does not say whom it came for: $why" ;; esac
kill -0 "$first" 2>/dev/null && red "pid $first runs still"
"$D" load --replace --json >/dev/null; whole=$("$D" step 60 --json | get hash)
[ "$hash" = "$whole" ] || red "the world went on otherwise: $hash, and in one go $whole"
[ "$("$D" status --json | get pid)" = "$second" ] || red "another process with nothing changed"
echo "GREEN: pid $first gave way to $second, and the world went on: 40 and 20 ticks are 60, $hash"
