#!/bin/sh
# The gate: what must hold before a change goes in. Runs the same on every machine.
# Stops at the first step that does not hold. A step enters here only after a planted
# fault has shown that it can fail; the fault used is named beside the step.
#
# Three levels. What a level leaves out it names, as "left out:".
#   tools/check.sh --quick      while working: the source rules, types, and the tests of the packages this change
#                               can have broken (tools/affected.py). Ends QUICK, never GREEN.
#   tools/check.sh              before a merge: the gate. A time is printed and not judged; `one` runs only when what makes
#                               the commands has changed since origin/main.
#   tools/check.sh --full       now and then, on a machine with nothing else to do: every step, and the times are judged.
#   tools/check.sh --plants     the gate, then every package's planted faults (pkg/*/tools/plant.py):
#                               slower; run it when a package's checks change.
#   tools/check.sh --only NAME  one step by its short name (clock, pages, faults, needs, vendor, check, tests, bits, program,
#                               lint, one, world, games, late, driven, picture, stranger, held, made, films, swap, play, sense, scene, ship, page, heard, phone, plants): for working on that step and for planting a
#                               fault against it alone. It ends ONLY, never GREEN: it is not the gate.
cd "$(dirname "$0")/.." || exit 1
export BLOOD_NO_VERDICT_CACHE=1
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
level=merge
case "${1:-}" in
    --quick) level=quick ;;
    --full) level=full ;;
    --plants) plants=1 ;;
    --only) only="${2:?--only needs a step name}" ;;
    "") ;;
    *) echo "RED: do not know $1"; exit 2 ;;
