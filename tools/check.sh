#!/bin/sh
# The gate: what must hold before a change goes in. The same on every machine. Independent steps run side by side (`tools/gate`), and it stops at the first that does not hold.
# A step enters only after a planted fault has shown that it can fail; the fault is named beside the step.
#
#   tools/check.sh --quick      while working: the source rules, types, and the tests a change can have broken (tools/affected.py). Ends QUICK, never GREEN.
#   tools/check.sh              before a merge, on one machine. Tests whose code and everything under it is as it was are answered from Blood's cache.
#   tools/check.sh --full       before a release, on a quiet machine: every step, every test anew, and the times are judged.
#   tools/check.sh --plants     the gate, then every package's planted faults (pkg/*/tools/plant.py): when a package's checks change.
#   tools/check.sh --only NAME  one step by its name (`run_one` below has them all). Ends ONLY: it is not the gate.
#
# What a level leaves out it names, as "left out:", and the last line names any step that printed NOT RUN.
cd "$(dirname "$0")/.." || exit 1
# A test's time limit is there to end a hang, not to judge a speed. Blood's own 30 s ended two sound tests at a load of 47
# (6 and 21 s alone, 27 December 2026). Seen to work: with 2000 here the slow tests end as `timeout` and the step is RED.
# 180 s ended one that draws sixty large frames where the processor is the chip, beside another gate (80 to 135 s alone, 29 December 2026).
export BLOOD_TEST_TIMEOUT_MS=420000
# A shell that is not a login shell (ssh HOST command) may not have blood on its path.
command -v blood >/dev/null 2>&1 || PATH="$HOME/.blood/bin:$PATH"
export PATH
# Blood refuses a checkout that pins an older Blood than the machine's default unless it is named. Whoever has set it keeps the last word.
[ -n "${BLOOD_TOOLCHAIN:-}" ] || BLOOD_TOOLCHAIN=$(sed -n 's/^ *toolchain: *"\([0-9.]*\)".*/\1/p' workspace.blood)
export BLOOD_TOOLCHAIN
plants=0
only=""
run_step=""
level=merge
case "${1:-}" in
    --quick) level=quick ;;
    --full) level=full ;;
    --plants) plants=1 ;;
    --only) only="${2:?--only needs a step name}" ;;
    --run-step)
        [ "${DUNIYA_GATE_CHILD:-}" = 1 ] || { echo "RED: do not know $1"; exit 2; }
        run_step="${2:?--run-step needs a step name}"
        [ -z "${3:-}" ] || level="$3"
        ;;
    "") ;;
    *) echo "RED: do not know $1"; exit 2 ;;
esac
# More than one word was taken before, and all but the first left out without a sound.
if [ -n "$run_step" ]; then [ $# -le 3 ]; elif [ -n "$only" ]; then [ $# -le 2 ]; else [ $# -le 1 ]; fi || { echo "RED: one of --quick, --full, --plants or --only NAME, and here are: $*"; exit 2; }
# Heavy work takes turns on a machine: five gates at once brought a laptop to a load of 158 on 27 December 2026.
# A parallel gate (merge or --full) counts as two places on the machine; --quick and --only take one.
if [ -z "$run_step" ]; then
    turn_places=2
    [ -z "$only" ] && [ "$level" != quick ] || turn_places=1
    [ -n "${DUNIYA_TURN:-}" ] || ! command -v python3 >/dev/null 2>&1 || DUNIYA_TURN_PLACES="$turn_places" exec tools/turn.py tools/check.sh "$@"
    # Another job may be taking a time on this machine and have asked for quiet: hold, for some minutes at most.
    [ -n "${DUNIYA_QUIET_MINE:-}" ] || tools/quiet.sh wait
fi
unset DUNIYA_JUDGE_TIMES
[ "$level" != full ] || export DUNIYA_JUDGE_TIMES=1 BLOOD_NO_VERDICT_CACHE=1
# What is checked and tested: the engine, the tools in Blood, and the examples if there are any.
CODE="pkg tools/gate"
[ -z "$(ls examples/*/package.blood 2>/dev/null)" ] || CODE="$CODE examples"

# A world larger than its room on the chip (pkg/stream): two kilometres made from a number, driven through at 160 km/h against a disk that takes its time. Nothing may come late, no picture from the eye may have a hole, and
# the budget is held in every step. Some seconds, once the tool is built. Planted fault: `bytes: 8_000_000.0` of `SLOW` in pkg/stream/src/disk.blood made `200_000.0`: RED, with each late place by name.
late() {
    blood build --release stream.tool.main -o bin/streamtool >/dev/null || return 1
    t=$(mktemp -d) || return 1
    bin/streamtool world 7 2 "$t/w" && bin/streamtool course "$t/w.pages" "$t/w.way" "$t/out" kmh=160 disk=slow chip=24 eyes=60 nomaps truth >"$t/said" 2>&1
    code=$?
    tail -6 "$t/said"
    rm -rf "$t"
    return "$code"
}

# What the level leaves out is said, so that a short run is never read as a long one.
left_out() { echo "left out: $1 ($2)"; }

# `needs` shows every service, but std.perf reads the clock and names none.
# Planted fault: a line `let t = std.perf.now_ns()` in pkg/core/src/core.blood.
no_hidden_clock() {
    # How much memory a process has is no time: a test may ask for that.
    if grep -rnF "std.perf" pkg --include='*.blood' | grep -vF "std.perf.rss_bytes"; then
        echo "std.perf is a clock the checker cannot see"; return 1
    fi
    echo "ok: no hidden clock"
}

# The game image joined to the real world (pkg/play): the tape with the image as the game half, the same
# hashes as the other machines, a swap at a tick, a refusal, a rewind across a swap, the kept image, no
# allocation in the game phase. Planted fault: `pkg/play/tools/try.sh --plant chance`: the case `cross` RED.
# The swap's pass line is a benchmark: judged by --full and not before a merge. A loaded Mac failed it on 27 December 2026 on
# `main` and on a sound branch alike. Planted fault for the judging: LINE_MS=1 in try.sh, with --full: RED at `time`.
# drive.sh has a line of its own, under the same switch (its 1000 made a 1: RED with DUNIYA_JUDGE_TIMES=1, GREEN without).
play() {
    judge=""; [ -z "${DUNIYA_JUDGE_TIMES:-}" ] || judge=--judge-time
    out=$(pkg/play/tools/try.sh $judge 2>&1); last=$(echo "$out" | tail -1)
    echo "$out" | grep -E '^(time:|   Session.swap )' | cut -c1-200
    echo "$last"
    case "$last" in "GREEN: every case held") ;; *) echo "$out" | grep -E ': NO' | head -20; return 1 ;; esac
    # A machine's own file is committed; a run that changed it computed other bits than last time.
    git diff --quiet -- pkg/play/out || { echo "this run changed pkg/play/out: other bits than the committed ones"; return 1; }
}

