#!/bin/sh
# The real game half joined to the real world, shown end to end on this machine: the room
# host (pkg/play/program/src/room.blood) runs the committed tape of sim.testworld with the image of
# game/ as the game half, and every case below is a run of that host. macOS or Linux.
#
#   try.sh               every case, the times, then `GREEN: every case held` (exit 0) or
#                        `RED: did not hold: ...` (exit 1)
#   try.sh --judge-time  the same, and on the M3 the swap's median must be under its pass line. A benchmark: only
#                        a machine with nothing else to do can say anything by it
#   try.sh --plant NAME  the same with one fault planted in the source (the table is in
#                        plant.py; `plant.py --apply x` lists the names). The case named for
#                        the fault must be RED and no other. The source is put back.
#   try.sh --keep        do not remove the scratch at the end
#   try.sh --clean       remove the scratch and the build stores Blood keeps for it
#
# A run prints the hash file on its standard output: `tick whole host game` every so many
# ticks (`whole`: the snapshot of both halves; `host`: the host's half alone; `game`: the
# image's own hash of its state), and `E ...` events on its standard error. A case compares
# those with a run that was never edited.
#
# It writes pkg/play/out/hashes-<host>.txt (the kind of machine is tools/host.sh's) when
# the plain case holds and no fault is planted. Commit it: `cross` compares this run with
# every other machine's file there.
#
# The edits are folders: copies of game/src with one line changed by this script, under the
# scratch. Nothing in game/ or pkg/ is edited, except by --plant. Scratch: a folder of this
# checkout's own under the system's temporary folder (printed on the first line), and Blood's
# stores for the packages assembled there. It is outside the checkout because Blood loads
# every .blood file under a member's folder as that member's source. Both are removed at the
# end unless a case was RED without a plant (then they are kept to be read; --clean removes
# them). No sound, no window, one process at a time, no run longer than 20 seconds; the whole
# script takes about a minute.
set -u
here=$(cd "$(dirname "$0")" && pwd)
root=$(cd "$here/../../.." && pwd)
tmp=$(cd "${TMPDIR:-/tmp}" && pwd -P)
out=$tmp/duniya-play-$(printf '%s' "$root" | cksum | cut -d' ' -f1)
PATH=$HOME/.blood/bin:$PATH
export PATH
host=$(sh "$root/tools/host.sh")
tape=$root/pkg/sim/tape/world.tape
mine=$root/pkg/play/out/hashes-$host.txt
# The tick whose first run is on new code, the length of a run that is compared tick by
# tick, the rows of the game's table, the edits of the timed run, the pass line on the M3.
K=2501
W=3000
ROWS=96
EDITS=5
LINE_MS=1000

clean() {
    sh "$here/clean.sh" "$out"
    return 0
}

plant=
keep=
judge=
case "${1:-}" in
    --plant) plant=${2:-}; [ -n "$plant" ] || { echo "usage: try.sh --plant NAME"; exit 2; } ;;
    --keep) keep=1 ;;
    --judge-time) judge=1 ;;
    --clean) python3 "$here/plant.py" --restore > /dev/null 2>&1; clean; echo "cleaned: $out and its build stores"; exit 0 ;;
    "") ;;
    *) echo "usage: try.sh [--judge-time | --plant NAME | --keep | --clean]"; exit 2 ;;
esac

leave() { python3 "$here/plant.py" --restore > /dev/null 2>&1; }
trap leave EXIT
trap 'exit 130' INT TERM

# limit SECONDS CMD...: the command, ended by the system if it runs longer
# The limit ends a host that hangs; it is no speed limit (docs/lessons.md).
limit() { perl -e 'alarm shift; exec @ARGV or exit 127' "$@"; }
load() { uptime | sed 's/.*load averages*: *//'; }
# stats "a b c" -> "median worst"
stats() { printf '%s\n' $1 | sort -n | awk '{ v[NR] = $1 } END { if (NR == 0) print "- -"; else print v[int((NR + 1) / 2)], v[NR] }'; }
# field KEY LINE -> the value of KEY=value in an event line
field() { printf '%s\n' "$2" | tr ' ' '\n' | sed -n "s/^$1=//p" | head -1; }
ms() { awk -v u="$1" 'BEGIN { if (u == "-" || u == "") print "-"; else printf "%.0f", u / 1000 }'; }