esac
# More than one word was taken before, and all but the first left out without a sound.
if [ -n "$only" ]; then [ $# -le 2 ]; else [ $# -le 1 ]; fi || { echo "RED: one of --quick, --full, --plants or --only NAME, and here are: $*"; exit 2; }
ran=0
# Heavy work takes turns on a machine: five gates at once brought a laptop to a load of 158 on 27 December 2026.
[ -n "${DUNIYA_TURN:-}" ] || ! command -v python3 >/dev/null 2>&1 || exec tools/turn.py tools/check.sh "$@"
# Another job may be taking a time on this machine and have asked for quiet: hold, for some minutes at most.
[ -n "${DUNIYA_QUIET_MINE:-}" ] || tools/quiet.sh wait
unset DUNIYA_JUDGE_TIMES
[ "$level" != full ] || export DUNIYA_JUDGE_TIMES=1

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

# step NAME TITLE COMMAND...
step() {
    name=$1; shift
    [ -z "$only" ] || [ "$only" = "$name" ] || { shift; return 0; }
    ran=$((ran + 1))
    echo "== $1"; shift
    began=$(date +%s)
    "$@" || { code=$?; echo "RED: $*"; exit "$code"; }
    # How long the step took, for the reader. Not judged: the gate shares its machine with other
    # work, and a line here would fail for the wrong reason. Times are judged by `measure`, alone.
    echo "   ($(( $(date +%s) - began )) s)"
}

# What the level leaves out is said, so that a short run is never read as a long one.
left_out() { [ -n "$only" ] || echo "left out: $1 ($2)"; }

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
# Planted faults: tools/games_test.py: a millimetre in the mover, a rule of each game, a written hash.
games() { DUNIYA_BIN="$(pwd)/bin/duniya" python3 -B tools/games.py; }

# Read the counts, not the exit code: a run with tests refused or skipped is a failure.
# Planted faults: a failing assert; and CC=/nonexistent, which makes every test "refused".
# With --quick only the packages a change can have broken are tested, and Blood may answer from its cache.
tests() {
    what="pkg examples tools/motion"
    if [ "$level" = quick ]; then
        unset BLOOD_NO_VERDICT_CACHE
        what=$(python3 tools/affected.py) || return 1
        [ "$what" != ALL ] || what="pkg examples tools/motion"
        [ -n "$what" ] || { echo "no package is touched since origin/main: no test to run"; return 0; }
        echo "testing:" $what
    fi
    out=$(blood test $what 2>&1); code=$?
    # What failed, with its reason: a machine that is thrown away afterwards leaves nothing else.
    echo "$out" | grep -A6 -E "^ +fail cases|^refused " | cut -c1-600 | head -60
    echo "$out" | tail -5
    line=$(echo "$out" | grep -E 'executed=[0-9]+ ' | tail -1)
    [ -n "$line" ] || { echo "no count line from blood test"; return 1; }
    num() { echo "$line" | sed -n "s/.*$1=\([0-9][0-9]*\).*/\1/p"; }
    cached=$(num cached); ran_or_cached=$(( $(num executed) + ${cached:-0} ))
    [ "$level" = quick ] || [ -z "$cached" ] || { echo "tests were answered from the cache"; return 1; }
    [ "$ran_or_cached" -gt 0 ] || { echo "no test was executed"; return 1; }
    [ "$(num failed)" = 0 ] && [ "$(num skipped)" = 0 ] && [ "$(num refused)" = 0 ] \
        && [ "$ran_or_cached" = "$(num passed)" ] || { echo "tests failed, were skipped or were refused"; return 1; }
    return "$code"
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
    out=$(pkg/cli/tools/one.sh 2>&1); last=$(echo "$out" | tail -1); echo "$last"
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

# A game of one's own, as a stranger makes it (pkg/kit, D-168): the engine as it is published, `duniya new`, and every command and every
# piece of code of the new folder's own page; the starter's world against the hash every machine gives. --full makes the film and the app too.
# Planted faults: `python3 pkg/kit/tools/plant.py --trial`.
stranger() {
    how=--quick; finished=""
    if [ "$level" = full ]; then
        how=""; finished="--app --page"
        if [ "$(uname)" = Linux ] && ! page_linker; then finished=--app; fi
    fi
    out=$(DUNIYA_BIN="$(pwd)/bin/duniya" pkg/kit/tools/try.sh $how 2>&1); last=$(echo "$out" | tail -1); echo "$last"
    case "$last" in "GREEN: "*) ;; *) echo "$out" | grep -E 'NO: |Error|kept' | head -20; return 1 ;; esac
    # What a stranger is shown of dressing a place: each recipe put where its page says, and the corner of a street in 145 lines.
    for one in recipes corner words; do
        out=$(DUNIYA_BIN="$(pwd)/bin/duniya" python3 -B "pkg/kit/tools/$one.py" 2>&1); last=$(echo "$out" | tail -1); echo "$last"
        case "$last" in "GREEN: "*|"NOT RUN: "*) ;; *) echo "$out" | grep -E 'NO: |Error|kept' | head -20; return 1 ;; esac
    done
    # Two at one screen, one by half a keyboard and one by a pad, a click on a thing, a name typed, a key of one's own, all by one tape (D-182).
    # Planted fault: a place that forgets how many its game is for (`hands: s.hands.clone()` taken out of pkg/stage/src/brought.blood).
    out=$(DUNIYA_BIN="$(pwd)/bin/duniya" python3 -B pkg/kit/tools/two.py 2>&1); last=$(echo "$out" | tail -1); echo "$last"
    case "$last" in "GREEN: "*) ;; *) echo "$out" | grep -E 'NO: |Error|kept' | head -20; return 1 ;; esac
    # Three games whose touch has nothing in common, by made-up fingers: two thumbs or a tilted phone, tiles that go with the finger that took them, one finger alone (D-192).
    # Planted faults: `python3 pkg/stage/tools/plant.py fingers`, and those of host and kit by the same word.
    out=$(DUNIYA_BIN="$(pwd)/bin/duniya" python3 -B pkg/kit/tools/touch.py 2>&1); last=$(echo "$out" | tail -1); echo "$last"
    case "$last" in "GREEN: "*) ;; *) echo "$out" | grep -E 'NO: |Error|kept' | head -20; return 1 ;; esac
    # Three games that share no sound and no file of one, heard voice by voice with no loudspeaker: motors by their revolutions, echoes by their walls, notes on their beat; and SOUND.md in a new game (D-193).
    # Planted faults: `python3 pkg/stage/tools/plant.py voices`, and those of sound and kit.
    out=$(DUNIYA_BIN="$(pwd)/bin/duniya" python3 -B pkg/kit/tools/heard.py 2>&1); last=$(echo "$out" | tail -1); echo "$last"
    case "$last" in "GREEN: "*) ;; *) echo "$out" | grep -E 'NO: |Error|kept' | head -20; return 1 ;; esac
    # What is driven, sailed and flown: each within its band, and the same bits as on the other kind of machine (D-189).
    # Planted fault: `keeps` left out of how a tyre slides (`u.road.lets_go * (1.0 - t.keeps)` in pkg/kit/src/drives.blood): who drives wildly no longer stays on the road.
    out=$(DUNIYA_BIN="$(pwd)/bin/duniya" python3 -B pkg/kit/tools/drives.py 2>&1); last=$(echo "$out" | tail -1); echo "$last"
    case "$last" in "GREEN: "*) ;; *) echo "$out" | grep -E 'NO: |Error|kept|RED' | head -20; return 1 ;; esac
    # Somebody who plays against you (D-198): hundreds of duels without a picture, every rung of the ladder better than the one below, and the page's game by its tape.
    # Planted faults: `python3 -B pkg/kit/tools/minds.py --plants`.
    out=$(DUNIYA_BIN="$(pwd)/bin/duniya" python3 -B pkg/kit/tools/minds.py 2>&1); last=$(echo "$out" | tail -1); echo "$last"
    case "$last" in "GREEN: "*) ;; *) echo "$out" | grep -E 'NO: |Error|kept|RED' | head -20; return 1 ;; esac
    # Faults that builders of real games met, as they met them: what a receipt says is what is there. Planted fault: `speaks_now(mut s)` at the end of `draws_by` taken out.
    out=$(DUNIYA_BIN="$(pwd)/bin/duniya" python3 -B pkg/kit/tools/faults.py 2>&1); last=$(echo "$out" | tail -1); echo "$last"
    case "$last" in "GREEN: "*) ;; *) echo "$out" | grep -E 'NO: |Error|kept' | head -20; return 1 ;; esac
    # A race once more and a ship from a harbour to an island (D-191): by tape, back and forward over each change, filmed, looked at, and with a new image on the other side.
    # Planted fault: a rehearsal given the shapes of the place where the world is and of no other (`save_shapes` in pkg/sim/src/places.blood): the swap at the island is refused.
    out=$(DUNIYA_BIN="$(pwd)/bin/duniya" python3 -B pkg/kit/tools/places.py $finished 2>&1); last=$(echo "$out" | tail -1); echo "$last"
    case "$last" in "GREEN: "*) ;; *) echo "$out" | grep -E 'NO: |Error|kept|RED' | head -20; return 1 ;; esac
    # What a game keeps of a play (D-194): all while it is made, nothing in a finished one, or its last minutes, which play again to the same hash.
    # Planted faults: `python3 pkg/stage/tools/plant.py kept:`, and those of sim, world and kit by the same word.
    out=$(DUNIYA_BIN="$(pwd)/bin/duniya" python3 -B pkg/kit/tools/tape.py $finished 2>&1); last=$(echo "$out" | tail -1); echo "$last"
    case "$last" in "GREEN: "*) ;; *) echo "$out" | grep -E 'NO: |Error|kept|RED' | head -20; return 1 ;; esac
    # What a player sets for themselves (D-202): the two games of KEPT.md, in `play`, and with `--full` in the app and on a page.
    # Planted fault: `if settings is .Some(text)` in `Session.keeps` (pkg/play/src/again.blood) taken out: a play that begins again forgets it.
    out=$(DUNIYA_BIN="$(pwd)/bin/duniya" python3 -B pkg/kit/tools/settings.py $finished 2>&1); last=$(echo "$out" | tail -1); echo "$last"
    case "$last" in "GREEN: "*) ;; *) echo "$out" | grep -E 'NO: |Error|kept|RED' | head -20; return 1 ;; esac
    # Somebody else in it, who hunts; water, a scene, sounds of its own, lamps that move: the worked yard, and every piece of code of a new folder's MORE.md.
    # Planted fault: the line of pkg/kit/src/people.blood that keeps what a guard remembers (`put_page(`) taken out, in a copy of the engine: RED, six did not hold.
    out=$(DUNIYA_BIN="$(pwd)/bin/duniya" python3 -B pkg/kit/tools/life.py 2>&1); last=$(echo "$out" | tail -1); echo "$last"
    case "$last" in "GREEN: "*) ;; *) echo "$out" | grep -E 'NO: |Error|kept' | head -20; return 1 ;; esac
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