# What an agent sees (pkg/sense): six views of a test room, each a picture and a report counted from its
# dots; what hides what; the chip against rays on the CPU. `held` is a hash of what must be the same on
# every chip, and is the same on Metal (M3, M4) and llvmpipe. Planted fault: `try.sh --plant wall-gone`:
# RED by coin-hidden-by-wall, and another `held`.
SENSE_HELD="b3:1f659396652c8636"
sense() {
    out=$(pkg/sense/tools/try.sh 2>&1 | tail -1)
    echo "$out" | cut -d'|' -f1,2
    case "$out" in "try GREEN "*" held=$SENSE_HELD "*) ;; *) echo "$out"; echo "wanted: try GREEN and held=$SENSE_HELD"; return 1 ;; esac
}

# The 10,000-tick gym tape through the built program (two daemons, a rewind), against every machine's
# committed hashes in pkg/cli/out. Planted fault: one hash changed in a copy named hashes-planted.txt.
same_world() {
    out=$(DUNIYA_BIN="$(pwd)/bin/duniya" pkg/cli/tools/same.sh 2>&1)
    echo "$out" | tail -4
    echo "$out" | tail -1 | grep -q '^GREEN: ' || return 1
    # A machine's own file is committed; a run that changed it computed other bits than last time.
    git diff --quiet -- pkg/cli/out || { echo "this run's hashes differ from this machine's committed file"; return 1; }
}

# Whole games, by the inputs that once brought them to their ends. The recorded ticks and the last
# must have the same hashes on every machine. A broken game is
# named with the tick. A hash that was meant to change is written down with its reason (tools/games.py --record), never by itself.
# Planted faults: tools/games_test.py.
games() { DUNIYA_BIN="$(pwd)/bin/duniya" python3 -B tools/games.py; }

