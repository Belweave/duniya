#!/bin/sh
# The hot swap, shown end to end on this machine: pkg/live builds the game/ image, the stand-in
# host (pkg/live/program/src/standin.blood) runs it, and every case below is a run of that host.
#
#   try.sh               every case, then the times. Ends `GREEN: every case held` (exit 0)
#                        or `RED: ...` (exit 1). Times are numbers, not checks.
#   try.sh --plant NAME  the same with one fault planted in the source (the table is in
#                        plant.py; `plant.py --apply x` lists the names). The case named for
#                        the fault must be RED and no other. The timing sessions are left
#                        out: no planted fault can turn them red. The source is put back.
#   try.sh --keep        do not remove the scratch at the end
#   try.sh --clean       remove the scratch and the build stores Blood keeps for it under ~/.cache
#
# What a run is: `standin` with words (see the top of standin.blood). It prints the hash of
# both halves of the state after every tick, and one `E receipt` line per edit. A case
# compares those with a run that was never edited.
#
# The edits are folders: copies of game/src (or pkg/api/src) with one line changed by this
# script, under the scratch. Nothing in game/ or pkg/ is edited, except by --plant.
# Scratch: a folder of this checkout's own under the system's temporary folder (printed on
# the first line), and Blood's store for the image's package under ~/.cache/blood/v1/ws. It
# is outside the checkout on purpose: Blood loads every .blood file under a member's folder
# as that member's source, so copies kept under pkg/live would break `blood check pkg`.
# Both are removed at the end unless a case was RED (then they are kept to be read; --clean
# removes them). No sound, no window. The longest run is a paced session of under 20 seconds;
# the whole script takes about a minute.
set -u
here=$(cd "$(dirname "$0")" && pwd)
PATH=$HOME/.blood/bin:$PATH
export PATH
root=$(cd "$here/../../.." && pwd)
tmp=$(cd "${TMPDIR:-/tmp}" && pwd -P)
out=$tmp/duniya-live-$(printf '%s' "$root" | cksum | cut -d' ' -f1)
T=120
TICKS=240
ROWS=96
EDITS=5

