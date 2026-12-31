#!/bin/sh
# A real session through the built program, in a temporary project. Prints each command and
# its answer, checks each, and exits non-zero on any mismatch. Leaves nothing running.
#
#   pkg/cli/tools/drive.sh            build bin/duniya, then drive it
#   DUNIYA_BIN=/path pkg/cli/tools/drive.sh   drive that program, without building
#   DUNIYA_JUDGE_TIMES=1 ...          hold the swap to its budget too: a benchmark, for a machine with nothing else to do
CALLER=$(pwd)
cd "$(dirname "$0")/../../.." || exit 1
ROOT=$(pwd)
export PATH="$HOME/.blood/bin:$PATH"
unset DUNIYA_IMAGE_CACHE DUNIYA_IMAGE_STORE
if [ -n "${DUNIYA_BIN:-}" ]; then
    # A path from the caller's folder works as well as a whole one.
    case "$DUNIYA_BIN" in /*) BIN="$DUNIYA_BIN" ;; *) BIN="$CALLER/$DUNIYA_BIN" ;; esac
    [ -x "$BIN" ] || { echo "RED: DUNIYA_BIN is $DUNIYA_BIN, and $BIN is no program"; exit 1; }
else
    # --export-rt: the program hosts the game's image, which finds the runtime in the program.
    echo "== blood build --release --export-rt duniya.main -o bin/duniya"
    mkdir -p bin
    blood build --release --export-rt duniya.main -o bin/duniya || { echo "RED: the program does not build"; exit 1; }
    BIN="$ROOT/bin/duniya"
fi
# Asked here, inside the checkout: outside it `blood` answers with the machine's default, not the pin.
BLOOD_IS=$(blood --version 2>/dev/null | head -1)
# Scratch goes where the machine says a cache or temporary files go, never under ~/.cache by
# itself: XDG_CACHE_HOME when set, else a folder under TMPDIR, else the system's temporary folder.
SCRATCH="${XDG_CACHE_HOME:-${TMPDIR:-/tmp}}"
mkdir -p "$SCRATCH" || exit 1
T=$(mktemp -d "$SCRATCH/duniya-drive.XXXXXX") || exit 1
T=$(cd "$T" && pwd -P)
# The daemon's socket goes where the machine keeps a user's sockets, or else into the scratch too.
export XDG_RUNTIME_DIR="${XDG_RUNTIME_DIR:-$SCRATCH}"
export DUNIYA_QUIET_S=60          # a daemon this script loses still ends by itself in a minute
# Receipts name the machine by its kind (tools/host.sh), never by its network name.
HOST=$("$ROOT/tools/host.sh")
export DUNIYA_HOST="$HOST"
bad=0
unchecked=0

# The pids of this program's processes whose folder is this script's project. The kernel
# keeps 15 characters of a program's name, whatever the file driven here is called.
NAME=$(basename "$BIN" | cut -c1-15)
# The folder a process works in. Linux keeps it under /proc; macOS answers through lsof.
cwd_of() {
    if [ -d /proc/self ]; then readlink "/proc/$1/cwd" 2>/dev/null
    else lsof -a -d cwd -p "$1" -Fn 2>/dev/null | sed -n 's/^n//p'
    fi
}
# Every project this script makes is $T or a folder in it.
ours() {
    for pid in $(pgrep -x "$NAME"); do
        case "$(cwd_of "$pid")" in "$T"|"$T"/*) echo "$pid" ;; esac
    done
}
tidy() {
    for project in "$T" "$T/game-project" "$T/no-chip"; do
        [ -d "$project" ] || continue
        (cd "$project" && timeout 10 "$BIN" daemon-stop >/dev/null 2>&1)
    done
    sleep 0.3
    for pid in $(ours); do kill -9 "$pid" 2>/dev/null; done
    # A daemon killed here could not remove its socket; the port file it left names it.
    for project in "$T" "$T/game-project" "$T/no-chip"; do
        sock=$(sed -n 's/.*"socket":"\([^"]*\/duniya-[0-9a-f]*\.sock\)".*/\1/p' "$project/.duniya/daemon" 2>/dev/null)
        [ -n "$sock" ] && rm -f "$sock"
    done
    [ -n "${E:-}" ] && rm -rf "$E"
    rm -rf "$T"
}
trap tidy EXIT
cd "$T" || exit 1

# run WORDS...: print the command and its answer; the answer stays in $out, the status in $code.
run() {
    echo
    echo "\$ duniya $*"
    out=$(timeout 30 "$BIN" "$@" 2>&1); code=$?
    printf '%s\n' "$out"
}
# want TEXT: the last answer holds TEXT.
want() {
    case "$out" in *"$1"*) ;; *) echo "MISMATCH: the answer does not hold: $1"; bad=$((bad + 1));; esac
}
wantnot() {
    case "$out" in *"$1"*) echo "MISMATCH: the answer holds: $1"; bad=$((bad + 1));; esac
}
status_is() {
    [ "$code" = "$1" ] || { echo "MISMATCH: exit status $code, wanted $1"; bad=$((bad + 1)); }
}
# pick EXPR: a value out of the last answer, which must be a receipt as JSON. EXPR is Python over `r`.
pick() {
    printf '%s' "$out" | python3 -I -c 'import json, sys
r = json.loads(sys.stdin.read())
print(eval(sys.argv[1]))' "$1" 2>/dev/null
}
# same WHAT A B: two hashes that must be one. Both are printed.
same() {
    if [ -n "$2" ] && [ "$2" = "$3" ]; then echo "SAME HASH, $1: $2"
    else echo "MISMATCH: $1: $2 is not $3"; bad=$((bad + 1)); fi
}
none_running() {
    left=$(ours)
    [ -z "$left" ] || { echo "MISMATCH: $1: a daemon runs (pid $left)"; bad=$((bad + 1)); }
}

# differ WHAT A B: two hashes that must not be one.
differ() {
    if [ -n "$2" ] && [ -n "$3" ] && [ "$2" != "$3" ]; then echo "DIFFERENT HASH, $1: $2 and $3"
    else echo "MISMATCH: $1: $2 and $3 should differ"; bad=$((bad + 1)); fi
}
# is_png FILE: the file is a PNG that holds a picture, not one flat colour. Prints its size.
is_png() {
    python3 -I -c 'import struct, sys, zlib
b = open(sys.argv[1], "rb").read()
assert b[:8] == bytes([137, 80, 78, 71, 13, 10, 26, 10]), "no PNG"
at, data, size = 8, b"", None
while at < len(b):
    n, kind = struct.unpack(">I4s", b[at:at + 8])
    if kind == b"IHDR": size = struct.unpack(">II", b[at + 8:at + 16])
    if kind == b"IDAT": data += b[at + 8:at + 8 + n]
    at += 12 + n
raw = zlib.decompress(data)
assert len(set(raw)) > 16, "one flat colour"
print("%dx%d" % size)' "$1" 2>&1
}
# The folder upward of the scratch project must hold no duniya.project, or the scratch would not be a project of its own.
up="$T"; inside=""
while [ "$up" != "/" ] && [ -n "$up" ]; do up=$(dirname "$up"); [ -e "$up/duniya.project" ] && inside="$up"; done
[ -z "$inside" ] || { echo "RED: the scratch folder $T lies inside the project $inside; set TMPDIR or XDG_CACHE_HOME to a folder outside any project"; exit 1; }