# Read the counts, not the exit code: a run with tests refused or skipped is a failure.
# Planted faults: a failing assert; and CC=/nonexistent, which makes every test "refused".
# With --quick only the packages a change can have broken are tested. Only --full asks Blood to leave its cache aside.
# Each package is a command of its own, three at a time: Blood answers what did not change from its cache then, and of all packages in one command
# it answers nothing, for one that links something native switches the cache off for all. A package with no test in it is left out by its count of none.
# Planted fault for the cache: gravity changed in pkg/phys after a green run: RED in the tests of sim and stage.
# These work their processor hard, and are over sooner optimised (assert, bounds and overflow bite there too: shown on 30 December 2026). The longest begin first.
HEAVY="pkg/gfx pkg/stage pkg/sim pkg/shelf"
LONG="pkg/daemon pkg/mind pkg/net pkg/cli pkg/nav pkg/fbx pkg/phys pkg/props"
tests() {
    what="$CODE"
    if [ "$level" = quick ]; then
        what=$(python3 tools/affected.py) || return 1
        [ "$what" != ALL ] || what="$CODE"
        [ -n "$what" ] || { echo "no package is touched since origin/main: no test to run"; return 0; }
    fi
    all=""
    for w in $what; do
        if [ -f "$w/package.blood" ]; then all="$all $w"; else for d in "$w"/*/package.blood; do [ ! -f "$d" ] || all="$all ${d%/package.blood}"; done; fi
    done
    some=""; none=""
    for w in $HEAVY $LONG $all; do
        case " $all " in *" $w "*) ;; *) continue ;; esac
        case " $some " in *" $w "*) continue ;; esac
        if grep -rqE --include='*.blood' '^ *test "' "$w"; then some="$some $w"; else none="$none $w"; fi
    done
    [ -n "$some" ] || { echo "no test in: $none"; return 0; }
    notes=$(mktemp -d) || return 1
    # shellcheck disable=SC2086  # a list of folders
    printf '%s\n' $some | HEAVY="$HEAVY" SAID="$notes" xargs -P "${DUNIYA_TEST_JOBS:-3}" -I{} sh -c '
        how=""; case " $HEAVY " in *" $1 "*) how=--release ;; esac
        blood test $how "$1" > "$SAID/$(echo "$1" | tr / _)" 2>&1; echo $? > "$SAID/$(echo "$1" | tr / _).code"' _ {}
    bad=0; ran=0; kept=0
    for w in $some; do tested "$w" "$notes/$(echo "$w" | tr / _)" || bad=1; done
    rm -rf "$notes"
    echo "tests: executed=$ran cached=$kept in $(echo $some | wc -w | tr -d ' ') packages; no test in:${none:- none}"
    [ "$level" != full ] || [ "$kept" = 0 ] || { echo "tests were answered from the cache"; return 1; }
    [ $((ran + kept)) -gt 0 ] || { echo "no test was executed"; return 1; }
    return "$bad"
}
tested() {
    line=$(grep -E 'executed=[0-9]+ ' "$2" | tail -1); code=$(cat "$2.code" 2>/dev/null || echo none)
    num() { echo "$line" | sed -n "s/.*$1=\([0-9][0-9]*\).*/\1/p"; }
    cached=$(num cached); cached=${cached:-0}; executed=$(num executed); executed=${executed:-0}
    ran=$((ran + executed)); kept=$((kept + cached))
    if [ "$code" = 0 ] && [ -n "$line" ] && [ "$(num failed)" = 0 ] && [ "$(num skipped)" = 0 ] && [ "$(num refused)" = 0 ] && [ $((executed + cached)) = "$(num passed)" ]; then return 0; fi
    # What failed, with its reason: a machine that is thrown away afterwards leaves nothing else.
    echo "$1: ${line:-no count line from blood test}"
    grep -A6 -E "^ +fail cases|^refused " "$2" | cut -c1-600 | head -60
    [ -n "$line" ] || tail -5 "$2"
    return 1
}

# The 10,000-tick tape through `sim`, against every other machine's committed hashes
# (pkg/sim/out). The script also plants its own fault and refuses a cut file each run.
# Planted fault here: one hash changed in pkg/sim/out/hashes-linux-x86_64.txt.
same_bits() {
    out=$(SIM_HOST=$(tools/host.sh) pkg/sim/tools/same.sh 2>&1); code=$?
    echo "$out" | grep -E '^(CROSS|final|GREEN|RED)' 
    echo "$out" | tail -1 | grep -q '^GREEN: ' || { echo "$out" | tail -15; return 1; }
    # A machine's own file is committed; a run that changed it computed other bits than last time.
    git diff --quiet -- pkg/sim/out || { echo "this run's hashes differ from this machine's committed file:"; git diff --stat -- pkg/sim/out; return 1; }
    return "$code"
}

# The program, optimised: the host holds physics and the tick (D-126), and a debug tick costs
# about 90 times a release one. Planted fault: a stray `)` in pkg/cli/src/main.blood.
# --export-rt: the program hosts the game's image, which finds Blood's runtime in the program. Without it every
# load in a project with a game is refused, and `driven` goes RED (seen on 27 December 2026, on the M3).
program() { mkdir -p bin && blood build --release --export-rt duniya.main -o bin/duniya; }

# One definition: the built program holds its own surfaces against the
# registry. Planted fault: one `List_for_*` line taken out of `listed` in pkg/cli/src/registry.blood.
lint() {
    out=$(bin/duniya lint 2>&1); code=$?
    echo "$out" | head -1
    [ "$code" = 0 ] && [ "$(echo "$out" | head -1)" = "ok lint" ] || { echo "$out" | head -20; return 1; }
}

# One definition, every surface: in a scratch copy one command's definition is changed in one
# place, and the command line, the MCP schema and the guide must all follow, and nothing else. Two builds of the
# program. Planted faults: the two of kind `one` in pkg/cli/tools/plant.py.
one() {
    if [ -n "${DUNIYA_GATE_CHILD:-}" ] && [ -x "$(pwd)/bin/duniya" ]; then
        out=$(DUNIYA_BIN="$(pwd)/bin/duniya" pkg/cli/tools/one.sh 2>&1)
    else
        out=$(pkg/cli/tools/one.sh 2>&1)
    fi
    last=$(echo "$out" | tail -1); echo "$last"
    case "$last" in "GREEN: one definition changed in one place"*) ;; *) echo "$out" | tail -15; return 1 ;; esac
}

