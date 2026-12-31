#!/bin/sh
# One definition, every surface: shown on the real program.
#
# In a scratch copy of the workspace this changes ONE command's definition in ONE place: it
# gives `show` an argument with a doc line. It builds the program before and after, and holds
# that the command line's help, the MCP tool's schema and the guide's page of `show` all
# changed to say the new argument, that no other command's help, schema or page changed, and
# that nothing else in the copy was edited. The repository itself is not touched.
# The last line is `GREEN: ...` or `RED: ...`. Leaves nothing running and no scratch.
#
#   pkg/cli/tools/one.sh
#
# Two builds of the whole program: several minutes on a slow machine.
cd "$(dirname "$0")/../../.." || exit 1
ROOT=$(pwd)
export PATH="$HOME/.blood/bin:$PATH"
# Scratch goes where the machine says a cache or temporary files go, never under ~/.cache by
# itself: XDG_CACHE_HOME when set, else a folder under TMPDIR, else the system's temporary folder.
SCRATCH="${XDG_CACHE_HOME:-${TMPDIR:-/tmp}}"
mkdir -p "$SCRATCH" || exit 1
T=$(mktemp -d "$SCRATCH/duniya-one.XXXXXX") || exit 1
T=$(cd "$T" && pwd -P)
tidy() { rm -rf "$T"; }
trap tidy EXIT
red() { echo "RED: $*"; exit 1; }
export DUNIYA_HOST=$("$ROOT/tools/host.sh")

# The copy: every file git tracks or would track, as it stands in the working tree.
W="$T/workspace"
mkdir -p "$W" "$T/before" "$T/after"
git ls-files -z --cached --others --exclude-standard | (cd "$ROOT" && tar --null -T - -cf - 2>/dev/null) | (cd "$W" && tar -xf -) \
    || red "the workspace could not be copied"
[ -f "$W/workspace.blood" ] && [ -f "$W/pkg/daemon/src/world_commands.blood" ] || red "the copy of the workspace is not whole"

