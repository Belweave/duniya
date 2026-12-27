#!/bin/sh
# The same tape gives the same world on every machine, or this says where it stops doing so.
#
# Replays the committed tape pkg/cli/tapes/gym-10000.tape (10,000 ticks on the gym, with edits)
# through the built program, twice, in two sessions of one temporary project. Writes
# pkg/cli/out/hashes-<host>.txt with the state hash every 100 ticks and a final one, and holds
# it against every other machine's file in that folder. The last line is `GREEN: <host>` or
# `RED: ...`. Leaves nothing running. Needs Blood and Python's standard library, nothing else.
#
#   pkg/cli/tools/same.sh             build bin/duniya, replay, write, compare
#   pkg/cli/tools/same.sh --record    make the tape again from the recipe below, then the same
#   DUNIYA_BIN=path pkg/cli/tools/same.sh     use that program, without building; a path from
#                                             the caller's folder will do
#
# Commit the file it writes: it is what the other machines compare with. <host> is what
# tools/host.sh says. A tape is inputs and edits, no state, so it is the same file everywhere;
# record it again only when the gym changes, and then run this on every machine again.
CALLER=$(pwd)
cd "$(dirname "$0")/../../.." || exit 1
ROOT=$(pwd)
export PATH="$HOME/.blood/bin:$PATH"
TAPE="$ROOT/pkg/cli/tapes/gym-10000.tape"
HOST=$("$ROOT/tools/host.sh")
OUT="$ROOT/pkg/cli/out/hashes-$HOST.txt"
record=0
[ "${1:-}" = "--record" ] && record=1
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
BLOOD_IS=$(blood --version 2>/dev/null | head -1)
mkdir -p "$ROOT/pkg/cli/out" "$ROOT/pkg/cli/tapes"
# Scratch goes where the machine says a cache or temporary files go, never under ~/.cache by
# itself: XDG_CACHE_HOME when set, else a folder under TMPDIR, else the system's temporary folder.
SCRATCH="${XDG_CACHE_HOME:-${TMPDIR:-/tmp}}"
mkdir -p "$SCRATCH" || exit 1
T=$(mktemp -d "$SCRATCH/duniya-same.XXXXXX") || exit 1
T=$(cd "$T" && pwd -P)
# The scratch project must be a project of its own: no folder above it may hold duniya.project.
up="$T"
while [ "$up" != "/" ] && [ -n "$up" ]; do
    up=$(dirname "$up")
    [ -e "$up/duniya.project" ] && { rmdir "$T"; echo "RED: the scratch folder $T lies inside the project $up; set TMPDIR or XDG_CACHE_HOME to a folder outside any project"; exit 1; }
done
# The daemon's socket goes where the machine keeps a user's sockets, or else into the scratch too.
export XDG_RUNTIME_DIR="${XDG_RUNTIME_DIR:-$SCRATCH}"
export DUNIYA_HOST="$HOST"       # receipts name the machine by its short name, never by its network name
export DUNIYA_QUIET_S=60          # a daemon this script loses still ends by itself in a minute

NAME=$(basename "$BIN" | cut -c1-15)
cwd_of() {
    if [ -d /proc/self ]; then readlink "/proc/$1/cwd" 2>/dev/null
    else lsof -a -d cwd -p "$1" -Fn 2>/dev/null | sed -n 's/^n//p'
    fi
}
ours() {
    for pid in $(pgrep -x "$NAME"); do
        [ "$(cwd_of "$pid")" = "$T" ] && echo "$pid"
    done
}
tidy() {
    (cd "$T" && timeout 10 "$BIN" daemon-stop >/dev/null 2>&1)
    sleep 0.3
    for pid in $(ours); do kill -9 "$pid" 2>/dev/null; done
    sock=$(sed -n 's/.*"socket":"\([^"]*\/duniya-[0-9a-f]*\.sock\)".*/\1/p' "$T/.duniya/daemon" 2>/dev/null)
    [ -n "$sock" ] && rm -f "$sock"
    rm -rf "$T"
}
trap tidy EXIT
cd "$T" || exit 1
mkdir -p tapes