failed=""
# verdict KEY "what is claimed" "what was found instead, empty if it held"
verdict() {
    if [ -z "$3" ]; then echo "$1: $2: yes"; else echo "$1: $2: NO   <-- $3"; failed="$failed $1"; fi
}
# need "what was found instead" CMD...: keeps the first thing that did not hold in $why
why=""
need() { found=$1; shift; if [ -z "$why" ] && ! "$@"; then why=$found; fi; }
is() { [ "$1" = "$2" ]; }
isnt() { [ -n "$1" ] && [ -n "$2" ] && [ "$1" != "$2" ]; }
says() { case "$1" in *"$2"*) return 0 ;; *) return 1 ;; esac; }
more() { [ -n "$1" ] && [ "$1" -gt "$2" ] 2>/dev/null; }
# went_live LINE: the receipt says the image was taken, the state kept or carried
went_live() { case "$(field how "$1")" in kept | carried) return 0 ;; *) return 1 ;; esac; }

# ---- the hash lines of a run ---------------------------------------------------------------
# pick NAME PASS COL FROM TO -> "tick hash" of that column (2 whole, 3 host, 4 game) for
# FROM <= tick <= TO. PASS 1: the lines before the run went back; 2: the lines after.
pick() {
    awk -v want="$2" -v c="$3" -v a="$4" -v b="$5" 'BEGIN { p = 1 } /^# back/ { p = 2; next } /^#/ || $1 == "final" { next }
        p == want && $1 >= a && $1 <= b { print $1, $c }' "$out/$1.out"
}
count() { wc -l < "$1" | tr -d ' '; }
# all_same N1 P1 N2 P2 COL FROM TO HOWMANY: both runs have that many lines there, all equal
all_same() {
    pick "$1" "$2" "$5" "$6" "$7" > "$out/.l"; pick "$3" "$4" "$5" "$6" "$7" > "$out/.r"
    [ "$(count "$out/.l")" = "$8" ] && cmp -s "$out/.l" "$out/.r"
}
# none_same ...: both have that many lines there, and no tick has the same hash in both
none_same() {
    pick "$1" "$2" "$5" "$6" "$7" > "$out/.l"; pick "$3" "$4" "$5" "$6" "$7" > "$out/.r"
    [ "$(count "$out/.l")" = "$8" ] && [ "$(count "$out/.r")" = "$8" ] &&
        [ "$(paste -d' ' "$out/.l" "$out/.r" | awk '$2 == $4' | wc -l | tr -d ' ')" = 0 ]
}
# where_off: after all_same or none_same, the first tick that is not as it should be
first_other() { paste -d' ' "$out/.l" "$out/.r" | awk '$2 != $4 { print $1; exit }'; }
first_equal() { paste -d' ' "$out/.l" "$out/.r" | awk '$2 == $4 { print $1; exit }'; }
receipt() { grep '^E receipt' "$out/$1.err" | head -1; }
said() { grep "^E $2" "$out/$1.err" | head -1; }
code() { cat "$out/$1.code" 2>/dev/null; }
last() { tail -1 "$out/$1.err" 2>/dev/null | cut -c1-300; }

# run NAME WORDS...: one run of the room host, to NAME.out, NAME.err and NAME.code. `into`
# is the folder of its scratch and of the images it keeps.
into=
run() {
    name=$1; shift
    limit 90 "$out/room" scratch="${into:-$out}/scratch" kept="${into:-$out}/kept" toolchain="$tc" tape="$tape" "$@" > "$out/$name.out" 2> "$out/$name.err"
    echo $? > "$out/$name.code"
}