# The program driven end to end, and handled roughly. Each ends with one line.
# Planted faults: pkg/cli/tools/plant.py and pkg/daemon/tools/plant.py hold them (kinds drive, rough).
driven() {
    for script in drive rough; do
        out=$(DUNIYA_BIN="$(pwd)/bin/duniya" "pkg/cli/tools/$script.sh" 2>&1)
        last=$(echo "$out" | tail -1); echo "$last"
        case "$last" in "$script: GREEN"*) ;; *) echo "$out" | grep -E 'MISMATCH|FAIL|not ok' | head -20; return 1 ;; esac
    done
    # What the game did, told apart from physics; the bodies a game makes; a Blood newer than ours on the machine; the program built anew while its daemon runs. Planted faults: pkg/daemon and pkg/play, plant.py.
    for script in who-moved made newer-blood rebuilt; do
        out=$(DUNIYA_BIN="$(pwd)/bin/duniya" "pkg/cli/tools/$script.sh" 2>&1); last=$(echo "$out" | tail -1); echo "$last"
        case "$last" in "GREEN: "*) ;; *) echo "$out" | tail -20; return 1 ;; esac
    done
}

# A picture drawn off screen by this machine's own chip and looked at by numbers (pkg/gfx): the
# scene is lit, and all five things in it are seen by their ids. Then the same scene with every
# light out, which must be called black. Planted fault: `--fault no-light` given to the first run.
picture() {
    out=$(pkg/gfx/tools/look.sh 2>&1 | tail -1)
    echo "$out" | cut -d'|' -f1,3,4
    case "$out" in *" check=ok "*"instances_seen=5/5"*) ;; *) echo "$out"; return 1 ;; esac
    dark=$(pkg/gfx/tools/look.sh --fault no-light 2>&1 | tail -1)
    case "$dark" in *" check=FAIL-black "*) echo "ok: with every light out it is called black" ;; *) echo "$dark"; return 1 ;; esac
    # The deferred frame: each part is left out in turn and must be missed. Its milliseconds are judged by --full only, on a
    # quiet machine; a chip that is not the M3's draws it small. Planted faults: pkg/gfx/tools/plant.py.
    how=--no-time; [ -z "${DUNIYA_JUDGE_TIMES:-}" ] || how=""
    [ "$(uname)" = Darwin ] || how="--no-time --small"
    out=$(pkg/gfx/tools/frame.sh $how 2>&1) || { echo "$out" | grep -vE '^ok|: ok' | tail -20; return 1; }
    echo "$out" | tail -1
}

# A game of one's own, as a stranger makes it (pkg/kit, D-168), in fourteen parts; the head of each script says what it holds and which fault was planted.
STRANGER="try recipes corner words two touch heard drives minds faults places tape settings life"
stranger() { for part in $STRANGER; do stranger_part "$part" || return 1; done; }

# Builds the starter game once into DUNIYA_IMAGE_CACHE and DUNIYA_IMAGE_STORE so every stranger
# script and game step that follows reuses the same content-addressed starter image and Blood store.
warm_starter() {
    [ -n "${DUNIYA_IMAGE_CACHE:-}" ] && [ -n "${DUNIYA_IMAGE_STORE:-}" ] || return 0
    w=$(mktemp -d "${XDG_CACHE_HOME:-${TMPDIR:-/tmp}}/duniya-warm.XXXXXX") || return 1
    mkdir -p "$DUNIYA_IMAGE_CACHE"
    bin/duniya new "$w/g" --json >/dev/null || { rm -rf "$w"; return 1; }
    (cd "$w/g" && ./duniya load --json >/dev/null && ./duniya daemon-stop --json >/dev/null) || { rm -rf "$w"; return 1; }
    if [ -d "$w/g/.duniya/game/scratch/blood-db" ] && [ ! -e "$DUNIYA_IMAGE_STORE" ]; then
        mv "$w/g/.duniya/game/scratch/blood-db" "$DUNIYA_IMAGE_STORE"
    fi
    rm -rf "$w"
    echo "ok: warmed starter image cache and Blood store"
}