# red WHY: the verdict, and the end.
red() { echo "RED: $*"; exit 1; }
# ask WORDS...: one command; a refusal ends the run, with the refusal shown.
ask() {
    out=$(timeout 300 "$BIN" "$@" --json 2>&1) || red "\`duniya $*\` did not answer ok: $(printf '%s' "$out" | cut -c1-400)"
}

if [ "$record" = 1 ]; then
    # The recipe. 10,000 ticks: bodies moved and pushed, the walker walked, turned and jumped,
    # long rests so that islands of bodies fall asleep and are woken again.
    echo "== recording $TAPE"
    ask session-new record
    s="--session record"
    ask load gym $s
    ask move gym/crate-1 --to 0,3,-4.5 $s;  ask step 300 $s
    ask push gym/ball --by 0,40,25 $s;      ask step 300 --walk forward $s
    ask step 200 --walk left --turn 3 $s
    ask push gym/crate-2 --by 20,60,0 $s;   ask step 400 --jump $s
    ask move gym/crate-3 --to 2,4,2 $s;     ask step 500 --walk back $s
    ask move gym/ball --to -3,6,3 $s;       ask step 800 $s
    ask push gym/crate-4 --by 0,80,0 $s;    ask step 500 --walk right --turn -2 $s
    ask push gym/crate-5 --by -30,30,30 $s; ask step 1000 --walk forward --jump $s
    ask move gym/crate-2 --to 1,5,1 $s;     ask push gym/crate-2 --by 10,0,10 $s; ask step 1500 $s
    ask push gym/ball --by 50,0,0 $s;       ask step 1500 --walk left $s
    ask step 1000 --turn 5 $s
    ask move gym/crate-5 --to -2,2,-2 $s;   ask step 2000 --walk forward $s
    ask tape-save tapes/recorded.tape $s
    printf '%s\n' "$out" | python3 -I -c 'import json, sys
r = json.loads(sys.stdin.read())["result"]
print("recorded: level %s, %d ticks, %d edits, %d bytes, hash %s at the end" % (r["level"], r["ticks"], r["edits"], r["bytes"], r["hash"]))
sys.exit(0 if r["ticks"] == 10000 else 1)' || red "the recipe did not come to 10,000 ticks"
    cp tapes/recorded.tape "$TAPE" || red "the tape could not be put at $TAPE"
fi

[ -s "$TAPE" ] || red "there is no tape at $TAPE; \`same.sh --record\` makes one"
cp "$TAPE" tapes/gym-10000.tape || red "the tape could not be copied into the temporary project"

echo "== replaying $(basename "$TAPE") twice on $HOST, $BLOOD_IS"
ask session-new same-1
ask tape-run tapes/gym-10000.tape --every 100 --session same-1
printf '%s\n' "$out" > first.json
# Between the two, the daemon is stopped: the second replay is by another process.
ask daemon-stop
sleep 0.5
ask session-new same-2
ask tape-run tapes/gym-10000.tape --every 100 --session same-2
printf '%s\n' "$out" > second.json
# And far back in the first of them, made again from its kept tape: the level is built again
# and the tape replayed from tick 0 to the middle.
ask rewind --to 5000 --session same-1
printf '%s\n' "$out" > middle.json
ask daemon-stop
sleep 0.5
left=$(ours)

python3 -I - "$TAPE" "$OUT" "$HOST" "$BLOOD_IS" "$(uname -sm)" "$left" <<'PY'
import glob, hashlib, json, os, sys
tape, out, host, blood, system, left = sys.argv[1:7]

def red(why):
    print("RED: " + why)
    sys.exit(1)

def rows(path):
    with open(path) as f:
        r = json.loads(f.read())["result"]
    if r["hashes_left_out"] != 0:
        red("the replay left hashes out of its list")
    return r, [(h["tick"], h["hash"]) for h in r["hashes"]]