# variant NAME PERL...: a copy of game/src with game.blood changed by each expression
variant() {
    vname=$1; shift
    mkdir -p "$out/src/$vname"
    for f in "$root"/game/src/*.blood; do
        case "$f" in *_tests.blood) ;; *) cp "$f" "$out/src/$vname/" ;; esac
    done
    for e in "$@"; do
        cp "$out/src/$vname/game.blood" "$out/.before"
        perl -0pi -e "$e" "$out/src/$vname/game.blood"
        if cmp -s "$out/.before" "$out/src/$vname/game.blood"; then
            echo "RED: the edit '$vname' could not be made: game.blood no longer has the line it changes ($e)"
            exit 1
        fi
    done
}

# ---- set up -------------------------------------------------------------------------------
python3 "$here/plant.py" --restore > /dev/null 2>&1
clean
mkdir -p "$out"
tc=$(sed -n 's/.*toolchain: "\(.*\)".*/\1/p' "$root/workspace.blood" | head -1)
case $(uname -s) in
    Darwin) machine="$(sysctl -n hw.model 2>/dev/null), $(sysctl -n machdep.cpu.brand_string 2>/dev/null)"; suffix=.dylib ;;
    *) machine="$(sed -n 's/^model name[^:]*: *//p' /proc/cpuinfo 2>/dev/null | head -1)"; suffix=.so ;;