clean() {
    python3 "$here/plant.py" --restore > /dev/null 2>&1
    for o in "$HOME"/.cache/blood/v1/ws/*/origin; do
        [ -f "$o" ] && grep -q "\"physical_path\":\"$out/" "$o" && rm -rf "$(dirname "$o")"
    done
    rm -rf "$out"
    rmdir "$root/pkg/live/out" 2>/dev/null
    return 0
}

plant=
keep=
case "${1:-}" in
    --plant) plant=${2:-}; [ -n "$plant" ] || { echo "usage: try.sh --plant NAME"; exit 2; } ;;
    --keep) keep=1 ;;
    --clean) clean; echo "cleaned: $out and its build stores"; exit 0 ;;
    "") ;;
    *) echo "usage: try.sh [--plant NAME | --keep | --clean]"; exit 2 ;;
esac

hostpid=
leave() {
    [ -n "$hostpid" ] && kill "$hostpid" 2>/dev/null
    python3 "$here/plant.py" --restore > /dev/null 2>&1
    rmdir "$root/pkg/live/out" 2>/dev/null
}
trap leave EXIT
trap 'exit 130' INT TERM

nap() { perl -e 'select(undef, undef, undef, $ARGV[0])' "$1"; }
# HANG_S ends a host that hangs. It is no speed limit: the paced session alone lasts 18 s, and 20 ended a sound one on a loaded Linux machine.
HANG_S=90
# limit SECONDS CMD...: the command, ended by the system if it runs longer
limit() { perl -e 'alarm shift; exec @ARGV or exit 127' "$@"; }
# stats "a b c" -> "median worst"
stats() { printf '%s\n' $1 | sort -n | awk '{ v[NR] = $1 } END { if (NR == 0) print "- -"; else print v[int((NR + 1) / 2)], v[NR] }'; }
# field KEY LINE -> the value of KEY=value in an event line
field() { printf '%s\n' "$2" | tr ' ' '\n' | sed -n "s/^$1=//p" | head -1; }
ms() { awk -v u="$1" 'BEGIN { if (u == "-") print "-"; else printf "%.1f", u / 1000 }'; }

failed=""
# verdict KEY "what is claimed" "what was found instead, empty if it held"
verdict() {
    if [ -z "$3" ]; then echo "$1: $2: yes"; else echo "$1: $2: NO   <-- $3"; failed="$failed $1"; fi
}
# need "what was found instead" CMD...: keeps the first thing that did not hold in $why
why=""
need() { found=$1; shift; if [ -z "$why" ] && ! "$@"; then why=$found; fi; }
is() { [ "$1" = "$2" ]; }
says() { case "$1" in *"$2"*) return 0 ;; *) return 1 ;; esac; }

# ---- the hashes of a run: `T tick whole game host` ------------------------------------------
# ticks LOG FROM TO -> "tick whole" for FROM <= tick < TO, the first time each tick was run
ticks() { awk -v a="$2" -v b="$3" '/^E back/ { exit } $1 == "T" && $2 >= a && $2 < b { print $2, $3 }' "$1"; }
# again LOG FROM TO -> the same for the ticks run after going back to a snapshot
again() { awk -v a="$2" -v b="$3" '/^E back/ { p = 1; next } p && $1 == "T" && $2 >= a && $2 < b { print $2, $3 }' "$1"; }
count() { wc -l < "$1" | tr -d ' '; }
# as_base NAME FROM TO: every tick of the range is there and has the hash of the unedited run
as_base() {
    ticks "$out/$1.log" "$2" "$3" > "$out/.l"; ticks "$out/base.log" "$2" "$3" > "$out/.r"
    [ "$(count "$out/.l")" = "$(($3 - $2))" ] && cmp -s "$out/.l" "$out/.r"
}
# not_base NAME FROM TO: every tick of the range is there and has another hash
not_base() {
    ticks "$out/$1.log" "$2" "$3" > "$out/.l"; ticks "$out/base.log" "$2" "$3" > "$out/.r"
    [ "$(count "$out/.l")" = "$(($3 - $2))" ] && [ "$(paste -d' ' "$out/.l" "$out/.r" | awk '$2 == $4' | wc -l | tr -d ' ')" = 0 ]
}
receipt() { grep '^E receipt' "$out/$1.log" | head -1; }
code() { cat "$out/$1.code" 2>/dev/null; }

# run NAME WORDS...: one run of the host, to NAME.log and NAME.code in the scratch
run() {
    name=$1; shift
    limit $HANG_S "$out/standin" api="$root/pkg/api/src" game="$root/game/src" scratch="$out/scratch" toolchain="$tc" ticks=$TICKS "$@" > "$out/$name.log" 2>&1
    echo $? > "$out/$name.code"
}

# variant NAME FROM FILE PERL...: a copy of the folder FROM with FILE changed by each expression
variant() {
    vname=$1; vfrom=$2; vfile=$3; shift 3
    mkdir -p "$out/src/$vname"
    for f in "$vfrom"/*.blood; do
        case "$f" in *_tests.blood) ;; *) cp "$f" "$out/src/$vname/" ;; esac
    done
    for e in "$@"; do
        cp "$out/src/$vname/$vfile" "$out/.before"
        perl -pi -e "$e" "$out/src/$vname/$vfile"
        if cmp -s "$out/.before" "$out/src/$vname/$vfile"; then
            echo "RED: the edit '$vname' could not be made: $vfile no longer has the line it changes ($e)"
            exit 1
        fi
    done
}

# ---- set up -------------------------------------------------------------------------------
clean
mkdir -p "$out"
tc=$(sed -n 's/.*toolchain: "\(.*\)".*/\1/p' "$root/workspace.blood" | head -1)
case $(uname -s) in
    Darwin) machine="$(sysctl -n hw.model 2>/dev/null), $(sysctl -n machdep.cpu.brand_string 2>/dev/null), $(uname -sr)" ;;
    *) machine="$(hostname -s 2>/dev/null || hostname), $(sed -n 's/^model name[^:]*: *//p' /proc/cpuinfo 2>/dev/null | head -1), $(uname -sr)" ;;
esac
echo "== pkg/live/tools/try.sh on $machine; $(blood -V 2>/dev/null | head -1), workspace pin $tc; scratch $out"

expect=
if [ -n "$plant" ]; then
    planted=$(python3 "$here/plant.py" --apply "$plant") || { echo "$planted"; exit 2; }
    expect=$(printf '%s' "$planted" | cut -f1)
    echo "== PLANTED FAULT $plant: $(printf '%s' "$planted" | cut -f2). The case '$expect' must be RED below, and no other."