# ---- help: the first thing typed gives help, from an empty folder, and starts and writes nothing

# timeless: the last answer without the line that says how long it took.
timeless() { printf '%s\n' "$out" | grep -v ' ms to run, on '; }
# Every way of asking for a command's help is held against `describe NAME --usage`, word for word.
helps() {
    out=$(timeout 30 "$BIN" "$@" 2>&1); code=$?
    [ "$code" = 0 ] || { echo "MISMATCH: duniya $*: exit status $code, wanted 0"; bad=$((bad + 1)); }
    [ "$(timeless)" = "$USAGE" ] || { echo "MISMATCH: duniya $* does not print what describe --usage prints: $(printf '%s' "$out" | head -2 | tr '\n' ' ')"; bad=$((bad + 1)); }
}
run
status_is 0; want "duniya is a game engine"; want "The first commands, in the order they are used:"
want "Every command: duniya describe"; want "Help on one: duniya NAME --help, or duniya NAME -h, or duniya help NAME"
SHORT=$(timeless)
# The rows are the first commands as the MCP tools have them: `next` of the guide, one list.
order=$(printf '%s\n' "$SHORT" | sed -n 's/^  \([a-z-]*\): .*/\1/p' | tr '\n' ' ')
first=$(printf '%s\n' "$SHORT" | sed -n 's/^next: //p' | tr -d ',')
[ -n "$first" ] && [ "$order" = "$first " ] || { echo "MISMATCH: the short page lists '$order' and the first commands are '$first'"; bad=$((bad + 1)); }
# In a folder nothing can be written into, as in any other.
mkdir "$T/shut" && chmod 555 "$T/shut"
for ask in "" --help -h help; do
    # Unquoted, so that nothing asked is no word at all.
    out=$(cd "$T/shut" && timeout 30 "$BIN" $ask 2>&1); code=$?
    [ "$code" = 0 ] || { echo "MISMATCH: duniya $ask: exit status $code, wanted 0"; bad=$((bad + 1)); }
    [ "$(timeless)" = "$SHORT" ] || { echo "MISMATCH: duniya $ask does not print the short page: $(printf '%s' "$out" | head -2 | tr '\n' ' ')"; bad=$((bad + 1)); }
done
echo "duniya, duniya --help, duniya -h and duniya help: one short page"
out=$(timeout 30 "$BIN" describe 2>&1)
names=$(printf '%s\n' "$out" | sed -n 's/^  \([a-z-]*\): .*/\1/p')
asked=0
for name in $names; do
    out=$(timeout 30 "$BIN" describe "$name" --usage 2>&1)
    want "usage: duniya $name"
    USAGE=$(timeless)
    helps "$name" --help; helps "$name" -h; helps help "$name"
    asked=$((asked + 1))
done
[ "$asked" -ge 26 ] || { echo "MISMATCH: the help of $asked commands was read, wanted all of at least 26"; bad=$((bad + 1)); }
echo "the help of $asked commands, each asked for in three ways: what describe --usage prints"
for ask in "stpe --help" "stpe -h" "help stpe" "stpe"; do
    run $ask
    status_is 1; want ": unknown_command"; want "no command is called \`stpe\`; the nearest is step; there are guide, describe, "
done
none_running "asking for help started a daemon"
[ -e "$T/.duniya" ] && { echo "MISMATCH: asking for help made .duniya in the folder"; bad=$((bad + 1)); }

run guide
status_is 0; want "ok guide"; want "Run these first:"; want "  count: TEST BOX."; want "example: duniya status"
want "example: duniya load"; want "example: duniya step 600"; want "--session NAME"; want "example: duniya rewind --to 100"
want "Over MCP each of these is a tool of its own: guide, describe, status, call, load, list, show, move, push, step, look, rewind, new, session-new, swap."
want '`duniya daemon-stop` ends it'; want "A state hash is the hash of the whole snapshot"
none_running "guide started a daemon"

run guide start-mcp
status_is 0; want 'Use these tools first'; want '    step {"n":600}'; want '    rewind {"to":100}'; want '    move {"thing":"gym/crate-1","to":"0,3,-4.5"}'
want "  session: The session to answer in; without it, \`main\`."; wantnot "example: duniya"; wantnot "  daemon: "; wantnot "  mcp: "

run describe count
status_is 0; want "count: TEST BOX."; want "reach: daemon.Counter, daemon.Sessions"; want "duniya count --by 3"
want 'as an MCP tool call: call {"name":"count","args":{"by":3}}'; want "next: count"
none_running "describe started a daemon"

run status
status_is 0; want '"running":false'; want "status started none"
none_running "status started a daemon"
[ -e "$T/.duniya" ] && { echo "MISMATCH: status wrote into the project"; bad=$((bad + 1)); }

run session-new a
status_is 0; want "ok session-new"; want "session/a/open 0 -> 1"; want "given: name=a"; wantnot "session=main"
# The first command started a daemon, and its receipt says so, with how it ends.
want "note: this is the first call answered by the project's daemon"; want '`duniya daemon-stop` ends it'
want "ms to run, on $HOST, 0.2.0+blood0.0.28"
[ -n "$(ours)" ] || { echo "MISMATCH: no daemon runs after session-new"; bad=$((bad + 1)); }

run count --by 3 --session a
status_is 0; want '"session":"a","count":3'; want "a/test-box-counter/revision 0 -> 1"; want "TEST BOX"; want "given: session=a by=3"; wantnot "note:"

run session-new b
status_is 0
run count --session b
status_is 0; want '"session":"b","count":1'; wantnot '"count":4'

run count --by 4 --session a --json
status_is 0; want '{"ok":true,"command":"count","given":{"session":"a","by":4},"changed":[{"thing":"a/test-box-counter/revision","from":1,"to":2}]'
want '"result":{"test_box":true,"session":"a","count":7}'; want "\"machine\":\"$HOST\""; want '"version":"0.2.0+blood0.0.28"'; want '"took_us":'
# The machine's network name is in no receipt, unless it is the short name itself.
[ "$(uname -n)" = "$HOST" ] || wantnot "$(uname -n)"

run status --session a
status_is 0; want '"running":true'; want 'started for `session-new` in session `main`, asked by cli'
want '"session":"a"'; want '{"name":"b","calls":1'; want '"quiet_limit_s":60'
want '"project_rule":"the current folder: no folder from it upward holds a file named duniya.project"'

run count --session nobody
status_is 1; want "refused count: no_session"; want "next: session-new nobody"

run count --by many --session a --json
status_is 1; want '"ok":false'; want '"code":"wrong_type"'

run count --host mini
status_is 1; want "refused count: host_not_built"

run session-new 'Bad Name'
status_is 1; want "refused session-new: bad_text"; want "does not read as session name"

run call count '{"by":10}' --session a
status_is 0; want "ok count"; want '"session":"a","count":17'

run call daemon '{}'
status_is 1; want "refused call: mode_only"; want "call cannot run it"

run lint
status_is 0; want "ok lint"; want '"rules":["verbs-from-registry","tools-from-registry","guide-from-registry"'
want "no source file was read"; want '"sources_read":0'