esac
machine="$host ($machine, $(uname -sr))"
blood=$(cd "$root" && blood -V 2>/dev/null | head -1)
echo "== pkg/play/tools/try.sh on $machine; $blood, workspace pin $tc; load average $(load); scratch $out"
case "$out/" in "$root"/*) echo "RED: the scratch is inside the checkout"; exit 1 ;; esac

expect=
if [ -n "$plant" ]; then
    planted=$(python3 "$here/plant.py" --apply "$plant") || { echo "$planted"; exit 2; }
    expect=$(printf '%s' "$planted" | cut -f1)
    echo "== PLANTED FAULT $plant: $(printf '%s' "$planted" | cut -f2). The case '$expect' must be RED below, and no other."
fi

echo "== build: the room host, once, with optimisation"
t0=$(perl -MTime::HiRes=time -e 'printf "%d\n", time * 1000')
(cd "$root" && blood build play.room.main --release --export-rt -o "$out/room") > "$out/room.build.log" 2>&1 || {
    echo "RED: the room host did not build"; sed -n 1,12p "$out/room.build.log"; exit 1; }
t1=$(perl -MTime::HiRes=time -e 'printf "%d\n", time * 1000')
echo "   built in $((t1 - t0)) ms"

A="api=$root/pkg/api/src"
G="game=$root/game/src"
variant same
variant const 's/\npub const PUSH: f32 = 2\.0\n/\npub const PUSH: f32 = 3.5\n/'
variant field 's/\n    rng: u64 = 0,\n/\n    rng: u64 = 0,\n    wind: f32 = 0.25,\n/'
# It traps only in a world that is past tick 400: a rehearsal on a fresh world would not see it.
variant trap  's/\n    let n = g\.movers\.len\(\)\n    let have/\n    let n = g.movers.len()\n    if api.World.tick() > 400 { let _ = g.movers.gain[n] }\n    let have/'
# A number the game hands to the engine: how fast the walker walks.
variant pace 's/\npub const PACE: api\.Pace = api\.Pace \{ speed: 5\.0,/\npub const PACE: api.Pace = api.Pace { speed: 2.5,/'
# The same trap in the game's second call.
variant late 's/\n    for i in 0\.\.api\.World\.events\(\) \{/\n    if api.World.tick() > 400 { let _ = g.movers.gain[g.movers.len()] }\n    for i in 0..api.World.events() {/'
variant stop  's/\n    g\.tick \+= 1\n    api\.GO\n/\n    g.tick += 1\n    if g.lost > 0 { return 7 }\n    api.GO\n/'
k=1
while [ $k -le $EDITS ]; do
    variant "const-$k" "s/\\npub const PUSH: f32 = 2\\.0\\n/\\npub const PUSH: f32 = 2.$k\\n/"
    k=$((k + 1))
done

# ---- the tape, twice ----
echo "== the cases: the tape of sim.testworld (pkg/sim/tape/world.tape), the image of game/ as the game half"
run plain "$A" "$G"
into=$out/again
run again "$A" "$G"
into=
why=""
need "the run ended with exit $(code plain): $(last plain)" is "$(code plain)" 0
need "the second run ended with exit $(code again): $(last again)" is "$(code again)" 0
need "the tape in the header is not the committed 10,000 ticks: $(sed -n 2p "$out/plain.out")" says "$(sed -n 2p "$out/plain.out")" "ticks 10000 every 100"
need "$(grep -c '^[0-9]' "$out/plain.out") hash lines, not 100" is "$(grep -c '^[0-9]' "$out/plain.out")" 100
need "the file does not end with the final hash" says "$(tail -1 "$out/plain.out")" "final "
need "the second run, built again in another folder, has other hashes: first at $(diff "$out/plain.out" "$out/again.out" | sed -n 2p | cut -c3-20)" cmp -s "$out/plain.out" "$out/again.out"
PLAIN=$(field id "$(said plain start)")
need "the game's second call was told of no contact or no landing: $(said plain done)" more "$(field game_met "$(said plain done)")" 0
need "the game's second call was told of no contact or no landing: $(said plain done)" more "$(field game_landed "$(said plain done)")" 0
need "the image's id is not on the file's third line" is "$(sed -n 3p "$out/plain.out")" "# image $PLAIN"
written="written to pkg/play/out/hashes-$host.txt"
if [ -z "$why" ] && [ -z "$plant" ]; then
    mkdir -p "$root/pkg/play/out" && cp "$out/plain.out" "$mine"
else
    written="NOT written to pkg/play/out/hashes-$host.txt (a fault is planted, or this did not hold)"
fi
verdict plain "the tape run twice with the image as the game half gives the same hashes, 100 of them and a final one; $written" "$why"

# ---- against the other machines ----
why=""
others=0
for theirs in "$root"/pkg/play/out/hashes-*.txt; do
    [ -f "$theirs" ] || continue
    [ "$theirs" = "$mine" ] && continue
    others=$((others + 1))
    need "$(basename "$theirs") differs from this run: first at $(diff "$out/plain.out" "$theirs" | sed -n 2p | cut -c3-20)" cmp -s "$out/plain.out" "$theirs"
done
need "no other machine's file is in pkg/play/out to compare with" more "$others" 0
verdict cross "this run's hashes equal every other machine's committed file, line for line ($others of them): the game's half, packed as JSON text with its floats, is the same bytes there" "$why"

# ---- a changed constant ----
run base1 "$A" "$G" ticks=$W every=1
run const1 "$A" "$G" ticks=$W every=1 swap=$K:"$out/src/const"
r=$(receipt const1)
CONST=$(field id "$r")
why=""
need "the plain run of $W ticks ended with exit $(code base1): $(last base1)" is "$(code base1)" 0
need "the host ended with exit $(code const1): $(last const1)" is "$(code const1)" 0
need "the receipt: ${r:-none}" is "$(field how "$r")" kept
need "the new code was live at tick $(field tick "$r"), not $K" is "$(field tick "$r")" $K
need "the rows: $(field rows_before "$r") before, $(field rows_after "$r") after" is "$(field rows_before "$r") $(field rows_after "$r")" "$ROWS $ROWS"
need "the game's own tick: $(field game_tick_before "$r") before, $(field game_tick_after "$r") after" is "$(field game_tick_before "$r") $(field game_tick_after "$r")" "$((K - 1)) $((K - 1))"
need "the game's half changed in the swap" is "$(field game_before "$r")" "$(field game_after "$r")"
need "the host's half changed in the swap" is "$(field host_before "$r")" "$(field host_after "$r")"
need "the image that runs after has the id of the one before" isnt "$CONST" "$PLAIN"
need "a hash before tick $K is not the plain run's: first at tick $(all_same const1 1 base1 1 2 1 $((K - 1)) $((K - 1)); first_other)" all_same const1 1 base1 1 2 1 $((K - 1)) $((K - 1))
need "a hash from tick $K on is still the plain run's: first at tick $(none_same const1 1 base1 1 2 $K $W $((W - K + 1)); first_equal)" none_same const1 1 base1 1 2 $K $W $((W - K + 1))
need "the game's own tick at the end is $(field game_tick "$(said const1 done)")" is "$(field game_tick "$(said const1 done)")" $W
verdict constant "PUSH changed and swapped so that tick $K is the first on it: every hash before $K is the plain run's, every hash from $K on differs; $ROWS rows and the game's own tick are kept; the receipt says kept" "$why"

# ---- a number of the engine's that the game sets ----
# It lies in the host's half, so that is all this looks at (column 3).
run pace1 "$A" "$G" ticks=$W every=1 swap=$K:"$out/src/pace"
r=$(receipt pace1)
PACE=$(field id "$r")
RP="ticks=1000 every=50"
run pace0 "$A" "$G" $RP
run pace-back "$A" "$G" $RP take=601:"$PACE" rewind=900:400:"$PLAIN"
run pace-on "$A" "$G" $RP take=601:"$PACE" rewind=900:700
why=""
need "the host ended with exit $(code pace1): $(last pace1)" is "$(code pace1)" 0
# Whether the state stayed in its box is the case above's to say.
need "the receipt: ${r:-none}" went_live "$r"
need "a half changed in the swap itself" is "$(field game_before "$r") $(field host_before "$r")" "$(field game_after "$r") $(field host_after "$r")"
need "the host's half before tick $K is not the plain run's: first at tick $(all_same pace1 1 base1 1 3 1 $((K - 1)) $((K - 1)); first_other)" all_same pace1 1 base1 1 3 1 $((K - 1)) $((K - 1))
need "the host's half from tick $K on is still the plain run's: first at tick $(none_same pace1 1 base1 1 3 $K $W $((W - K + 1)); first_equal)" none_same pace1 1 base1 1 3 $K $W $((W - K + 1))
for n in pace0 pace-back pace-on; do need "the run $n ended with exit $(code $n): $(last $n)" is "$(code $n)" 0; done
need "taken at tick 601 the new number changed nothing" none_same pace-back 1 pace0 1 3 650 900 6
need "going back to before it, with the image of then, does not bring the old number back: first at tick $(all_same pace-back 2 pace0 1 3 450 600 4; first_other)" all_same pace-back 2 pace0 1 3 450 600 4
# The kept image is taken at tick 601 on this pass too.
need "taken again at tick 601, the new number gives other hashes than the first time: first at tick $(all_same pace-back 2 pace-back 1 3 650 900 6; first_other)" all_same pace-back 2 pace-back 1 3 650 900 6
need "going back to after it does not keep the new number: first at tick $(all_same pace-on 2 pace-on 1 3 750 900 4; first_other)" all_same pace-on 2 pace-on 1 3 750 900 4
verdict definition "the walker's speed, a number the game hands to the engine, changed by a swap so that tick $K is the first with it: the host's half is the plain run's before and never from there on; going back to before it brings the old number back, and going back to after it keeps the new one" "$why"

# ---- a field added ----
run field1 "$A" "$G" ticks=$W every=1 swap=$K:"$out/src/field"
r=$(receipt field1)
FIELD=$(field id "$r")
why=""
need "the host ended with exit $(code field1): $(last field1)" is "$(code field1)" 0
need "the receipt: ${r:-none}" says "$r" "how=carried rows=$ROWS "
need "the rows: $(field rows_before "$r") before, $(field rows_after "$r") after" is "$(field rows_before "$r") $(field rows_after "$r")" "$ROWS $ROWS"
need "the game's own tick: $(field game_tick_before "$r") before, $(field game_tick_after "$r") after" is "$(field game_tick_before "$r") $(field game_tick_after "$r")" "$((K - 1)) $((K - 1))"
need "the host's half changed in the swap: $(field host_before "$r") then $(field host_after "$r")" is "$(field host_before "$r")" "$(field host_after "$r")"
need "the host's half is not the plain run's all the way: first at tick $(all_same field1 1 base1 1 3 1 $W $W; first_other)" all_same field1 1 base1 1 3 1 $W $W
need "a snapshot before tick $K is not the plain run's" all_same field1 1 base1 1 2 1 $((K - 1)) $((K - 1))
need "a snapshot from tick $K on has no new field in it: first at tick $(none_same field1 1 base1 1 2 $K $W $((W - K + 1)); first_equal)" none_same field1 1 base1 1 2 $K $W $((W - K + 1))
verdict field "a field added to the state: carried as text, all $ROWS rows there, and the host's half the plain run's at every one of $W ticks" "$why"

# ---- new code that traps ----
run trap1 "$A" "$G" ticks=$W every=1 swap=$K:"$out/src/trap"
run trap0 "$A" "$G" ticks=300 every=100 swap=101:"$out/src/trap"
run late1 "$A" "$G" ticks=600 every=100 swap=501:"$out/src/late"
r=$(receipt trap1)
why=""
need "the host ended with exit $(code trap1): $(last trap1)" is "$(code trap1)" 0
need "the receipt: ${r:-none}" says "$r" "how=refused stage=Stage.Rehearsal"
need "the receipt does not say that the new code trapped: $r" says "$r" "trapped in the rehearsal"
need "the old image is not the one that runs on" is "$(field id "$(said trap1 done)") $(field generation "$(said trap1 done)")" "$PLAIN 1"
need "the run is not the plain run" cmp -s "$out/trap1.out" "$out/base1.out"
# The same edit at tick 101 is taken: the code traps only past tick 400, so what refused it
# at tick $K was the world as it stood there, not a fresh one.
need "the same edit, swapped at tick 101 where it does not trap, was not taken: $(receipt trap0)" went_live "$(receipt trap0)"
need "the same edit, swapped at tick 101 where it does not trap: the host ended with exit $(code trap0)" is "$(code trap0)" 0
need "new code that traps in the game's second call: the host ended with exit $(code late1): $(last late1)" is "$(code late1)" 0
need "new code that traps in the game's second call: the receipt: $(receipt late1)" says "$(receipt late1)" "trapped in the rehearsal"
verdict trap "new code that traps in the world as it stands at tick $((K - 1)) is refused by its rehearsal on that world's snapshot, and the host runs on as the plain run" "$why"

# ---- a body that is gone, and a game that stops ----
run stale "$A" "$G" ticks=$W every=1 remove=$K:5
run stop "$A" game="$out/src/stop" ticks=1000 remove=301:5
why=""
need "the host ended with exit $(code stale): $(last stale)" is "$(code stale)" 0
need "the body was not removed: $(said stale removed)" says "$(said stale removed)" "tick=$K place=5 "
need "the body was not removed: $(said stale removed)" says "$(said stale removed)" "done=yes"
# Two of the 96 movers pull the body at place 5 of 51; each finds it gone in every tick from K on.
need "the game counted $(field game_lost "$(said stale done)") answers that say gone, not $((2 * (W - K + 1)))" is "$(field game_lost "$(said stale done)")" $((2 * (W - K + 1)))
need "a hash before the body went is not the plain run's" all_same stale 1 base1 1 2 1 $((K - 1)) $((K - 1))
need "the game that stops: the host ended with exit $(code stop), not 4: $(last stop)" is "$(code stop)" 4
need "the game that stops: $(said stop stopped)" is "$(said stop stopped)" "E stopped tick=301 code=7"
verdict stale "a system that names a body that is gone gets the value that says so, tick after tick; a game that answers a stop code ends the step with GameStopped and that code, and no trap" "$why"

# ---- back and forward again ----
RW="ticks=1000 every=50"
run p1000 "$A" "$G" $RW
run rw-plain "$A" "$G" $RW rewind=900:400
run rw-exact "$A" "$G" $RW take=601:"$CONST" rewind=900:400:"$PLAIN"
run rw-now "$A" "$G" $RW take=601:"$CONST" rewind=900:400
run c401 "$A" "$G" $RW take=401:"$CONST"
run rw-field "$A" "$G" $RW take=601:"$FIELD" rewind=900:400
why=""
for n in p1000 rw-plain rw-exact rw-now c401 rw-field; do
    need "the run $n ended with exit $(code $n): $(last $n)" is "$(code $n)" 0
done
need "it did not go back: $(said rw-plain back)" says "$(said rw-plain back)" "from=900 to=400 snapshot=400 "
need "one image: the ticks run again have other hashes, first at tick $(all_same rw-plain 2 rw-plain 1 2 450 900 10; first_other)" all_same rw-plain 2 rw-plain 1 2 450 900 10
need "one image: after going back the run is not the plain run" all_same rw-plain 2 p1000 1 2 450 1000 12
need "the kept image was not taken at tick 601: $(receipt rw-exact)" says "$(receipt rw-exact)" "tick=601 id=$CONST "
need "the swap at tick 601 changed nothing" none_same rw-exact 1 p1000 1 2 650 900 6
need "the older image was not taken before going back: $(said rw-exact back)" says "$(said rw-exact back)" "id=$PLAIN rows=$ROWS game_tick=400"
need "each stretch by its own image: the ticks run again have other hashes, first at tick $(all_same rw-exact 2 rw-exact 1 2 450 900 10; first_other)" all_same rw-exact 2 rw-exact 1 2 450 900 10
need "the image that runs now: the ticks run again are not those of a run on it from tick 401, first at tick $(all_same rw-now 2 c401 1 2 450 1000 12; first_other)" all_same rw-now 2 c401 1 2 450 1000 12
need "the image that runs now: the stretch before the swap was run again as the older image ran it" none_same rw-now 2 rw-now 1 2 450 600 4
need "the older snapshot was not read by the newer image: $(said rw-field back)" says "$(said rw-field back)" "id=$FIELD rows=$ROWS game_tick=400"
need "the older snapshot read by the newer image: the host's half run again is another, first at tick $(all_same rw-field 2 rw-field 1 3 450 900 10; first_other)" all_same rw-field 2 rw-field 1 3 450 900 10
need "the older snapshot read by the newer image: the game's half run again is another" all_same rw-field 2 rw-field 1 4 450 900 10
verdict rewind "back from tick 900 to 400 and forward: by one image, the same hashes; across a swap with each stretch on its kept image, the same hashes; without that, the run of the image that runs now from tick 401; and a snapshot packed before a field was added is read by the image that has the field, $ROWS rows, the same world" "$why"

# ---- an image opened again by its id ----
run kept1 ticks=$W every=1 image="$PLAIN"
run kept2 "$A" "$G" ticks=$W every=1 take=$K:"$CONST"
run kept3 "$A" game="$out/src/same" ticks=100
why=""
need "the three images do not have three ids: $PLAIN $CONST $FIELD" isnt "$PLAIN" "$CONST"
need "the three images do not have three ids: $PLAIN $CONST $FIELD" isnt "$CONST" "$FIELD"
need "the three images do not have three ids: $PLAIN $CONST $FIELD" isnt "$PLAIN" "$FIELD"
for id in "$PLAIN" "$CONST" "$FIELD"; do
    need "no file $id$suffix in the folder of kept images" test -f "$out/kept/$id$suffix"
done
need "opened by its id with no sources named: exit $(code kept1): $(last kept1)" is "$(code kept1)" 0
need "opened by its id, the first image gives other hashes than when it was built" cmp -s "$out/kept1.out" "$out/base1.out"
need "taken by its id at tick $K: exit $(code kept2): $(last kept2)" is "$(code kept2)" 0
need "taken by its id at tick $K, the second image gives other hashes than when it was built and swapped in" cmp -s "$out/kept2.out" "$out/const1.out"
need "the same sources in another folder have another id: $(field id "$(said kept3 built)")" is "$(field id "$(said kept3 built)")" "$PLAIN"
verdict kept "an image opened again by its id gives the same hashes as when it was first built: the first one for $W ticks, the edited one taken at tick $K; the id is of the sources, whatever folder they are in" "$why"

# ---- no memory asked for in the steady game phase ----
run budget "$A" "$G" ticks=3600 budget=2600
why=""
need "the host ended with exit $(code budget) (101 is a budget gone over): $(last budget)" is "$(code budget)" 0
need "the host did not say the budget held: $(said budget budget)" says "$(said budget budget)" "budget held from=2601 to=3600"
need "the run under the budget is not the plain run: first at tick $(all_same budget 1 plain 1 2 100 3600 36; first_other)" all_same budget 1 plain 1 2 100 3600 36
verdict budget "1,000 steady ticks of the game phase, 2,601 to 3,600, allocate nothing: they ran under a budget of no memory, and are the plain run" "$why"

# ---- five edits, from the call to the receipt ----
words=""
k=1
while [ $k -le $EDITS ]; do words="$words swap=${k}01:$out/src/const-$k"; k=$((k + 1)); done
before=$(load)
run time "$A" "$G" ticks=$((EDITS * 100 + 100)) $words
b=""; h=""; s=""; e=""; n=0; short=""
while read -r line; do
    [ -n "$line" ] || continue
    n=$((n + 1))
    b="$b $(field build_us "$line")"; h="$h $(field rehearsal_us "$line")"
    s="$s $(field stall_us "$line")"; e="$e $(field edit_to_live_us "$line")"
    # A compiler that ran in under 150 ms did not run: the image was a kept one, or the clock was read too soon.
    more "$(field build_us "$line")" 150000 || short="$short $(field build_us "$line")"
    more "$(field rehearsal_us "$line")" 0 || short="$short rehearsal:$(field rehearsal_us "$line")"
done <<EOF
$(grep '^E receipt' "$out/time.err")
EOF
set -- $(stats "$e")
median=$(ms "${1:--}"); worst=$(ms "${2:--}")
why=""
need "the host ended with exit $(code time): $(last time)" is "$(code time)" 0
need "$n receipts for $EDITS edits" is "$n" $EDITS
need "not every edit went live: $(grep '^E receipt' "$out/time.err" | grep 'how=refused' | head -1 | cut -c1-300)" is "$(grep '^E receipt' "$out/time.err" | grep -c 'how=refused')" 0
need "a build or a rehearsal that took no time (us):$short" is "$short" ""
line="no pass line on this machine"
chip=$(sysctl -n machdep.cpu.brand_string 2>/dev/null || echo unknown)
if [ "$chip" = "Apple M3" ]; then
    line="the pass line on the M3 is under $LINE_MS ms, not judged in this run"
fi
if [ "$chip" = "Apple M3" ] && [ -n "$judge" ]; then
    line="the pass line on the M3 is under $LINE_MS ms"
    need "the median is $median ms, and the pass line on the M3 is under $LINE_MS ms" test "$median" -lt $LINE_MS
fi
verdict time "$EDITS edits, each built, rehearsed on both halves and taken: from the call to the receipt, median $median ms, worst $worst ms ($line; load average $before before, $(load) after)" "$why"
echo "== the times, in ms, by the host's own clock: median and worst of $EDITS edits ($machine; $blood)"
echo "                         build              rehearsal          load and take      call to receipt"
echo "                        median    worst     median    worst     median    worst     median    worst"
set -- $(stats "$b") $(stats "$h") $(stats "$s") $(stats "$e")
printf '   %-18s %8s %8s   %8s %8s   %8s %8s   %8s %8s\n' "Session.swap" "$(ms "$1")" "$(ms "$2")" "$(ms "$3")" "$(ms "$4")" "$(ms "$5")" "$(ms "$6")" "$(ms "$7")" "$(ms "$8")"
echo "   a tick of the plain run (input, the game phase of $ROWS movers on 51 bodies, physics, the frame): $(field tick_us_mean "$(said plain done)") us mean over 10,000 ticks"
run bench "$A" "$G" ticks=1 bench=200000
echo "   one read of a body's position across the line (image --dev, host --release; 200,000 calls): $(field ns_per_call "$(grep '^E bench round=2' "$out/bench.err")") ns. The host's side of it alone:"
echo "   $(field ns_per_call "$(said bench bench-host)") ns, of which opening the stage's box: $(field ns_per_call "$(said bench bench-box)") ns. The game phase alone, 1,000 times: $(field ns_per_phase "$(said bench bench-phase)") ns."

# ---- nothing left running, nothing left behind ----
left=$(pgrep -f "$out/" | tr '\n' ' ')
removed=""
if [ -z "$keep" ] && { [ -z "$failed" ] || [ -n "$plant" ]; }; then
    clean
    removed=yes
fi
why=""
need "still running: $left" is "$left" ""
if [ -n "$removed" ]; then
    need "the scratch $out is still there" test ! -e "$out"
    stores=$(grep -l "\"physical_path\":\"$out/" "$HOME"/.cache/blood/v1/ws/*/origin 2>/dev/null | wc -l | tr -d ' ')
    need "$stores of Blood's build stores for the scratch are still there" is "$stores" 0
    verdict quiet "nothing of the script is left running; the scratch is outside the checkout and removed, with Blood's build stores for it" "$why"
else
    verdict quiet "nothing of the script is left running (the scratch, outside the checkout, is kept to be read)" "$why"
fi

python3 "$here/plant.py" --restore > /dev/null 2>&1
# With the fault out again, what the faulty run may have left is removed.
[ -n "$removed" ] && clean
if [ -n "$plant" ]; then
    if [ "$failed" = " $expect" ]; then
        echo "== the planted fault '$plant' turned '$expect' red, and no other case"
    else
        echo "== the planted fault '$plant' should have turned exactly '$expect' red; red were:${failed:- none}"
    fi
fi
if [ -z "$failed" ]; then
    echo "GREEN: every case held"
    exit 0
fi
[ -n "$removed" ] || echo "   the scratch is kept to be read: pkg/play/tools/try.sh --clean removes it"
echo "RED: did not hold:$failed"
exit 1