fi

echo "== build: the stand-in host, once, with optimisation"
t0=$(perl -MTime::HiRes=time -e 'printf "%d\n", time * 1000')
(cd "$root" && blood build live.standin.main --release --export-rt -o "$out/standin") > "$out/standin.build.log" 2>&1 || {
    echo "RED: the stand-in host did not build"; sed -n 1,12p "$out/standin.build.log"; exit 1; }
t1=$(perl -MTime::HiRes=time -e 'printf "%d\n", time * 1000')
echo "   built in $((t1 - t0)) ms"

G=$root/game/src
variant const   "$G" game.blood 's/^pub const PUSH: f32 = 2\.0$/pub const PUSH: f32 = 3.5/'
variant field   "$G" game.blood 's/^    rng: u64 = 0,$/    rng: u64 = 0,\n    wind: f32 = 0.25,/'
variant column  "$G" game.blood 's/^    pushes: u64,$/    pushes: u64,\n    mood: u8 = 0,/'
variant mended  "$G" game.blood 's/^    pushes: u64,$/    pushes: u64,\n    mood: u8 = 0,/' \
    's/fn mend\(mut g: State\) \{\}/fn mend(mut g: State) { api.fill<u8>(mut g.movers.mood, g.movers.id.len(), 0) }/'
variant name    "$G" door.blood 's/api\.system_or_stop<State>\(mut t, "drift"\)/api.system_or_stop<State>(mut t, "glide")/'
variant broken  "$G" game.blood 's/let pull = PUSH \* /let pull = PUSHH * /'
variant trap    "$G" game.blood 's/^    let n = g\.movers\.len\(\)$/    let n = g.movers.len()\n    if g.tick > 0 { let _ = g.movers.gain[n] }/'
variant other-api "$root/pkg/api/src" world.blood 's/^    fn mass\(body: u64\) -> Mass$/    fn mass(body: u64) -> Mass\n    \/\/\/ How fast it turns.\n    fn spin(body: u64) -> Reading/'
k=1
while [ $k -le $EDITS ]; do
    # Each timed session has edits of its own. With the same five in both, the second
    # session's compiler found every image in Blood's store and "built" in 20 ms.
    variant "const-built-$k" "$G" game.blood "s/^pub const PUSH: f32 = 2\\.0\$/pub const PUSH: f32 = 2.${k}1/"
    variant "const-rehearsed-$k" "$G" game.blood "s/^pub const PUSH: f32 = 2\\.0\$/pub const PUSH: f32 = 2.${k}2/"
    k=$((k + 1))
done

echo "== the cases: $TICKS ticks each, the edit before tick $T; a rehearsal of 30 ticks unless said"
run base
[ "$(code base)" = 0 ] && [ "$(ticks "$out/base.log" 0 $TICKS | wc -l | tr -d ' ')" = "$TICKS" ] || {
    echo "RED: the run that is never edited did not run its $TICKS ticks (exit $(code base))"; sed -n 1,12p "$out/base.log"; exit 1; }
start=$(grep '^E start' "$out/base.log")
echo "   the first image: built in $(ms "$(field build_us "$start")") ms, loaded and started in $(ms "$(field load_us "$start")") ms"

# ---- the line between host and image ----
run wire ticks=0 wire=1
w=$(grep '^E wire' "$out/wire.log")
why=""
need "the host said: ${w:-nothing} (exit $(code wire))" says "$w" "answer="
need "the answer was $(field answer "$w"), the host's own half says $(field expected "$w")" is "$(field answer "$w")" "$(field expected "$w")"
need "the push did not arrive as it was made" is "$(field pushed "$w")" yes
verdict wire "one push and one read through the generated shapes arrive as they were made" "$why"

run bench ticks=0 bench=200000
bench=$(grep '^E bench round=2' "$out/bench.log")
bench_host=$(grep '^E bench-host' "$out/bench.log")
bench_box=$(grep '^E bench-box ' "$out/bench.log")

