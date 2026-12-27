# Read in by who-moved.sh and made.sh, with GAME set to the folder of a game's sources: finds or builds the program, makes a
# temporary project with that game, stops its daemon and removes it at the end, and gives `do_`, `holds` and `value`.
CALLER=$(pwd)
cd "$(dirname "$0")/../../.." || exit 1
ROOT=$(pwd)
export PATH="$HOME/.blood/bin:$PATH"
if [ -n "${DUNIYA_BIN:-}" ]; then
    case "$DUNIYA_BIN" in /*) BIN="$DUNIYA_BIN" ;; *) BIN="$CALLER/$DUNIYA_BIN" ;; esac
    [ -x "$BIN" ] || { echo "RED: DUNIYA_BIN is $DUNIYA_BIN, and $BIN is no program"; exit 1; }
else
    echo "== blood build --release --export-rt duniya.main -o bin/duniya"
    mkdir -p bin
    blood build --release --export-rt duniya.main -o bin/duniya || { echo "RED: the program does not build"; exit 1; }
    BIN="$ROOT/bin/duniya"
fi
SCRATCH="${XDG_CACHE_HOME:-${TMPDIR:-/tmp}}"
mkdir -p "$SCRATCH" || exit 1
T=$(mktemp -d "$SCRATCH/duniya-answers.XXXXXX") || exit 1
T=$(cd "$T" && pwd -P)
export XDG_RUNTIME_DIR="${XDG_RUNTIME_DIR:-$SCRATCH}"
export DUNIYA_QUIET_S=60          # a daemon this script loses still ends by itself in a minute
DUNIYA_HOST=$("$ROOT/tools/host.sh"); export DUNIYA_HOST
bad=0
tidy() {
    (cd "$T" && timeout 10 "$BIN" daemon-stop >/dev/null 2>&1)
    rm -rf "$T"
}
trap tidy EXIT
mkdir -p "$T/game" "$T/pkg/api" && : > "$T/duniya.project"
cp -R "$ROOT/$GAME" "$T/game/src" && cp -R "$ROOT/pkg/api/src" "$T/pkg/api/src" || exit 1
cd "$T" || exit 1

# do WORDS...: one command, which must be done. Its answer stays in $out.
do_() {
    echo "\$ duniya $*"
    out=$(timeout 180 "$BIN" "$@" --json 2>&1) || { echo "MISMATCH: refused: $out"; bad=$((bad + 1)); }
    [ -z "${DUNIYA_SHOW:-}" ] || printf '%s\n' "$out"
}
# holds WHAT EXPR: EXPR, Python over the result `r`, is true of the last answer.
holds() {
    got=$(printf '%s' "$out" | python3 -I -c 'import json, sys
r = json.loads(sys.stdin.read())["result"]
game = lambda name: next((m["game"] for m in r["moved"] if m["name"] == name), None)
print(eval(sys.argv[1]))' "$2" 2>&1 | tail -1)
    if [ "$got" = True ]; then echo "   yes: $1"
    else echo "   MISMATCH: not so: $1   <-- $got"; bad=$((bad + 1)); fi
}
value() { printf '%s' "$out" | python3 -I -c 'import json, sys
r = json.loads(sys.stdin.read())["result"]
print(eval(sys.argv[1]))' "$1" 2>/dev/null; }