# Runs one sub-script of `stranger` when the parallel gate schedules the 14 parts side by side.
stranger_part() {
    part="$1"
    finished=""
    if [ "$level" = full ]; then
        finished="--app --page"
        if [ "$(uname)" = Linux ] && ! page_linker; then finished=--app; fi
    fi
    case "$part" in
        try)
            how=--quick; [ "$level" != full ] || how=""
            out=$(DUNIYA_BIN="$(pwd)/bin/duniya" pkg/kit/tools/try.sh $how 2>&1); last=$(echo "$out" | tail -1); echo "$last"
            case "$last" in "GREEN: "*) ;; *) echo "$out" | grep -E 'NO: |Error|kept' | head -20; return 1 ;; esac
            ;;
        recipes)
            out=$(DUNIYA_BIN="$(pwd)/bin/duniya" DUNIYA_WORKERS="${DUNIYA_RECIPES_WORKERS:-2}" python3 -B "pkg/kit/tools/recipes.py" 2>&1); last=$(echo "$out" | tail -1); echo "$last"
            case "$last" in "GREEN: "*|"NOT RUN: "*) ;; *) echo "$out" | grep -E 'NO: |Error|kept' | head -20; return 1 ;; esac
            ;;
        corner|words)
            out=$(DUNIYA_BIN="$(pwd)/bin/duniya" DUNIYA_WORKERS="${DUNIYA_STRANGER_WORKERS:-2}" python3 -B "pkg/kit/tools/$part.py" 2>&1); last=$(echo "$out" | tail -1); echo "$last"
            case "$last" in "GREEN: "*|"NOT RUN: "*) ;; *) echo "$out" | grep -E 'NO: |Error|kept' | head -20; return 1 ;; esac
            ;;
        two|touch|heard|faults|life)
            out=$(DUNIYA_BIN="$(pwd)/bin/duniya" DUNIYA_WORKERS="${DUNIYA_STRANGER_WORKERS:-2}" python3 -B "pkg/kit/tools/$part.py" 2>&1); last=$(echo "$out" | tail -1); echo "$last"
            case "$last" in "GREEN: "*) ;; *) echo "$out" | grep -E 'NO: |Error|kept' | head -20; return 1 ;; esac
            ;;
        drives|minds)
            out=$(DUNIYA_BIN="$(pwd)/bin/duniya" python3 -B "pkg/kit/tools/$part.py" 2>&1); last=$(echo "$out" | tail -1); echo "$last"
            case "$last" in "GREEN: "*) ;; *) echo "$out" | grep -E 'NO: |Error|kept|RED' | head -20; return 1 ;; esac
            ;;
        places|tape|settings)
            out=$(DUNIYA_BIN="$(pwd)/bin/duniya" python3 -B "pkg/kit/tools/$part.py" $finished 2>&1); last=$(echo "$out" | tail -1); echo "$last"
            case "$last" in "GREEN: "*) ;; *) echo "$out" | grep -E 'NO: |Error|kept|RED' | head -20; return 1 ;; esac
            ;;
        *) echo "RED: unknown stranger part $part"; return 2 ;;
    esac
}

# A scene's camera that somebody holds, in a new game and from the outside (pkg/grip, D-175): watched, skipped, gone back into, swapped in
# its middle, played again from its tape. Planted fault: what was carried is not kept for a host that goes back (`Run.keep_carried`).
held() {
    out=$(python3 -B pkg/grip/tools/try.py 2>&1); last=$(echo "$out" | tail -1); echo "$last"
    case "$last" in "GREEN: "*) ;; *) echo "$out" | grep -E '^ +NO' | head -20; echo "$out" | tail -3; return 1 ;; esac
}

# A scene as a film studio's take, cut there by hand and brought back (pkg/cut, D-176), in a new game and from the outside: the same files twice, what a person changed still there
# after a new take, and the scene that came back the cut picture for picture; and FILM.md of a new game, line by line. What asks Bloodshot is left out by name where it is not.
# Planted fault: the room rings with what a stem leaves out (`left_out` in pkg/sound/src/mix.blood): RED, for a stem that is silent is in the cut.
films() {
    [ "$(uname)" = Darwin ] || { echo "LEFT OUT: a take is drawn on a Mac's chip"; return 0; }
    out=$(python3 -B pkg/cut/tools/try.py 2>&1); last=$(echo "$out" | tail -1); echo "$out" | grep -E 'LEFT OUT|^KEPT'; echo "$last"
    case "$last" in "GREEN"*) ;; *) echo "$out" | grep -E '^BAD|Error' | head -20; return 1 ;; esac
}

# Hot swap end to end (D-126, pkg/live): the stand-in host and the game image are built, and
# fourteen cases are held: a constant, a field, a column, a trap, a snapshot of both halves.
# Planted fault: `--plant wrong-tick` given to the script.
swap() {
    out=$(pkg/live/tools/try.sh 2>&1); last=$(echo "$out" | tail -1)
    echo "$out" | grep -E '^   (as built|after a rehearsal) '
    echo "$last"
    case "$last" in "GREEN: every case held") ;; *) echo "$out" | grep -E ': NO' | head -20; return 1 ;; esac
}

page_linker() { "${BLOOD_WASM_LD:-wasm-ld}" --version 2>/dev/null | grep -qi LLD; }

# A finished game must link even where the Mac comparison cannot run. Before the typed calls,
# LLD 21 refused Hop with a symbol type mismatch for duniya_image, duniya_host_quit and play_world.
linux_page() (
    if ! page_linker; then echo "NOT RUN: no wasm-ld for pages. Install lld or set BLOOD_WASM_LD."; exit 0; fi
    # The full gate has already made pages in stranger, with a browser where one is installed.
    if [ "$level" = full ]; then echo "Page checks are part of stranger (places, tape, settings)"; exit 0; fi
    t=$(mktemp -d) || exit 1
    trap 'rm -rf "$t"' EXIT
    TMPDIR="$t" python3 -B pkg/page/tools/page.py starters/hop/app.json --out "$t" && test -s "$t/page/index.html"
)