# ---- a changed constant ----
run const edit=$T:"$out/src/const"
r=$(receipt const)
why=""
need "the host ended with exit $(code const)" is "$(code const)" 0
need "the receipt: ${r:-none}" is "$(field how "$r")" kept
need "the new code was live at tick $(field tick "$r"), not $T" is "$(field tick "$r")" $T
need "the state is in another box" is "$(field same_box "$r")" yes
need "the game's half changed in the swap: $(field game_before "$r") then $(field game_after "$r")" is "$(field game_before "$r")" "$(field game_after "$r")"
need "the host's half changed in the swap" is "$(field host_before "$r")" "$(field host_after "$r")"
need "a hash before tick $T is not the unedited run's" as_base const 0 $T
need "a hash from tick $T on is still the unedited run's" not_base const $T $TICKS
verdict constant "a changed constant is live at tick $T with the state kept in its box: every hash before equal, every hash from there on different" "$why"

# ---- a field added ----
run field edit=$T:"$out/src/field"
r=$(receipt field)
why=""
need "the host ended with exit $(code field)" is "$(code field)" 0
need "the receipt: ${r:-none}" is "$(field how "$r")" carried
need "$(field rows "$r") rows arrived, not $ROWS" is "$(field rows "$r")" $ROWS
need "the host's half changed in the swap" is "$(field host_before "$r")" "$(field host_after "$r")"
need "the run did not go on as the unedited one" as_base field 0 $TICKS
verdict field "a field added: the state is carried as text with all $ROWS rows, the host's half untouched, and the run goes on as before" "$why"

# ---- a column added to the table ----
run column edit=$T:"$out/src/column" rehearse=0
run column-rehearsed edit=$T:"$out/src/column"
why=""
for n in column column-rehearsed; do
    r=$(receipt $n)
    need "$n: the host ended with exit $(code $n)" is "$(code $n)" 0
    need "$n: the receipt: ${r:-none}" is "$(field how "$r")" refused
    need "$n: the reason is not the row count: $r" says "$r" "lost rows: $ROWS before"
    need "$n: the old image did not run on as before" as_base $n 0 $TICKS
done
need "the swap itself did not count: $(receipt column)" says "$(receipt column)" "stage=Stage.Carry"
verdict column "a column added without its mending step is caught by the row count, by the swap and by the rehearsal; the old image runs on" "$why"

run mended edit=$T:"$out/src/mended"
r=$(receipt mended)
why=""
need "the host ended with exit $(code mended)" is "$(code mended)" 0
need "the receipt: ${r:-none}" is "$(field how "$r")" carried
need "$(field rows "$r") rows arrived, not $ROWS" is "$(field rows "$r")" $ROWS
need "the run did not go on as the unedited one" as_base mended 0 $TICKS
verdict mended "the same column with its mending step is carried with all $ROWS rows" "$why"

# ---- a name removed from the table ----
run name edit=$T:"$out/src/name" rehearse=0
run name-rehearsed edit=$T:"$out/src/name"
why=""
for n in name name-rehearsed; do
    r=$(receipt $n)
    need "$n: the host ended with exit $(code $n)" is "$(code $n)" 0
    need "$n: the receipt: ${r:-none}" is "$(field how "$r")" refused
    need "$n: the reason does not name the entry: $r" says "$r" "no entry named 'drift'"
    need "$n: the old image did not run on as before" as_base $n 0 $TICKS
done
need "the swap itself did not look the names up: $(receipt name)" says "$(receipt name)" "stage=Stage.Names"
verdict name "a system's name removed from the table refuses the swap by that name; the old image runs on" "$why"

# ---- a build that fails ----
run broken edit=$T:"$out/src/broken"
r=$(receipt broken)
why=""
need "the host ended with exit $(code broken)" is "$(code broken)" 0
need "the receipt: ${r:-none}" says "$r" "how=refused stage=Stage.Build"
need "the compiler's message is not in the receipt: $r" says "$r" "PUSHH"
need "the old image did not run on as before" as_base broken 0 $TICKS
verdict build "a build that fails leaves the old image running and returns the compiler's message" "$why"

# ---- new code that traps ----
run trap edit=$T:"$out/src/trap"
r=$(receipt trap)
why=""
need "the host ended with exit $(code trap)$(grep -q "^T $T " "$out/trap.log" || echo ", and ran no tick $T")" is "$(code trap)" 0
need "the receipt: ${r:-none}" says "$r" "how=refused stage=Stage.Rehearsal"
need "the reason does not name the trap: $r" says "$r" "trapped in the rehearsal (exit 101)"
need "the old image did not run on as before" as_base trap 0 $TICKS
verdict trap "new code that traps is refused by the rehearsal; the host lives and the old image runs on" "$why"