# The same in the repository, which holds the fronts' sources: they are read, and no daemon starts there.
echo
echo "\$ (cd $ROOT && duniya lint)"
# A daemon's file may be there already, its own or a dead one's: it must be the same one after. (Seen RED on 27 December
# 2026 on the M3, with a `lint` wrapped so that it started one.)
before=$(cat "$ROOT/.duniya/daemon" 2>/dev/null)
out=$(cd "$ROOT" && timeout 30 "$BIN" lint 2>&1); code=$?
printf '%s\n' "$out"
status_is 0; want "ok lint"; want "source files of the fronts were read line by line"; want '"words-from-definitions","tools-made-in-one-place","guide-made-in-one-place","lines-between-backticks","how-pages"]'
wantnot '"sources_read":0'
[ "$(cat "$ROOT/.duniya/daemon" 2>/dev/null)" = "$before" ] || { echo "MISMATCH: lint started a daemon in the repository"; bad=$((bad + 1)); }

# ---- a world in session a: load, read, change, step, keep, replay, go back

run list --session a
status_is 1; want "refused list: no_world"; want "next: load gym"

run load attic --session a
status_is 1; want "refused load: no_level"; want "the levels are: gym"

run load gym --session a
status_is 0; want "ok load"; want '"level":"gym","things":13,"bodies":12,"walkers":1,"player":"gym/walker","tick":0'
want "state-hash a/world@tick/0"; want "next: list, show, move, step"

run list --session a
status_is 0; want '{"name":"gym/ball","kind":"dynamic body"'; want '{"name":"gym/floor","kind":"fixed body"'; want '{"name":"gym/walker","kind":"walker, the player"'

run show gym/crate-1 --session a
status_is 0; want '"kind":"dynamic body","position":{"x":3.0,"y":0.3,"z":-2.0}'; want '"tick":0,"revision":0'

run move gym/crate-1 --to nan,0,0 --session a
status_is 1; want "refused move: bad_text"; want "three numbers X,Y,Z"

run move gym/crate-1 --to 0,3,-4.5 --session a
status_is 0; want "a/gym/crate-1/edits 0 -> 1"; want '"was_asleep":false'; want '"from":{"x":3.0,"y":0.3,"z":-2.0},"to":{"x":0.0,"y":3.0,"z":-4.5}'; want "next: step, show, rewind"
want "the thing is there now, and show says so already"; want "the tape takes the edit with the next step"

run step 600 --session a --json
status_is 0; want '"from_tick":0,"to_tick":600'; want '"edits_recorded":1'; want '{"name":"gym/crate-1","from":{"x":0.0,"y":3.0,"z":-4.5}'
want '"changed":[{"thing":"a/world/tick","from":0,"to":600}]'; wantnot '"not_checked":[]'; want '"same_as_first":null'; want '"distance_m":'
H600=$(pick "r['result']['hash']")

run status --session a
status_is 0; want '"level":"gym","tick":600,"asleep":false'

run tape save tapes/a.tape --session a --json
status_is 0; want '"command":"tape-save"'; want "\"path\":\"$T/tapes/a.tape\""; want '"level":"gym","ticks":600,"edits":1'
same "tick 600, as step said and as tape-save says" "$H600" "$(pick "r['result']['hash']")"
[ -s "$T/tapes/a.tape" ] || { echo "MISMATCH: the tape file is not there"; bad=$((bad + 1)); }

run tape-save ../outside.tape --session a
status_is 1; want "refused tape-save: outside_project"
[ -e "$T/../outside.tape" ] && { echo "MISMATCH: a file was written outside the project"; bad=$((bad + 1)); rm -f "$T/../outside.tape"; }

# A link inside the project that leads out of it is not a way out: neither a folder nor a file.
E=$(mktemp -d "$SCRATCH/duniya-drive-else.XXXXXX") || exit 1
ln -s "$E" "$T/way-out"
run tape-save way-out/a.tape --session a
status_is 1
case "$out" in *"refused tape-save: outside_project"*) ;; *) echo "MISMATCH: a folder that is a link led out of the project"; bad=$((bad + 1));; esac
[ -e "$E/a.tape" ] && { echo "MISMATCH: a file was written through a folder that is a link"; bad=$((bad + 1)); }
: > "$E/b.tape"
ln -s "$E/b.tape" "$T/tapes/b.tape"
run tape-save tapes/b.tape --session a
status_is 1
case "$out" in *"refused tape-save: outside_project"*) ;; *) echo "MISMATCH: a file that is a link led out of the project"; bad=$((bad + 1));; esac
rm -rf "$E" "$T/way-out" "$T/tapes/b.tape"

# A fresh session knows nothing of session a. It replays the file.
run session-new replay
status_is 0
run tape-run tapes/a.tape --every 200 --session replay --json
status_is 0; want '"level":"gym","ticks":600,"edits":1,"to_tick":600'; want '"hashes":[{"tick":200,'
# The tape holds the hash it was saved with, and the replay says that it came to it.
want '"saved_at_tick":600,"same_as_saved":true'; want "with the hash the tape was saved with"
same "tick 600, recorded in session a and replayed in a fresh session" "$H600" "$(pick "r['result']['hash']")"

run show gym/crate-1 --session replay
status_is 0; want '"tick":600,"revision":1'

# Back, and forward again along the tape.
run rewind 150 --session a --json
status_is 0; want '"from_tick":600,"to_tick":450'; want '"tape_ticks":600'; want '"how":"the last snapshot at or before tick 450 and a replay from there"'; want '"first_seen":null'
H450=$(pick "r['result']['hash']")
run step 150 --session a --json
status_is 0; want '"from_tick":450,"to_tick":600'; want '"replayed":150'; want '"same_as_first":true'
same "tick 600, after rewind to 450 and step 150" "$H600" "$(pick "r['result']['hash']")"
run rewind --to 450 --session a --json
status_is 0
same "tick 450, seen twice" "$H450" "$(pick "r['result']['hash']")"
same "tick 450, the hash first seen there as the receipt names it" "$H450" "$(pick "r['result']['first_seen']")"

# Further back than any snapshot kept: the level is built again and the tape replayed from tick 0.
run step 2550 --session a --json
status_is 0; want '"to_tick":3000'
H3000=$(pick "r['result']['hash']")
run rewind --to 600 --session a --json
status_is 0; want '"how":"a replay from tick 0'
same "tick 600, by a replay from tick 0" "$H600" "$(pick "r['result']['hash']")"
run step 2400 --session a --json
status_is 0; want '"replayed":2400'
same "tick 3000, after the replay from tick 0 and 2400 ticks along the tape" "$H3000" "$(pick "r['result']['hash']")"

run load gym --session a
status_is 1; want "refused load: world_kept"; want "at tick 3000"; want 'next: `tape-save tapes/kept.tape` keeps it; then say `--replace`.'

run probe --session a
status_is 0; want '"ticks_per_second":'; want '"tick":3000'
run measure --rounds 3 --ticks 60 --session a
status_is 0; want '"median_ticks_per_second":'; want "$T/metrics/step.jsonl"
[ "$(wc -l < "$T/metrics/step.jsonl" | tr -d ' ')" = 1 ] || { echo "MISMATCH: measure did not add one line"; bad=$((bad + 1)); }
run step 0 --session a
status_is 1; want "refused step: out_of_range"
run rewind 0 --session a --json
status_is 0
same "tick 3000, after probe and measure took their ticks back" "$H3000" "$(pick "r['result']['hash']")"