# A game as a page (pkg/page, D-164), in a real browser with no window, by made-up hands. `stranger` makes three more pages with --full. Planted faults: pkg/page/tools/plant.py.
page() {
    # What the hands do reaches a game in a page (D-182): letters, half a keyboard beside a pad, a click on a thing, a key of one's own.
    # Planted fault: `events.push(at(e))` taken out of `mousemove` and `mousedown` in pkg/page/web/page.js: RED, the pointer was not heard.
    out=$(DUNIYA_BIN="$(pwd)/bin/duniya" python3 -B pkg/kit/tools/two.py --page 2>&1); last=$(echo "$out" | tail -1); echo "$last"
    case "$last" in "GREEN: "*) ;; *) echo "$out" | grep -E 'NO: |Error|kept' | head -20; return 1 ;; esac
    # And real touches in a page with the size of a phone (D-192): two of those games, how long a finger takes to the picture beside a mouse, a phone that is tilted, a call that comes.
    # Planted faults: six in the page's own code, `pkg/kit/tools/touch_plant.py`.
    out=$(DUNIYA_BIN="$(pwd)/bin/duniya" python3 -B pkg/kit/tools/touch.py --page 2>&1); last=$(echo "$out" | tail -1); echo "$last"
    case "$last" in "GREEN: "*) ;; *) echo "$out" | grep -E 'NO: |Error|kept' | head -20; return 1 ;; esac
}

# What is heard of a page (pkg/page/README.md, Sound): the samples of a tape against `duniya listen`, and a small game that is played into a loudspeaker that is none.
# Planted faults: `pkg/page/tools/plant.py --heard`, ten, each in a browser.
heard() {
    out=$(python3 -B pkg/page/tools/sound_check.py all 2>&1); code=$?; echo "$out" | tail -1
    [ "$code" = 0 ] || [ "$code" = 3 ] || { echo "$out" | grep -v '^HELD' | head -20; return 1; }
}

# Six programs are built for it, so before a merge only when something under a phone's window or picture changed, or nobody can tell.
phone_changed() {
    base=$(git merge-base origin/main HEAD 2>/dev/null) || return 0
    paths="pkg/phone pkg/stage/app pkg/host pkg/gfx pkg/ship pkg/page/tools vendor workspace.blood"
    ! git diff --quiet "$base" -- $paths || [ -n "$(git ls-files -o --exclude-standard -- $paths)" ]
}

# Building and linking one phone's program needs only Xcode's iphoneos SDK and no simulator:
# catches a broken link (such as a missing system library) at merge level even without a simulator.
phone_link() (
    t=$(mktemp -d "${XDG_CACHE_HOME:-${TMPDIR:-/tmp}}/duniya-phone-link.XXXXXX") || exit 1
    trap 'rm -rf "$t"' EXIT
    out=$(python3 -B pkg/phone/tools/phone.py --dev --device starters/hop/app.json --out "$t" 2>&1); code=$?
    if [ "$code" = 3 ]; then echo "NOT RUN: $(echo "$out" | tail -1)"; exit 0; fi
    if [ "$code" != 0 ]; then echo "$out" | tail -20; exit 1; fi
    echo "$out" | grep -E '^(made |  held: )'
)

# The same on an iPhone (pkg/phone, D-184): the gym and two whole games to the Mac's hashes on Apple's simulator, the picture beside the Mac's, the app in its window; and all of
# it linked for a phone itself, which nothing here asks. A Mac without the simulator is told so and not failed. Planted faults: pkg/phone/tools/plant.py, and in each run a crate moved by a unit.
phone() {
    out=$(python3 -B pkg/phone/tools/try.py 2>&1); code=$?; last=$(echo "$out" | tail -1); echo "$last"
    case "$code:$last" in "0:GREEN: "*|"3:NOT RUN: "*) ;; *) echo "$out" | grep -vE '^(made| )' | tail -20; return 1 ;; esac
}