# Play, a scene, play (pkg/scene, D-156): the jumps at the hand-overs, a skip that leaves the world of who watched, and every
# machine's hashes of 35 tapes. Planted faults: `pkg/walk/tools/scene.sh --plants`.
scene() {
    out=$(pkg/walk/tools/scene.sh 2>&1) || { echo "$out" | tail -20; return 1; }
    last=$(echo "$out" | tail -1); echo "$last"
    case "$last" in *GREEN*) ;; *) echo "$out" | tail -20; return 1 ;; esac
}

# The game as an app that needs nothing of ours (pkg/ship, D-148): made, then played in a sandbox to the development build's
# hashes. It wants the figure's clips, which are not in Git. Planted faults: its own `--plants`.
ship() {
    out=$(pkg/walk/tools/ship.sh --plants 2>&1); last=$(echo "$out" | tail -1); echo "$last"
    case "$last" in "GREEN: "*" stands alone") ;; *) echo "$out" | tail -20; return 1 ;; esac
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

# The same game as a page (pkg/page, D-164): made, then played in a real browser with no window, to the development build's hashes, one
# frame drawn natively, and what made-up hands did. Planted faults: its own `--plants`, and the rules' in pkg/page/tools/plant.py.
page() {
    out=$(pkg/walk/tools/page.sh 2>&1); last=$(echo "$out" | tail -1); echo "$last"
    case "$last" in "GREEN: "*) ;; *) echo "$out" | grep -E '^(NOT HELD|RED|REFUSED|NOT RUN)' | head -20; return 1 ;; esac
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
    for make in props sounds; do python3 -B "examples/pump-house/make/$make.py" >/dev/null || return 1; done
    out=$(python3 -B pkg/page/tools/sound_check.py all 2>&1); code=$?; echo "$out" | tail -1
    [ "$code" = 0 ] || [ "$code" = 3 ] || { echo "$out" | grep -v '^HELD' | head -20; return 1; }
}