# ---- run: a file of command lines, all of them or none
mkdir -p "$T/scripts"
printf '%s\n' '# a crate is put in the air and left to fall' 'move gym/crate-2 --to 0,3,-4.5' '' 'duniya step 120' 'push gym/ball --by 0,0,-40' 'step 60' > "$T/scripts/drop.txt"
printf '%s\n' 'step 10' 'move gym/nothing --to 0,0,0' 'step 10' > "$T/scripts/breaks.txt"
printf '%s\n' 'step 10' 'load gym --replace' > "$T/scripts/loads.txt"
printf '%s\n' 'step 2' > "$T/scripts/typed.txt"
run session-new r
status_is 0
run load gym --session r
status_is 0
run step 30 --session r --json
status_is 0
R30=$(pick "r['result']['hash']")
run run scripts/drop.txt --rollback --session r --json
status_is 0; want '"kept":false'; want '"lines":4'; want '"reached_tick":210,'; want '"tick":30,'; want '"changed":[]'
want '"line":4,"text":"duniya step 120","command":"step"'
same "tick 30, before a file run with --rollback and after it" "$R30" "$(pick "r['result']['hash']")"
RB=$(pick "r['result']['reached_hash']")
differ "what the lines came to, and what the world was put back to" "$RB" "$R30"
run run scripts/breaks.txt --session r
status_is 1; want "refused run: line_refused"; want 'line 2 (`move gym/nothing --to 0,0,0`) was refused with no_thing'; want "at tick 30 in state $R30"
run rewind 0 --session r --json
status_is 0
same "tick 30, after a file whose second line was refused" "$R30" "$(pick "r['result']['hash']")"
run run scripts/loads.txt --session r
status_is 1; want "refused run: bad_script"; want "cannot be taken back"; want "nothing was run"
run run scripts/drop.txt --session r --json
status_is 0; want '"kept":true'; want '"changed":[{"thing":"r/world/tick","from":30,"to":210}]'
same "tick 210, by the file kept and by the same file rolled back before" "$RB" "$(pick "r['result']['hash']")"

# ---- look: a picture of the world as it stands, and a report counted from its dots
grep -q "graphics device" "$T/.duniya/daemon.log" && { echo "MISMATCH: a daemon that has not looked made a graphics device"; bad=$((bad + 1)); }
run look --session r --json
status_is 0; want '"level":"gym","tick":210'; want "\"kind\":\"picture\",\"path\":\"$T/.duniya/looks/r-t210-moving-"; want '"kind":"picture-plain"'
want '"not_checked":["nobody has looked at this picture: the report is counted from its dots"'; want '"result_text":"level gym at tick 210'
DRAWN=$(pick "r['result']['drawn_by']"); CHIP=$(pick "r['result']['chip']")
MARKED=$(pick "r['result']['marked']"); PLAIN=$(pick "r['result']['plain']"); LOOK1=$(pick "r['result']['hash']")
AGAIN=$(pick "r['result']['report']['camera']['again']")
echo "the first look of this daemon, which made its device: $(pick "'%.1f' % (r['took_us'] / 1000)") ms to run, drawn by $DRAWN ($CHIP), on $HOST"
case "$DRAWN" in chip|rays) ;; *) echo "MISMATCH: the picture was drawn by '$DRAWN', neither chip nor rays"; bad=$((bad + 1));; esac
[ "$(pick "(r['result']['report']['given'], len(r['result']['report']['things']), r['result']['report']['width'], r['result']['report']['height'])")" = "(13, 13, 960, 600)" ] \
    || { echo "MISMATCH: the report is not of 13 things at 960x600"; bad=$((bad + 1)); }
[ "$(pick "sorted(t['name'] for t in r['result']['report']['things'])[:2]")" = "['gym/ball', 'gym/crate-1']" ] || { echo "MISMATCH: the report does not name the level's things"; bad=$((bad + 1)); }
for picture in "$MARKED" "$PLAIN"; do
    size=$(is_png "$picture")
    echo "$picture: $size"
    [ "$size" = "960x600" ] || { echo "MISMATCH: $picture is not a picture of 960x600: $size"; bad=$((bad + 1)); }
done
cmp -s "$MARKED" "$PLAIN" && { echo "MISMATCH: the marked picture and the plain one are the same file"; bad=$((bad + 1)); }
# From behind a thing, smaller; and the camera an earlier report gave back takes the same picture again.
run look --view behind:gym/walker --width 480 --height 300 --session r
status_is 0; want "drawn by $DRAWN"; want "marked (over MCP, the picture sent with this answer): $T/.duniya/looks/r-t210-behind-gym-walker-"
want " can move and is "; want '`look --view moving` shows it'; want "look 480x300 view=behind:gym/walker"; want "things: 13 given"
run look --view "$AGAIN" --session r --json
status_is 0
same "the picture, looked at twice from the camera the first report gave back" "$LOOK1" "$(pick "r['result']['hash']")"
echo "a later look at 960x600: $(pick "'%.1f' % (r['took_us'] / 1000)") ms to run, on $HOST"
run look --view behind:gym/nothing --session r
status_is 1; want "refused look: no_thing"
run look --view sideways --session r
status_is 1; want "refused look: bad_text"
made=$(grep -c "made its graphics device for the first look" "$T/.duniya/daemon.log")
if [ "$DRAWN" = chip ]; then
    [ "$made" = 1 ] || { echo "MISMATCH: the daemon made its graphics device $made times in four looks, wanted once"; bad=$((bad + 1)); }
fi
# Through MCP the marked picture comes back as image content beside the text; the client writes it to a file.
echo
echo "\$ tools/mcp-client.py call look '{\"session\":\"r\",\"width\":480,\"height\":300}'"
out=$(MCP_SERVER="'$BIN' mcp" timeout 60 python3 -I "$ROOT/tools/mcp-client.py" --log "$T/mcp.log" call look '{"session":"r","width":480,"height":300}' 2>&1); code=$?
printf '%s\n' "$out" | cut -c1-300
status_is 0; want "ok look"; want "given: session=r"; want "(a picture, image/png: $T/mcp-picture-"
SENT=$(printf '%s\n' "$out" | sed -n 's/^(a picture, image\/png: \(.*\))$/\1/p' | head -1)
NAMED=$(printf '%s\n' "$out" | sed -n 's/^marked (over MCP, the picture sent with this answer): //p' | head -1)
[ "$(printf '%s\n' "$out" | grep -c '^(a picture')" = 1 ] || { echo "MISMATCH: the answer does not hold one picture"; bad=$((bad + 1)); }
if [ -n "$SENT" ] && [ -n "$NAMED" ] && cmp -s "$SENT" "$NAMED"; then echo "SAME FILE: the picture sent over MCP is the marked picture $NAMED ($(is_png "$SENT"))"
else echo "MISMATCH: the picture sent over MCP ($SENT) is not the marked picture the receipt names ($NAMED)"; bad=$((bad + 1)); fi
echo
echo "\$ tools/mcp-client.py hello"
out=$(MCP_SERVER="'$BIN' mcp" timeout 60 python3 -I "$ROOT/tools/mcp-client.py" hello 2>&1); code=$?
printf '%s\n' "$out" | sed -n 1,8p
status_is 0; want "Use these tools first"; want '    look {}'; want '    session-new {"name":"try-1"}'; want '`call {"name":"daemon-stop"}` ends it'
want "session: The session to answer in; without it, \`main\`."; want "Every other command is run through the tool call, by its name:"