run trap-unrehearsed edit=$T:"$out/src/trap" rehearse=0
why=""
need "the host ended with exit $(code trap-unrehearsed), not 101" is "$(code trap-unrehearsed)" 101
ticks "$out/trap-unrehearsed.log" 0 $TICKS > "$out/.l"
ran=$(count "$out/.l")
ticks "$out/base.log" 0 "$ran" > "$out/.r"
need "it ran no tick at all" [ "$ran" -gt 0 ]
need "it ran $ran ticks: one or more after the trap" [ "$ran" -le $T ]
need "a tick before the trap is not the unedited run's" cmp -s "$out/.l" "$out/.r"
need "it did not say it trapped" grep -q '^blood trap: bounds_check' "$out/trap-unrehearsed.log"
verdict unrehearsed "shown once: with the rehearsal switched off (rehearse=0) the same trap ends the host on its first tick of new code (exit 101)" "$why"

# ---- an image built against another definition of a service ----
run definition edit=$T:"$out/src/const","$out/src/other-api" rehearse=0
r=$(receipt definition)
why=""
need "the host ended with exit $(code definition)" is "$(code definition)" 0
need "the receipt: ${r:-none}" says "$r" "how=refused stage=Stage.Door"
need "the reason does not name the service: $r" says "$r" "another definition of api.World"
need "the old image did not run on as before" as_base definition 0 $TICKS
verdict definition "an image built against another definition of api.World is refused at the door, by name; the old image runs on" "$why"

# ---- both halves of the state, snapshotted and restored together ----
run rewind rewind=60:60
why=""
need "the host ended with exit $(code rewind)" is "$(code rewind)" 0
need "no snapshot was taken at tick 60" says "$(grep '^E snap' "$out/rewind.log")" "tick=60"
need "it did not go back from tick 120 to tick 60" says "$(grep '^E back' "$out/rewind.log")" "from=120 to=60"
ticks "$out/rewind.log" 60 120 > "$out/.first"; again "$out/rewind.log" 60 120 > "$out/.second"
need "ticks 60 to 119 were not run twice" is "$(count "$out/.first") $(count "$out/.second")" "60 60"
need "the ticks run again have other hashes: first at tick $(paste -d' ' "$out/.first" "$out/.second" | awk '$2 != $4 { print $1; exit }')" cmp -s "$out/.first" "$out/.second"
again "$out/rewind.log" 60 $TICKS > "$out/.l"; ticks "$out/base.log" 60 $TICKS > "$out/.r"
need "after going back the run is not the unedited one" cmp -s "$out/.l" "$out/.r"
verdict snapshot "both halves snapshotted at tick 60 and restored together at tick 120 repeat the run, hash for hash" "$why"