# Six programs are built for it, so before a merge only when something under a phone's window or picture changed, or nobody can tell.
phone_changed() {
    base=$(git merge-base origin/main HEAD 2>/dev/null) || return 0
    paths="pkg/phone pkg/stage/app pkg/host pkg/gfx pkg/ship pkg/page/tools vendor workspace.blood"
    ! git diff --quiet "$base" -- $paths || [ -n "$(git ls-files -o --exclude-standard -- $paths)" ]
}

# The same on an iPhone (pkg/phone, D-184): the gym and two whole games to the Mac's hashes on Apple's simulator, the picture beside the Mac's, the app in its window; and all of
# it linked for a phone itself, which nothing here asks. A Mac without the simulator is told so and not failed. Planted faults: pkg/phone/tools/plant.py, and in each run a crate moved by a unit.
phone() {
    out=$(python3 -B pkg/phone/tools/try.py 2>&1); code=$?; last=$(echo "$out" | tail -1); echo "$last"
    case "$code:$last" in "0:GREEN: "*|"3:NOT RUN: "*) ;; *) echo "$out" | grep -vE '^(made| )' | tail -20; return 1 ;; esac
}

step clock   "the world has no hidden clock"           no_hidden_clock
# Every link and path that a page names leads somewhere. Planted faults: six, in `--plants`, which runs first.
pages() { python3 -B tools/pages.py --plants && python3 -B tools/pages.py; }
step pages   "what a page names is there"               pages
# The faults themselves are planted by --plants, in hours; this reads in a second whether each still has its text. Planted faults: three, in `--plants` of its own.
faults() { python3 -B tools/stale.py --plants && python3 -B tools/stale.py; }
step faults  "every planted fault finds its text"       faults
# A folder of the maintainers' own, not in a published copy, has a check of its own.
[ ! -d private ] || step private "what stays in private/ stays there" private/tools/check.sh
step needs   "a finished game needs nothing for making one" python3 -B pkg/ship/tools/ship.py --needs
step vendor  "the two libraries, with our patches"     tools/vendor.sh
step check   "types and ownership"                     blood check pkg examples tools/motion
step tests   "tests, by their counts"                  tests
if [ "$level" = quick ]; then
    left_out "bits program lint one world games late driven picture stranger held made films swap play sense" "--quick"
    echo "QUICK: $(tools/host.sh), $(blood --version). This is not the gate."
    exit 0