# ---- the cold agent's own path: a greeting, then a whole loop by the examples it prints, as it prints them
mkdir -p "$T/cold" && : > "$T/cold/duniya.project"
echo
echo "\$ the path of an agent that has read only the greeting, in a project of its own"
cold=$(cd "$T/cold" && python3 -I - "$BIN" "$ROOT/tools/mcp-client.py" "$T/cold/mcp.log" <<'PY' 2>&1
import os, re, shlex, subprocess, sys
BIN, CLIENT, LOG = sys.argv[1:4]
MOVERS = ["gym/ball"] + [f"gym/crate-{n}" for n in range(1, 6)] + ["gym/walker"]
calls, bad = 0, 0

def ask(*words):
    global calls
    calls += 1
    done = subprocess.run([sys.executable, "-I", CLIENT, "--log", LOG, *words], capture_output=True, text=True, timeout=60, env=dict(os.environ, MCP_SERVER=shlex.quote(BIN) + " mcp"))
    return done.returncode, done.stdout + done.stderr

def wrong(what):
    global bad
    bad += 1
    print("MISMATCH:", what)

code, greeting = ask("hello")
if code: wrong("the server said no hello")
if re.search(r"--[a-z]", greeting): wrong("the greeting holds a flag of the command line")
# The first example under each name, as it is printed.
examples = {}
for line in greeting.split("\n"):
    m = re.fullmatch(r"    ([a-z-]+) (\{.*\})", line)
    if m: examples.setdefault(m[2] if m[1] == "call" else m[1], (m[1], m[2]))
names = set(re.findall(r"^  ([a-z-]+): ", greeting, re.M))
# A line of the command line between backticks: the program's name, or a command with words after it that are no JSON.
def typed(text):
    # A backtick is \x60 here: macOS's sh (bash 3.2) counts them even in a quoted block inside $( ), and three do not pair.
    return [m[0] for m in re.finditer(r"\x60(duniya )?([a-z-]+)( [^\x60]*)?\x60", text)
            if m[1] or (m[2] in names and m[3] and not m[3].startswith(" {"))]
if typed(greeting): wrong(f"the greeting holds a line of the command line: {typed(greeting)}")
print(f"{calls}. hello")
for want in ["load", "list", "move", "step", "look", '{"name":"daemon-stop"}']:
    if want not in examples:
        wrong(f"the greeting has no example of {want}")
        continue
    tool, given = examples[want]
    code, answer = ask("call", tool, given)
    print(f"{calls}. {tool} {given}: {answer.split(chr(10))[0]}")
    if code or not answer.startswith("ok "): wrong(f"{tool} {given} was refused: {answer[:400]}")
    if re.search(r"(^|[^-])--[a-z]", answer): wrong(f"the answer to {tool} {given} holds a flag of the command line")
    if typed(answer): wrong(f"the answer to {tool} {given} holds a line of the command line: {typed(answer)}")
    if want == "step" and "\nnext: look, " not in answer: wrong("after step the answer does not name look first")
    if want == "look":
        rows = {m[1]: m[2] for m in re.finditer(r"^  \d+ +(gym/\S+) +(\S+) ", answer, re.M)}
        lost = [n for n in MOVERS if rows.get(n) not in ("seen", "partly-hidden")]
        if lost: wrong(f"the one picture does not show {lost}")
        else: print("   the one picture shows all seven things that can move:", ", ".join(MOVERS))
        if "(a picture, image/png: " not in answer: wrong("no picture came with the answer")
if calls > 8: wrong(f"it took {calls} calls, wanted 8 at most")
print(f"{calls} calls")
sys.exit(1 if bad else 0)
PY
); code=$?
printf '%s\n' "$cold"
[ "$code" = 0 ] || { echo "MISMATCH: the path a cold agent takes by the greeting did not go through"; bad=$((bad + 1)); }
(cd "$T/cold" && timeout 30 "$BIN" daemon-stop >/dev/null 2>&1)

# ---- with no graphics device, look answers by rays and says so
# This hides the machine's Vulkan drivers from a daemon of its own. Where the chip is reached
# another way (Metal), the daemon still finds it, and the step is counted as not checked.
mkdir -p "$T/no-chip" && : > "$T/no-chip/duniya.project"
echo
echo "\$ (cd no-chip && VK_ICD_FILENAMES=/dev/null VK_DRIVER_FILES=/dev/null duniya load gym, then look)"
out=$(cd "$T/no-chip" && VK_ICD_FILENAMES=/dev/null VK_DRIVER_FILES=/dev/null timeout 30 "$BIN" load gym 2>&1); code=$?
status_is 0
out=$(cd "$T/no-chip" && timeout 60 "$BIN" look --width 160 --height 100 --json 2>&1); code=$?
printf '%s\n' "$out" | cut -c1-900
status_is 0
if [ "$(pick "r['result']['drawn_by']")" = rays ]; then
    want '"chip":"rays (no chip)"'; want "this machine gave no graphics device ("; want "so the picture was made by rays on the processor"
    [ "$(is_png "$(pick "r['result']['marked']")")" = "160x100" ] || { echo "MISMATCH: the picture made by rays is not a picture of 160x100"; bad=$((bad + 1)); }
    echo "a look by rays at 160x100: $(pick "'%.1f' % (r['took_us'] / 1000)") ms to run, on $HOST"
    # Everything else works without a device.
    out=$(cd "$T/no-chip" && timeout 30 "$BIN" step 60 2>&1); code=$?
    status_is 0; want "main/world/tick 0 -> 60"
else
    echo "NOT CHECKED: the daemon found a graphics device although Vulkan was hidden ($(pick "r['result']['chip']")); the path with no device did not run"
    unchecked=$((unchecked + 1))
fi
out=$(cd "$T/no-chip" && timeout 30 "$BIN" daemon-stop 2>&1); code=$?
status_is 0

# ---- swap in a project with no game is a refusal that says why and what to do
run swap --session r
status_is 1; want "refused swap: no_game"; want "game/src"