def held(path):
    """The lines of a hashes file that are compared: all but the ones that start with #."""
    with open(path) as f:
        return [line.rstrip("\n") for line in f if not line.startswith("#")]

def first_difference(ours, theirs):
    for i in range(max(len(ours), len(theirs))):
        a = ours[i] if i < len(ours) else "nothing"
        b = theirs[i] if i < len(theirs) else "nothing"
        if a != b:
            return f"`{a}` here, `{b}` there"
    return ""

first, one = rows("first.json")
second, two = rows("second.json")
if first["ticks"] != 10000 or first["to_tick"] != 10000 or first["edits"] == 0 or first["level"] != "gym":
    red(f"the tape is not 10,000 ticks with edits on the gym: {first['ticks']} ticks, {first['edits']} edits, level {first['level']}")
ticks = [t for t, _ in one]
if ticks != list(range(100, 10001, 100)):
    red(f"the replay did not report a hash every 100 ticks up to 10,000: it reported {len(ticks)}")
if one != two or first["hash"] != second["hash"]:
    at = next((a[0] for a, b in zip(one, two) if a != b), 10000)
    red(f"{host} does not agree with itself: two replays by two processes differ from tick {at}")
with open("middle.json") as f:
    middle = json.loads(f.read())["result"]
if (middle["to_tick"], middle["hash"]) != one[49]:
    red(f"{host} does not agree with itself: tick 5000 was {one[49][1]} in the replay and is {middle['hash']} after a rewind to it")
if left:
    red(f"a daemon of the temporary project is still running: {left}")

with open(tape, "rb") as f:
    sha = hashlib.sha256(f.read()).hexdigest()
lines = [f"tape {os.path.basename(tape)} sha256 {sha}",
         f"level {first['level']} ticks {first['ticks']} edits {first['edits']}"]
lines += [f"tick {t} {h}" for t, h in one]
lines.append(f"final {first['to_tick']} {first['hash']}")
before = held(out) if os.path.exists(out) else None
with open(out, "w") as f:
    # Nothing in the file but what the replay computed: the same bits give the same bytes,
    # so `git diff` on a machine's own file says whether this run computed other bits than last time.
    f.write(f"# Written by pkg/cli/tools/same.sh on {host}. Lines that start with # are not compared.\n")
    f.write("# The state hash of the gym as the tape is replayed, every 100 ticks, and at the end.\n")
    f.write("\n".join(lines) + "\n")
print(f"{host}: {system}, {blood}")
print(f"wrote {os.path.relpath(out, os.path.dirname(os.path.dirname(os.path.dirname(os.path.dirname(out)))))}: {len(one)} hashes and a final one")
print(f"tick 100 {one[0][1]}, tick 5000 {one[49][1]}, final {first['to_tick']} {first['hash']}")
print(f"two replays by two processes agree at all {len(one)} ticks; a rewind to tick 5000 agrees too, by {middle['how']}")
if before is not None and before != lines and before[:1] == lines[:1]:
    print(f"note: this machine's own file said otherwise before this run, for the same tape: {first_difference(lines, before)}")

others = sorted(p for p in glob.glob(os.path.join(os.path.dirname(out), "hashes-*.txt")) if p != out)
differing = []
for path in others:
    name = os.path.basename(path)[len("hashes-"):-len(".txt")]
    theirs = held(path)
    if theirs[:1] != lines[:1]:
        differing.append(f"{name} replayed another tape ({' '.join(theirs[:1])[:60]}): run same.sh there again")
    elif theirs != lines:
        differing.append(f"{name} differs: {first_difference(lines, theirs)}")
    else:
        print(f"the same as {name}: all {len(lines) - 2} hashes")
if differing:
    red("; ".join(differing))
if not others:
    print("held against no other machine: no other hashes file is in pkg/cli/out yet")
print(f"GREEN: {host}")
PY