# sums FILE: the checksum of every file of the copy, by path.
sums() {
    (cd "$W" && find . -type f ! -path './bin/*' ! -path './.blood/*' ! -path './out/*' | LC_ALL=C sort | python3 -I -c 'import hashlib, sys
for line in sys.stdin:
    path = line.rstrip("\n")
    with open(path, "rb") as f:
        print(hashlib.sha256(f.read()).hexdigest(), path)') > "$1"
}

# surfaces FOLDER: what the built program of the copy shows, into files. No daemon is started:
# describe and guide are answered by the program itself, and the MCP server is asked for its list only.
surfaces() {
    bin="${2:-$W/bin/duniya}"
    names=$( (cd "$T" && "$bin" describe --json) | python3 -I -c 'import json, sys
menu = json.loads(sys.stdin.read())["result"]
print(" ".join(l.split(":")[0].strip() for l in menu.splitlines() if l.startswith("  ")))') || return 1
    [ -n "$names" ] || return 1
    for name in $names; do
        (cd "$T" && "$bin" describe "$name" --usage) | sed '$d' > "$1/help-$name.txt" || return 1
        (cd "$T" && "$bin" guide "$name") | sed '$d' > "$1/guide-$name.txt" || return 1
    done
    (cd "$T" && MCP_SERVER="'$bin' mcp" python3 -I "$ROOT/tools/mcp-client.py" --raw list) | python3 -I -c 'import json, sys
tools = json.loads(sys.stdin.read())["result"]["tools"]
for t in tools:
    with open(sys.argv[1] + "/schema-" + t["name"] + ".txt", "w") as f:
        f.write(json.dumps(t, indent=1, sort_keys=True) + "\n")' "$1" || return 1
    echo "$names" > "$1/names"
}

build() {
    (cd "$W" && blood build --release --export-rt duniya.main -o bin/duniya) > "$T/build.log" 2>&1 \
        || { tail -15 "$T/build.log"; red "the copy does not build, $1"; }
}

if [ -n "${DUNIYA_BIN:-}" ] && [ -x "$DUNIYA_BIN" ]; then
    echo "== a copy of the workspace in $W; using built program $DUNIYA_BIN before the change"
    surfaces "$T/before" "$DUNIYA_BIN" || red "the built program did not show its surfaces, before the change"
else
    echo "== a copy of the workspace in $W; building it as it is"
    build "before the change"
    surfaces "$T/before" || red "the program of the copy did not show its surfaces, before the change"
fi
sums "$T/sums-before"

# The one change: one argument with its doc line, in the one definition of `show`.
FILE=pkg/daemon/src/world_commands.blood
python3 -I - "$W/$FILE" <<'PY' || red "the definition of show was not found as this script expects it in $FILE"
import sys
path = sys.argv[1]
text = open(path).read()
at = """pub struct Show {
    /// The thing's name, as list gives it.
    @cmd.Command(positional: true)
    thing: str,
"""
if text.count(at) != 1:
    sys.exit(1)
added = """    /// ONE-SH-MARK: say only how fast the thing moves.
    speed_only: bool = false,
"""
open(path, "w").write(text.replace(at, at + added))
PY
echo "== changed one place: $FILE, struct Show"
(cd "$T" && diff "$ROOT/$FILE" "$W/$FILE")
sums "$T/sums-after"
changed=$(diff "$T/sums-before" "$T/sums-after" | grep '^>' | sed 's/^> [0-9a-f]* //')
[ "$changed" = "./$FILE" ] || red "more than the one file was edited in the copy, or less: $changed"
lines=$(diff "$ROOT/$FILE" "$W/$FILE" | grep -c '^[<>]')
[ "$lines" = 2 ] || red "the change is $lines lines, wanted the 2 that were added"

echo "== building the copy with the change"
build "after the change"
surfaces "$T/after" || red "the program of the copy did not show its surfaces, after the change"
sums "$T/sums-built"
cmp -s "$T/sums-after" "$T/sums-built" || red "building edited a source file: $(diff "$T/sums-after" "$T/sums-built" | grep '^[<>]' | head -3)"
[ "$(cat "$T/before/names")" = "$(cat "$T/after/names")" ] || red "the list of commands changed"

bad=""
# Each of the three surfaces of `show` now says the argument and its doc line, and did not before.
for surface in help guide schema; do
    before="$T/before/$surface-show.txt"; after="$T/after/$surface-show.txt"
    case "$surface" in
        help) flag="--speed-only" ;;
        guide) flag="--speed-only" ;;
        schema) flag='"speed_only"' ;;
    esac
    if grep -q -e "$flag" "$before" || grep -q "ONE-SH-MARK" "$before"; then bad="$bad; the $surface of show named the argument before it was defined"; continue; fi
    if grep -q -e "$flag" "$after" && grep -q "ONE-SH-MARK: say only how fast the thing moves" "$after"; then
        echo "the $surface of show changed: $(grep -e "$flag" "$after" | head -1 | sed 's/^ *//' | cut -c1-150)"
    else
        bad="$bad; the $surface of show does not say the new argument and its doc line"
    fi
done
# Nothing else changed: every other command's help, page and schema is byte for byte what it was.
others=0
for file in "$T/before"/*.txt; do
    name=$(basename "$file")
    case "$name" in help-show.txt|guide-show.txt|schema-show.txt) continue ;; esac
    others=$((others + 1))
    cmp -s "$file" "$T/after/$name" || bad="$bad; $name changed, and only show was redefined"
done
[ "$(ls "$T/before" | wc -l)" = "$(ls "$T/after" | wc -l)" ] || bad="$bad; the number of surfaces changed"
[ "$others" -ge 40 ] || bad="$bad; only $others other surfaces were compared"
[ -n "$bad" ] && red "${bad#; }"
echo "the $others other surfaces (help and guide page of every other command, schema of every other tool) are byte for byte what they were"
echo "one file of the copy was edited, by 2 lines; the build edited none"
echo "GREEN: one definition changed in one place, and the help, the MCP schema and the guide of show followed, on $DUNIYA_HOST"