echo
echo "\$ each typed result, held against the schema that describe --full gives for it"
typed=$(python3 -I - "$BIN" <<'PY' 2>&1
import json, subprocess, sys
BIN = sys.argv[1]

def ask(*words):
    return json.loads(subprocess.run([BIN, *words, "--json"], capture_output=True, text=True, timeout=30).stdout)

KNOWN = {"type", "properties", "required", "items", "enum", "minimum", "maximum", "description"}
TYPES = {"object": dict, "array": list, "string": str, "boolean": bool, "null": type(None)}

def is_type(value, word):
    if word == "integer":
        return isinstance(value, int) and not isinstance(value, bool)
    if word == "number":
        return isinstance(value, (int, float)) and not isinstance(value, bool)
    return isinstance(value, TYPES[word])

def faults(value, schema, where="result"):
    """What is wrong with `value` under `schema`: the few keywords these schemas use, and a
    keyword this does not know is itself a fault, so nothing passes unread."""
    out = [f"{where}: the schema uses `{k}`, which this check does not read" for k in schema if k not in KNOWN]
    words = schema.get("type")
    if words is not None:
        words = words if isinstance(words, list) else [words]
        if not any(is_type(value, w) for w in words):
            return out + [f"{where}: {json.dumps(value)[:60]} is not {' or '.join(words)}"]
    if "enum" in schema and value not in schema["enum"]:
        out.append(f"{where}: {json.dumps(value)[:60]} is not one of {schema['enum']}")
    if isinstance(value, (int, float)) and not isinstance(value, bool):
        if "minimum" in schema and value < schema["minimum"]:
            out.append(f"{where}: {value} is under {schema['minimum']}")
        if "maximum" in schema and value > schema["maximum"]:
            out.append(f"{where}: {value} is over {schema['maximum']}")
    # A schema that names no type and no properties takes any value: a command's own result inside another's.
    if isinstance(value, dict) and ("properties" in schema or "type" in schema):
        for name in schema.get("required", []):
            if name not in value:
                out.append(f"{where}: `{name}` is required and missing")
        described = schema.get("properties", {})
        for name, inner in value.items():
            if name not in described:
                out.append(f"{where}: `{name}` is in the result and the schema does not describe it")
            else:
                out += faults(inner, described[name], f"{where}.{name}")
    if isinstance(value, list) and "items" in schema:
        for i, inner in enumerate(value):
            out += faults(inner, schema["items"], f"{where}[{i}]")
    return out

bad = 0
CALLS = (["count", "--by", "0", "--session", "a"], ["session-list"], ["session-new", "typed"], ["lint"], ["status"],
         ["load", "gym", "--session", "typed"], ["list", "--session", "typed"], ["show", "gym/ball", "--session", "typed"],
         ["push", "gym/ball", "--by", "0,90,0", "--session", "typed"], ["move", "gym/crate-4", "--to", "1,2,1", "--session", "typed"],
         ["step", "30", "--session", "typed"], ["tape-save", "tapes/typed.tape", "--session", "typed"],
         ["rewind", "10", "--session", "typed"], ["probe", "--session", "typed"], ["measure", "--rounds", "3", "--ticks", "60", "--session", "typed"],
         ["tape-run", "tapes/typed.tape", "--every", "10", "--replace", "--session", "typed"],
         ["look", "--width", "96", "--height", "64", "--session", "typed"], ["run", "scripts/typed.txt", "--rollback", "--session", "typed"])
for words in CALLS:
    try:
        schema = ask("describe", words[0], "--full")["result"]["result"]
        if schema is None:
            raise ValueError("describe gives no schema for its result")
        answer = ask(*words)
        if not answer["ok"]:
            raise ValueError(f"refused: {answer['error']['code']}: {answer['error']['what']}")
        found = faults(answer["result"], schema)
        if found:
            raise ValueError("; ".join(found))
        print(f"{words[0]}: the result fits its schema of {len(schema['properties'])} fields")
    except Exception as e:
        bad += 1
        print(f"{words[0]}: {str(e)[:300]}")
# The check itself must be able to say no: a result with a field of the wrong type, and one with a field too many.
schema = ask("describe", "count", "--full")["result"]["result"]
if not faults({"test_box": True, "session": "a", "count": "seven"}, schema) or not faults({"test_box": True, "session": "a", "count": 7, "more": 1}, schema) \
        or not faults({"test_box": True, "session": "a"}, schema) or faults({"test_box": True, "session": "a", "count": 7}, schema):
    bad += 1
    print("the check passed a result that does not fit, or refused one that does")
sys.exit(1 if bad else 0)
PY
); code=$?
printf '%s\n' "$typed"
[ "$code" = 0 ] || { echo "MISMATCH: a typed result does not fit the schema describe gives for it"; bad=$((bad + 1)); }

echo
echo "\$ duniya mcp --session a      (JSON-RPC lines on its standard input)"
mcp=$(printf '%s\n' \
    '{"jsonrpc":"2.0","id":1,"method":"initialize","params":{"protocolVersion":"2025-06-18","capabilities":{},"clientInfo":{"name":"drive.sh","version":"0"}}}' \
    '{"jsonrpc":"2.0","method":"notifications/initialized"}' \
    '{"jsonrpc":"2.0","id":2,"method":"tools/list"}' \
    '{"jsonrpc":"2.0","id":3,"method":"tools/call","params":{"name":"status","arguments":{}}}' \
    '{"jsonrpc":"2.0","id":4,"method":"tools/call","params":{"name":"describe","arguments":{"command":"count"}}}' \
    '{"jsonrpc":"2.0","id":5,"method":"tools/call","params":{"name":"call","arguments":{"name":"count","args":"{\"by\":100}"}}}' \
    '{"jsonrpc":"2.0","id":6,"method":"tools/call","params":{"name":"session-new","arguments":{"name":"by-mcp"}}}' \
    '{"jsonrpc":"2.0","id":7,"method":"tools/call","params":{"name":"load","arguments":{"level":"gym","session":"by-mcp"}}}' \
    '{"jsonrpc":"2.0","id":8,"method":"tools/call","params":{"name":"move","arguments":{"thing":"gym/crate-1","to":"0,3,-4.5","session":"by-mcp"}}}' \
    '{"jsonrpc":"2.0","id":9,"method":"tools/call","params":{"name":"step","arguments":{"n":600,"session":"by-mcp"}}}' \
    '{"jsonrpc":"2.0","id":10,"method":"tools/call","params":{"name":"call","arguments":{"name":"show","args":{"thing":"gym/crate-1"},"session":"by-mcp"}}}' \
    '{"jsonrpc":"2.0","id":11,"method":"tools/call","params":{"name":"step","arguments":{"n":1,"session":"no-such"}}}' \
    '{"jsonrpc":"2.0","id":12,"method":"tools/call","params":{"name":"status","arguments":{"host":"mini"}}}' \
    | timeout 30 "$BIN" mcp --session a 2>&1); code=$?