# ---- five edits in a row in one session, at 60 ticks a second ----
# session NAME REHEARSE: a paced host, an edit every time the one before is live
session() {
    sname=$1
    watch=$out/watch-$sname
    mkdir -p "$watch"
    limit $HANG_S "$out/standin" api="$root/pkg/api/src" game="$G" scratch="$out/scratch" toolchain="$tc" ticks=1080 pace=1 watch="$watch" rehearse=$2 > "$out/$sname.log" 2>&1 &
    hostpid=$!
    tries=0
    until grep -q '^E start' "$out/$sname.log" || [ $tries -ge 160 ]; do nap 0.05; tries=$((tries + 1)); done
    k=1
    while [ $k -le $EDITS ]; do
        nap 0.25
        printf '%s\n' "$out/src/const-$sname-$k" > "$watch/.edit" && mv "$watch/.edit" "$watch/edit-$k"
        tries=0
        # Until that edit has its receipt, or the host has ended (it runs 18 seconds at most).
        until [ "$(grep -c '^E receipt' "$out/$sname.log")" -ge $k ] || ! kill -0 "$hostpid" 2>/dev/null; do nap 0.05; done
        k=$((k + 1))
    done
    : > "$watch/stop"
    wait $hostpid
    echo $? > "$out/$sname.code"
    hostpid=
}
# row LABEL NAME -> one line of the table of times
row() {
    b=""; h=""; s=""; e=""
    while read -r line; do
        b="$b $(field build_us "$line")"; h="$h $(field rehearsal_us "$line")"
        s="$s $(field stall_us "$line")"; e="$e $(field edit_to_live_us "$line")"
    done <<EOF
$(grep '^E receipt' "$out/$2.log")
EOF
    set -- "$1" $(stats "$b") $(stats "$h") $(stats "$s") $(stats "$e")
    printf '   %-18s %8s %8s   %8s %8s   %8s %8s   %8s %8s\n' "$1" "$(ms "$2")" "$(ms "$3")" "$(ms "$4")" "$(ms "$5")" "$(ms "$6")" "$(ms "$7")" "$(ms "$8")" "$(ms "$9")"
}
# went_live NAME: every edit of the session was taken, one generation each, the state kept
went_live() {
    why=""
    need "the host ended with exit $(code $1)" is "$(code $1)" 0
    need "$(grep -c '^E receipt' "$out/$1.log") receipts for $EDITS edits" is "$(grep -c '^E receipt' "$out/$1.log")" $EDITS
    need "not every edit was taken with the state kept: $(grep '^E receipt' "$out/$1.log" | grep -v 'how=kept' | head -1)" is "$(grep '^E receipt' "$out/$1.log" | grep -c 'how=kept')" $EDITS
    need "the last image is generation $(field generation "$(grep '^E receipt' "$out/$1.log" | tail -1)")" is "$(field generation "$(grep '^E receipt' "$out/$1.log" | tail -1)")" $((EDITS + 1))
}
if [ -z "$plant" ]; then
    session built 0
    went_live built
    verdict five-built "$EDITS edits in a row in one paced session all went live, each image taken as built" "$why"
    session rehearsed 30
    went_live rehearsed
    need "an image was taken without a rehearsal" is "$(grep '^E receipt' "$out/rehearsed.log" | grep -c 'rehearsal_us=0 ')" 0
    verdict five-rehearsed "$EDITS edits in a row in one paced session all went live, each after its rehearsal" "$why"
    echo "== the times, in ms, by the host's own clock: median and worst of $EDITS edits ($machine; Blood $tc; the machine was not quiet)"
    echo "                         build              rehearsal          stall              edit to live"
    echo "                        median    worst     median    worst     median    worst     median    worst"
    row "as built" built
    row "after a rehearsal" rehearsed
    echo "   one call across the line (image --dev, host --release; $(field calls "$bench") calls): $(field ns_per_call "$bench") ns. The host's side of it alone:"
    echo "   $(field ns_per_call "$bench_host") ns, of which one access to its half in its std.hot box: $(field ns_per_call "$bench_box") ns."
    echo "   build: the compiler from start to end. stall: the tick loop stood still, from the tick boundary"
    echo "   that took the image to the end of the first tick on it. edit to live: from the edit's file time"
    echo "   to that same moment. A tick is 16.7 ms. Late ticks: $(field late_ticks "$(grep '^E done' "$out/built.log")") of $(field ticks "$(grep '^E done' "$out/built.log")") as built, $(field late_ticks "$(grep '^E done' "$out/rehearsed.log")") of $(field ticks "$(grep '^E done' "$out/rehearsed.log")") after a rehearsal."
else
    echo "   (the two timing sessions are left out with a planted fault)"
fi

# ---- nothing left running ----
left=$(pgrep -f "$out/" | tr '\n' ' ')
verdict quiet "no process of this script is left running" "${left:+still running: $left}"

python3 "$here/plant.py" --restore > /dev/null 2>&1
if [ -n "$plant" ]; then
    if [ "$failed" = " $expect" ]; then
        echo "== the planted fault '$plant' turned '$expect' red, and no other case"
    else
        echo "== the planted fault '$plant' should have turned exactly '$expect' red; red were:${failed:- none}"
    fi
fi
if [ -z "$failed" ]; then
    [ -z "$keep" ] && clean
    echo "GREEN: every case held"
    exit 0
fi
if [ -n "$plant" ] && [ -z "$keep" ]; then clean; else echo "   the scratch is kept to be read: pkg/live/tools/try.sh --clean removes it"; fi
echo "RED: did not hold:$failed"
exit 1