fi
step bits    "the same bits as the other machines"     same_bits
step program "the program builds, optimised"           program
step lint    "one definition: the program's own lint"  lint
# Two builds of the program, so only when it can say something: what makes the commands changed, or nobody can tell.
commands_changed() {
    base=$(git merge-base origin/main HEAD 2>/dev/null) || return 0
    paths="pkg/cmd pkg/cli pkg/daemon pkg/mcp workspace.blood package.lock tools/check.sh"
    ! git diff --quiet "$base" -- $paths || [ -n "$(git ls-files -o --exclude-standard -- $paths)" ]
}
if [ "$level" = full ] || [ "$only" = one ] || commands_changed; then
    step one "one definition: changed once, followed everywhere" one
else
    left_out one "nothing that makes the commands changed since origin/main"
fi
step world   "the same world through the program"      same_world
step games   "whole games, from the first tick to the last" games
step late    "a world larger than the chip, and nothing late" late
step driven  "the program, driven and handled roughly" driven
step picture "a picture off screen, and the same in the dark" picture
step stranger "a game of one's own, as a stranger makes it" stranger
step held    "a camera that somebody holds"         held
step made    "things made by small programs, the same everywhere" examples/making/tools/try.sh
step films   "a scene taken, cut and brought back"  films
step swap    "hot swap, end to end"                    swap
step play    "the game image on the real world"        play
step sense   "what an agent sees, by numbers"           sense
if [ -f pkg/walk/out/clips.anim ]; then step scene "play, a scene, play, with no cut" scene
else left_out scene "it wants the figure's clips (pkg/walk/tools/clips.sh)"; fi
if [ "$(uname)" != Darwin ]; then left_out ship "an .app is made on macOS only"
elif [ "$level" = full ] || [ "$only" = ship ]; then step ship "the game as an app that needs nothing of ours" ship
else left_out ship "--full: it wants the figure's clips (pkg/walk/tools/clips.sh)"; fi
if [ "$(uname)" = Linux ]; then step page "a finished game links as a web page" linux_page
elif [ "$(uname)" != Darwin ]; then left_out page "it is held against a program that is made on macOS only"
elif [ "$level" = full ] || [ "$only" = page ]; then step page "the game in a browser, with no window" page
else left_out page "--full: it wants the figure's clips and a browser (pkg/walk/tools/page.sh)"; fi
if [ "$(uname)" != Darwin ]; then left_out heard "nobody has run it on another system"
elif [ "$level" = full ] || [ "$only" = heard ]; then step heard "a page is heard as a Mac hears its game" heard
else left_out heard "--full: it makes four pages and plays them in a browser (pkg/page/tools/sound_check.py)"; fi
if [ "$(uname)" != Darwin ]; then left_out phone "an app for a phone is made on macOS only"
elif [ "$level" = full ] || [ "$only" = phone ] || { [ -z "$only" ] && phone_changed; }; then step phone "the same on an iPhone's simulator" phone
else left_out phone "nothing that a phone's program is made with changed since origin/main"; fi
[ "$level" = full ] || left_out "the judging of times" "a benchmark: --full, on a quiet machine"
# Each package proves that its own checks can fail. A fault that survives is a failure here.
planted() {
    for script in pkg/*/tools/plant.py; do
        [ -f "$script" ] || continue
        echo "-- $script"
        python3 "$script" | tail -1 | grep -E 'planted=[1-9][0-9]* caught=[0-9]+ survived=0$' || { echo "a planted fault survived, or none was planted: $script"; return 1; }
    done
}
if [ "$plants" = 1 ] || [ "$only" = plants ]; then step plants "planted faults, package by package" planted; fi
if [ -n "$only" ]; then
    [ "$ran" = 1 ] || { echo "RED: no step is called $only"; exit 2; }
    echo "ONLY $only held: $(tools/host.sh), $(blood --version). This is not the gate."
    exit 0
fi
echo "GREEN: $(tools/host.sh), $(uname -sm), $(blood --version), level $level"