out="$mcp"
printf '%s\n' "$mcp" | cut -c1-400 | sed 's/$/ .../'
echo "(each line cut at 400 characters)"
status_is 0
want '"serverInfo":{"name":"duniya"'; want '"instructions":"How to work here.'; want 'Use these tools first'; want 'step {\"n\":600}'
want '"tools":[{"name":"guide"'; want '{"name":"describe"'; want '{"name":"status"'; want '{"name":"call"'
wantnot '{"name":"count","description"'
want '"structuredContent":{"ok":true,"command":"status"'; want '"structuredContent":{"ok":true,"command":"describe"'
want '"structuredContent":{"ok":true,"command":"count","given":{"session":"a","by":100}'; want '"result":{"test_box":true,"session":"a","count":117}'
tools=$(printf '%s\n' "$mcp" | grep -o '"name":"[a-z-]*","description"' | wc -l | tr -d ' ')
[ "$tools" = 15 ] || { echo "MISMATCH: the server offers $tools tools, wanted 15"; bad=$((bad + 1)); }
want '{"name":"look","description"'; want '{"name":"swap","description"'
# call takes its arguments as the object or as its text, and the schema says both.
want '"args":{"type":["object","string"]'
# Every tool takes the session as an argument of the call, so one MCP server works in any session.
want '{"name":"step","description"'; want '"session":{"type":["string","null"]'
want '"structuredContent":{"ok":true,"command":"load","given":{"session":"by-mcp","level":"gym","replace":false,"without_game":false}'
want '"changed":[{"thing":"by-mcp/world/tick","from":0,"to":600}]'
want '"structuredContent":{"ok":true,"command":"show"'; want '"tick":600,"revision":1'
want '"code":"no_session"'
# A host asked for in a call's arguments is refused as it is on the command line: nothing runs here instead.
want '"error":{"code":"host_not_built"'
# The same edit and the same ticks, asked over MCP, come to the same world as over the command line.
M600=$(printf '%s\n' "$mcp" | python3 -I -c 'import json, sys
for line in sys.stdin:
    try:
        answer = json.loads(line)
    except ValueError:
        continue
    if answer.get("id") == 9:
        print(answer["result"]["structuredContent"]["result"]["hash"])' 2>/dev/null)
same "tick 600, by the command line in session a and by MCP in session by-mcp" "$H600" "$M600"

run daemon-stop
status_is 0; want '"was_running":true'
sleep 0.5
run status
status_is 0; want '"running":false'
none_running "after daemon-stop"

# ---- a session that outlives its daemon: its tape was kept, and the first use replays it
echo
echo "\$ ls .duniya/sessions"
ls "$T/.duniya/sessions" 2>&1
[ -s "$T/.duniya/sessions/replay.tape" ] || { echo "MISMATCH: session replay was not kept"; bad=$((bad + 1)); }
[ -e "$T/.duniya/sessions/b.tape" ] && { echo "MISMATCH: a session that held no world was kept"; bad=$((bad + 1)); }

run show gym/crate-1 --session replay
status_is 0; want '"tick":600,"revision":1'
want "note: session \`replay\` was kept by an earlier daemon and has been made again by replay: level \`gym\`, 600 ticks replayed, state hash $H600"
run rewind 0 --session replay --json
status_is 0; wantnot '"notes"'
same "tick 600, in a session made again by the next daemon" "$H600" "$(pick "r['result']['hash']")"
run status
status_is 0; want '{"name":"a","calls":0,"idle_s":0,"level":"","tick":0,"asleep":true,"holds_mb":0}'

# ---- the project is the nearest folder upward that holds duniya.project
mkdir -p "$T/deep/down"
: > "$T/duniya.project"
echo
echo "\$ (cd deep/down && duniya status --session replay)"
out=$(cd "$T/deep/down" && timeout 30 "$BIN" status --session replay 2>&1); code=$?
printf '%s\n' "$out"
status_is 0; want '"running":true'; want "\"project\":\"$T\""; want '"level":"gym","tick":600'
[ -e "$T/deep/down/.duniya" ] && { echo "MISMATCH: a second project was made in a folder below"; bad=$((bad + 1)); }

run daemon-stop
status_is 0; want '"was_running":true'
sleep 0.5
run status
status_is 0; want '"running":false'; want '"project_rule":"the nearest folder upward that holds a file named duniya.project"'

# ---- hot swap: the game changed while the world runs, through the real program
# A project of its own, with a copy of the game's sources and of the interface they are built
# against. The repository's own game/ is never touched.
G="$T/game-project"
mkdir -p "$G/game" "$G/pkg/api"
: > "$G/duniya.project"
cp -R "$ROOT/game/src" "$G/game/src"
cp -R "$ROOT/pkg/api/src" "$G/pkg/api/src"
# grun WORDS...: like run, in the game's project. A build can take a while on a loaded machine.
grun() {
    echo
    echo "\$ (game-project) duniya $*"
    out=$(cd "$G" && timeout 180 "$BIN" "$@" 2>&1); code=$?
    printf '%s\n' "$out" | cut -c1-900
}
# ticks SESSION N: N steps of one tick each; prints `tick:hash` of each on one line.
ticks() {
    i=0; line=""
    while [ "$i" -lt "$2" ]; do
        one=$(cd "$G" && timeout 60 "$BIN" step 1 --session "$1" --json 2>&1) || { echo "refused: $(printf '%s' "$one" | cut -c1-300)"; return 1; }
        line="$line $(printf '%s' "$one" | python3 -I -c 'import json, sys
r = json.loads(sys.stdin.read())["result"]
print("%d:%s" % (r["to_tick"], r["hash"]))')"
        i=$((i + 1))
    done
    echo $line
}
# none_shared A B: no `tick:hash` of line A is in line B.
none_shared() {
    for one in $1; do
        case " $2 " in *" $one "*) return 1 ;; esac
    done
    [ -n "$1" ] && [ -n "$2" ]
}
grun session-new swapped
status_is 0
grun session-new plain
status_is 0
grun load gym --session swapped --json
status_is 0
# The commonest cause, said in one line: a program built without --export-rt loads no image.
case "$out" in *"built without \`--export-rt\`"*) echo "MISMATCH: this program was built without --export-rt, so it can host no game: build it with \`blood build --release --export-rt duniya.main -o bin/duniya\`; every step of the hot swap below fails for that one reason"; bad=$((bad + 1)) ;; esac
IMAGE0=$(pick "r['result']['image']")
[ "${#IMAGE0}" = 16 ] || { echo "MISMATCH: a world loaded in a project with a game names no image of it: '$IMAGE0'"; bad=$((bad + 1)); }
grun load gym --session plain --json
status_is 0
same "the image of the game both sessions start on" "$IMAGE0" "$(pick "r['result']['image']")"
grun step 90 --session swapped --json
status_is 0
S90=$(pick "r['result']['hash']")
grun step 90 --session plain --json
status_is 0
same "tick 90, in the session to be swapped and in the one left alone" "$S90" "$(pick "r['result']['hash']")"
BEFORE=$(ticks swapped 10); BEFORE_PLAIN=$(ticks plain 10)
echo
echo "ticks 91 to 100, to be swapped: $BEFORE"
echo "ticks 91 to 100, left alone:    $BEFORE_PLAIN"
if [ -n "$BEFORE" ] && [ "$BEFORE" = "$BEFORE_PLAIN" ]; then echo "SAME HASHES: every tick from 91 to 100, before the swap, in both sessions"
else echo "MISMATCH: the two sessions differ before the swap"; bad=$((bad + 1)); fi
S100=${BEFORE##*:}

# One constant changed, in the scratch copy.
sed 's/^pub const PUSH: f32 = 2.0$/pub const PUSH: f32 = 3.5/' "$G/game/src/game.blood" > "$G/game.new" && mv "$G/game.new" "$G/game/src/game.blood"
grep -q '^pub const PUSH: f32 = 3.5$' "$G/game/src/game.blood" || { echo "MISMATCH: the game's constant PUSH was not found to change"; bad=$((bad + 1)); }
cmp -s "$ROOT/game/src/game.blood" "$G/game/src/game.blood" && { echo "MISMATCH: the scratch copy of the game was not changed"; bad=$((bad + 1)); }
LOAD=$(uptime | sed 's/.*load average[s]*: *//')
grun swap --session swapped --json
status_is 0; want '"how":"kept","line":"how=kept new: code (image '; want ', from tick 101 on); the same: state"'; want '"tick":100,"runs_from_tick":101'; want '"rows_before":96,"rows":96'
want '"changed":[{"thing":"swapped/game/swaps","from":0,"to":1}]'; want '"kind":"game-image","path":"swapped/game@tick/100"'
IMAGE1=$(pick "r['result']['image']")
differ "the image that ran and the image that now runs" "$IMAGE0" "$IMAGE1"
same "the image that ran, as load named it and as swap names it" "$IMAGE0" "$(pick "r['result']['image_before']")"
WHOLE=$(pick "r['result']['whole_ms']")
echo "swap: the whole call $WHOLE ms (build $(pick "r['result']['build_ms']") ms, rehearsal $(pick "r['result']['rehearsal_ms']") ms), on $HOST, load $LOAD"
# The budget of a swap is an Apple M3's, and a loaded M3 says nothing by it. Otherwise the time is printed and not held.
CHIP=$(sysctl -n machdep.cpu.brand_string 2>/dev/null || echo unknown)
if [ "$CHIP" = "Apple M3" ] && [ -n "${DUNIYA_JUDGE_TIMES:-}" ]; then
    [ "$(pick "r['result']['whole_ms'] < 1000")" = True ] || { echo "MISMATCH: the swap took $WHOLE ms on the M3, over the budget of 1000 ms"; bad=$((bad + 1)); }
else
    echo "NOT CHECKED: the budget of 1000 ms is an Apple M3's, judged only with DUNIYA_JUDGE_TIMES=1; here, on $HOST, the time is only printed"
    unchecked=$((unchecked + 1))
fi
# The swap itself changed no state: the world stands at tick 100 as it did.
grun rewind 0 --session swapped --json
status_is 0
same "tick 100, before the swap and after it: the game's rows and the world are kept" "$S100" "$(pick "r['result']['hash']")"
AFTER=$(ticks swapped 10); AFTER_PLAIN=$(ticks plain 10)
echo
echo "ticks 101 to 110, swapped:    $AFTER"
echo "ticks 101 to 110, left alone: $AFTER_PLAIN"
if none_shared "$AFTER" "$AFTER_PLAIN"; then echo "DIFFERENT HASHES: every tick from 101 to 110, from the swap on, differs from the unswapped run"
else echo "MISMATCH: a tick from the swap on has the hash of the unswapped run"; bad=$((bad + 1)); fi
grun step 90 --session swapped --json
status_is 0; want '"to_tick":200'
S200=$(pick "r['result']['hash']")
grun step 90 --session plain --json
status_is 0
differ "tick 200, swapped at 100 and never swapped" "$S200" "$(pick "r['result']['hash']")"

# Back to before the swap and forward across it: each stretch runs on the image it first ran on.
grun rewind --to 90 --session swapped --json
status_is 0
same "tick 90, after a rewind across the swap" "$S90" "$(pick "r['result']['hash']")"
ACROSS=$(ticks swapped 20)
echo
echo "ticks 91 to 110, again: $ACROSS"
if [ -n "$ACROSS" ] && [ "$ACROSS" = "$BEFORE $AFTER" ]; then echo "SAME HASHES: every tick from 91 to 110, across the swap at 100, the second time as the first"
else echo "MISMATCH: stepping forward across the swap after a rewind did not give the hashes of the first time"; bad=$((bad + 1)); fi
grun step 90 --session swapped --json
status_is 0; want '"replayed":90'; want '"same_as_first":true'
same "tick 200, the second time" "$S200" "$(pick "r['result']['hash']")"

# A swap that does not build is a receipt, not an error, and changes nothing.
sed 's/^pub const PUSH: f32 = 3.5$/pub const PUSH: f32 = 3.5 oops/' "$G/game/src/game.blood" > "$G/game.new" && mv "$G/game.new" "$G/game/src/game.blood"
grun swap --session swapped --json
status_is 1; want '"nothing_done":true'; want '"how":"refused","line":"how=refused stage=build why='; want '"stage":"build"'; want '"changed":[]'; want "the swap was refused and nothing was changed"
same "the image that runs, after a swap that was refused" "$IMAGE1" "$(pick "r['result']['image']")"
grun rewind 0 --session swapped --json
status_is 0
same "tick 200, after a swap that was refused" "$S200" "$(pick "r['result']['hash']")"
# A swap that changes the type of the game's state carries every row over.
sed -e 's/^pub const PUSH: f32 = 3.5 oops$/pub const PUSH: f32 = 3.5/' -e 's/^    knocks: u64 = 0,$/    knocks: u64 = 0, bonus: u64 = 0,/' "$G/game/src/game.blood" > "$G/game.new" && mv "$G/game.new" "$G/game/src/game.blood"
grun swap --session swapped --json
status_is 0; want '"how":"carried","line":"how=carried rows=96 new: code (image '; want 'state (96 rows were carried over into its new form)"'; want '"tick":200,"runs_from_tick":201'; want '"rows_before":96,"rows":96'
IMAGE2=$(pick "r['result']['image']")
grun step 50 --session swapped --json
status_is 0; want '"to_tick":250'
S250=$(pick "r['result']['hash']")
grun tape-save tapes/swapped.tape --session swapped --json
status_is 0

# The daemon ends. The next one makes the session again from its tape, each stretch on its kept image.
grun daemon-stop
status_is 0; want "ok daemon-stop"
sleep 0.5
[ -z "$(ours)" ] || { echo "MISMATCH: the game project's daemon still runs"; bad=$((bad + 1)); }
grun step 50 --session swapped --json
status_is 0; want '"to_tick":300'
want "session \`swapped\` was kept by an earlier daemon and has been made again by replay: level \`gym\`, 250 ticks replayed, state hash $S250"
S300=$(pick "r['result']['hash']")
grun rewind --to 200 --session swapped --json
status_is 0
same "tick 200, in the session a new daemon made again across two swaps" "$S200" "$(pick "r['result']['hash']")"
grun rewind --to 90 --session swapped --json
status_is 0
same "tick 90, in the session made again" "$S90" "$(pick "r['result']['hash']")"
ACROSS=$(ticks swapped 20)
if [ -n "$ACROSS" ] && [ "$ACROSS" = "$BEFORE $AFTER" ]; then echo "SAME HASHES: every tick from 91 to 110, across the swap, in the session a new daemon made again"
else echo "MISMATCH: after the daemon was started again, the ticks across the swap did not give the hashes of the first time: $ACROSS"; bad=$((bad + 1)); fi
# The tape as a file says which image ran from which tick: a fresh session replays it to the same hash.
grun session-new again
status_is 0
grun tape-run tapes/swapped.tape --session again --json
status_is 0; want '"to_tick":250'; want '"saved_at_tick":250,"same_as_saved":true'
same "tick 250, recorded across two swaps and replayed from the file" "$S250" "$(pick "r['result']['hash']")"
same "the image that computes tick 251, as the swap named it and as the replay names it" "$IMAGE2" "$(pick "r['result']['image']")"
grun daemon-stop
status_is 0
sleep 0.5
# The repository's own game was not touched.
(cd "$ROOT" && git diff --quiet -- game) || { echo "MISMATCH: the repository's own game/ was changed"; bad=$((bad + 1)); }

echo
echo "\$ pgrep -x $NAME     (those whose folder is $T or in it)"
left=$(ours)
echo "${left:-nothing}"
[ -z "$left" ] || { echo "MISMATCH: something is left running"; bad=$((bad + 1)); }
[ -e "$T/.duniya/daemon" ] && { echo "MISMATCH: the port file is still there"; bad=$((bad + 1)); }

echo
if [ "$bad" = 0 ]; then echo "drive: GREEN, $unchecked steps not checked, $HOST, $BLOOD_IS"; else echo "drive: RED, $bad mismatches"; fi
[ "$bad" = 0 ]