# Every link and path that a page names leads somewhere. Planted faults: six, in `--plants`, which runs first.
pages() { python3 -B tools/pages.py --plants && python3 -B tools/pages.py; }
# The faults themselves are planted by --plants, in hours; this reads in a second whether each still has its text. Planted faults: three, in `--plants` of its own.
faults() { python3 -B tools/stale.py --plants && python3 -B tools/stale.py; }
# Two builds of the program, so only when it can say something: what makes the commands changed, or nobody can tell.
commands_changed() {
    base=$(git merge-base origin/main HEAD 2>/dev/null) || return 0
    paths="pkg/cmd pkg/cli pkg/daemon pkg/mcp workspace.blood package.lock tools/check.sh"
    ! git diff --quiet "$base" -- $paths || [ -n "$(git ls-files -o --exclude-standard -- $paths)" ]
}
# Each package proves that its own checks can fail. A fault that survives is a failure here.
planted() {
    for script in pkg/*/tools/plant.py; do
        [ -f "$script" ] || continue
        echo "-- $script"
        python3 "$script" | tail -1 | grep -E 'planted=[1-9][0-9]* caught=[0-9]+ survived=0$' || { echo "a planted fault survived, or none was planted: $script"; return 1; }
    done
}

# Every step by its name: the one table. `bin/gate` asks for them one by one, and so does --only.
run_one() {
    case "$1" in
        clock)    no_hidden_clock ;;
        pages)    pages ;;
        faults)   faults ;;
        private)  private/tools/check.sh ;;
        needs)    python3 -B pkg/ship/tools/ship.py --needs ;;
        vendor)   tools/vendor.sh ;;
        check)    blood check $CODE ;;
        tests)    tests ;;
        bits)     same_bits ;;
        program)  program ;;
        warm)     warm_starter ;;
        lint)     lint ;;
        one)      one ;;
        world)    same_world ;;
        games)    games ;;
        late)     late ;;
        driven)   driven ;;
        picture)  picture ;;
        stranger) stranger ;;
        stranger:*) stranger_part "${1#stranger:}" ;;
        held)     held ;;
        films)    films ;;
        swap)     swap ;;
        play)     play ;;
        sense)    sense ;;
        page)     if [ "$(uname)" = Linux ]; then linux_page; else page; fi ;;
        heard)    heard ;;
        phone_link) phone_link ;;
        phone)    phone ;;
        plants)   planted ;;
        *) echo "RED: no step is called $1"; exit 2 ;;
    esac
}
if [ -n "$run_step" ]; then run_one "$run_step"; exit $?; fi
if [ -n "$only" ]; then
    said=$(mktemp) || exit 1
    run_one "$only" >"$said" 2>&1; code=$?
    cat "$said"; nr=""; ! grep -qE '^[[:space:]]*(NOT RUN:|NOT MADE:)' "$said" || nr=" (NOT RUN: $only)"; rm -f "$said"
    [ "$code" = 0 ] || { echo "RED: $only"; exit "$code"; }
    echo "ONLY $only held: $(tools/host.sh), $(blood --version)$nr. This is not the gate."
    exit 0
fi

# Lay our patches on vendor/ first (0 s): blood build/check cannot load the workspace before they are on.
tools/vendor.sh || { echo "RED: vendor"; exit 1; }

# Build the pure-Blood parallel gate runner (cached in bin/gate; rebuilt only when its source changes).
need_gate=0
[ -x bin/gate ] || need_gate=1
if [ "$need_gate" = 0 ]; then
    for f in tools/gate/package.blood tools/gate/src/*.blood; do
        [ "$f" -nt bin/gate ] && need_gate=1
    done
fi
if [ "$need_gate" = 1 ]; then
    mkdir -p bin && blood build --release gate.main -o bin/gate >/dev/null || { echo "RED: tools/gate did not build"; exit 1; }
fi

GATE_TMP=$(mktemp -d "${XDG_CACHE_HOME:-${TMPDIR:-/tmp}}/duniya-gate-run.XXXXXX") || exit 1
trap 'rm -rf "$GATE_TMP"' EXIT
export DUNIYA_GATE_CHILD=1
# One picture at a time. Tried without on 30 December 2026: a film of 600 ticks beside other pictures got no answer in 30 s, and the check was red.
export DUNIYA_DRAW_LOCK="$GATE_TMP/draw.lock"
export DUNIYA_IMAGE_CACHE="$GATE_TMP/cache"
export DUNIYA_IMAGE_STORE="$GATE_TMP/store"
PLAN="$GATE_TMP/plan.tsv"
LEFT_OUT="$GATE_TMP/left_out.txt"
NOT_RUN="$GATE_TMP/not_run.txt"
: > "$PLAN"
: > "$LEFT_OUT"
: > "$NOT_RUN"
plan_step() {
    # plan_step NAME WEIGHT DRAW DEPS TITLE
    printf 'step\t%s\t%s\t%s\t%s\t%s\ttools/check.sh --run-step %s %s\n' "$1" "$2" "$3" "$4" "$5" "$1" "$level" >> "$PLAN"
}
note_left_out() { printf 'left out: %s (%s)\n' "$1" "$2" >> "$LEFT_OUT"; }

GATE_JOBS="${DUNIYA_GATE_JOBS:-}"
if [ -z "$GATE_JOBS" ]; then
    ncpu=$(getconf _NPROCESSORS_ONLN 2>/dev/null || sysctl -n hw.ncpu 2>/dev/null || echo 4)
    # More than there are cores: most steps wait for the chip or for a daemon (an M3 was two thirds idle with eight).
    GATE_JOBS=$(( ncpu * 5 / 4 ))
    [ "$GATE_JOBS" -ge 2 ] || GATE_JOBS=2
    [ "$GATE_JOBS" -le 10 ] || GATE_JOBS=10
fi

# Wave 1: static checks and typecheck run side by side.
plan_step check  2 none - "types and ownership"
[ ! -d private ] || plan_step private 1 none - "what stays in private/ stays there"
plan_step pages  1 none - "what a page names is there"
plan_step clock  1 none - "the world has no hidden clock"
plan_step faults 1 none - "every planted fault finds its text"
plan_step needs  1 none - "a finished game needs nothing for making one"

# Wave 2: the tests, and beside them the program that everything after needs. Alone, each left most of the machine idle: 14 minutes on an M3.
[ "$level" = quick ] || plan_step program 3 none check "the program builds, optimised"
plan_step tests  3 none check "tests, by their counts"

if [ "$level" = quick ]; then
    bin/gate run --jobs "$GATE_JOBS" --draw-lock "$DUNIYA_DRAW_LOCK" --not-run-file "$NOT_RUN" --plan "$PLAN" || exit $?
    left_out "everything that runs the program" "--quick"
    nr=""; [ ! -s "$NOT_RUN" ] || nr=" (NOT RUN: $(cat "$NOT_RUN"))"
    echo "QUICK: $(tools/host.sh), $(blood --version)$nr. This is not the gate."
    exit 0
fi

# Wave 3: independent steps run side by side, longest first, sharing the warmed starter cache/store and DUNIYA_DRAW_LOCK.
# When --full judges wall-clock times, timed steps run exclusive so parallel load cannot skew them.
timed_w=1; [ "$level" != full ] || timed_w=MAX

plan_step warm             1 none program "warm starter image cache and Blood store"
plan_step lint             1 none program "one definition: the program's own lint"
plan_step stranger:recipes 2 none warm    "stranger: recipes (70 recipes and docs/how)"
plan_step stranger:heard   2 none warm    "stranger: heard (sound voice by voice)"
plan_step stranger:faults  2 none warm    "stranger: faults (receipts of real games)"
# Two long pages of a new game, before a release only: what they are made of is in the tests, and `recipes`, `corner` and `try` make games by the same words.
if [ "$level" = full ]; then
    plan_step stranger:life  2 none warm "stranger: life (yard, MORE.md and FEEL.md)"
    plan_step stranger:words 1 none warm "stranger: words (WORDS.md dresses)"
else
    note_left_out "stranger:life stranger:words" "--full; by hand: tools/check.sh --only stranger:life"
fi
plan_step stranger:touch   2 none warm    "stranger: touch (fingers, pad and hand)"
if [ "$level" = full ] || commands_changed; then
    plan_step one          1 none program "one definition: changed once, followed everywhere"
else
    note_left_out one "nothing that makes the commands changed since origin/main"
fi
plan_step picture          "$timed_w" none program "a picture off screen, and the same in the dark"
plan_step films            1 draw program "a scene taken, cut and brought back"
plan_step stranger:corner  1 draw warm    "stranger: corner (a street corner at night)"
plan_step sense            1 none program "what an agent sees, by numbers"
plan_step held             1 draw program "a camera that somebody holds"
plan_step stranger:places  1 none warm    "stranger: places (race and ship across places)"
plan_step driven           "$timed_w" none program "the program, driven and handled roughly"
plan_step stranger:two     1 none warm    "stranger: two (two at one screen)"
plan_step stranger:settings 1 none warm   "stranger: settings (player preferences)"
plan_step stranger:try     1 none warm    "stranger: try (86 commands of a stranger)"
plan_step late             1 none program "a world larger than the chip, and nothing late"
plan_step swap             1 none program "hot swap, end to end"
plan_step stranger:tape    1 none warm    "stranger: tape (what a game keeps of a play)"
plan_step play             "$timed_w" none program "the game image on the real world"
plan_step bits             1 none program "the same bits as the other machines"
plan_step games            1 none warm    "whole games, from the first tick to the last"
plan_step stranger:drives  1 none warm    "stranger: drives (driven, sailed and flown)"
plan_step stranger:minds   1 none warm    "stranger: minds (duels and ladder)"
plan_step world            1 none warm    "the same world through the program"

if [ "$(uname)" = Linux ]; then plan_step page 1 none program "a finished game links as a web page"
elif [ "$(uname)" != Darwin ]; then note_left_out page "it is held against a program that is made on macOS only"
# It takes a time too, from a finger to the picture. Beside two other steps only 8 of 30 touches were seen in time, and the check was red (31 December 2026).
elif [ "$level" = full ]; then plan_step page "$timed_w" draw stranger:two,stranger:recipes "the game in a browser, with no window"
else note_left_out page "--full: it wants a browser"; fi
if [ "$(uname)" != Darwin ]; then note_left_out heard "nobody has run it on another system"
elif [ "$level" = full ]; then plan_step heard 2 draw page "a page is heard as a Mac hears its game"
else note_left_out heard "--full: it wants a browser (pkg/page/tools/sound_check.py)"; fi
if [ "$(uname)" != Darwin ]; then note_left_out phone_link "an app for a phone is made on macOS only"
elif [ "$level" = full ] || phone_changed; then plan_step phone_link 1 none program "a phone's program builds and links"
else note_left_out phone_link "nothing that a phone's program is made with changed since origin/main"; fi
if [ "$(uname)" != Darwin ]; then note_left_out phone "an app for a phone is made on macOS only"
elif [ "$level" = full ] || phone_changed; then plan_step phone 2 draw program "the same on an iPhone's simulator"
else note_left_out phone "nothing that a phone's program is made with changed since origin/main"; fi
[ "$level" = full ] || note_left_out "the judging of times" "a benchmark: --full, on a quiet machine"
if [ "$plants" = 1 ]; then
    plan_step plants MAX draw program "planted faults, package by package"
fi

bin/gate run --jobs "$GATE_JOBS" --draw-lock "$DUNIYA_DRAW_LOCK" --not-run-file "$NOT_RUN" --plan "$PLAN" || exit $?
cat "$LEFT_OUT"
nr=""; [ ! -s "$NOT_RUN" ] || nr=" (NOT RUN: $(cat "$NOT_RUN"))"
echo "GREEN: $(tools/host.sh), $(uname -sm), $(blood --version), level $level$nr"
