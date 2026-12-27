#!/bin/sh
# Bodies that a game makes while the world runs, through the built program and a real image (made-game/, which throws
# things into the gym and takes the oldest away):
#   1. list, show, look, move and step know them by name, and say which system made them;
#   2. a rewind and a replay come to the same hash and the same names; so does a tape in another session, and the next daemon;
#   3. a swap to a game that keeps fewer is rehearsed on a world that holds them, taken, and lets go of them by their numbers;
#   4. a game that asks for more than there is room for is refused, goes on, and step says so.
# The hash at tick 600 is written down here, so two machines that end GREEN made the same bodies.
# About fifteen seconds once the program is built. DUNIYA_BIN and DUNIYA_SHOW as in who-moved.sh.
GAME=pkg/cli/tools/made-game/src
. "$(dirname "$0")/answers.sh"
AT_600=89223ff847bd800d

echo "== 1. seen"
do_ load gym
holds "nothing is made yet, and the list says so" "r['things'] == 13 and r['game']['before_physics'] == ['throw', 'clear']"
do_ step 300
[ -n "${DUNIYA_SHOW:-}" ] || value "json.dumps([r['made'], r['game']])"
holds "step counts what was made and taken away" "r['made'] == {'made': 30, 'taken_away': 18, 'there': 12, 'newest': 'made/box-30', 'moved_left_out': 0}"
holds "and names the system that did each" "[(d['system'], d['did']) for d in r['game']['did']] == [('throw', 'made 30 bodies; gave a speed 30 times'), ('clear', 'took away 18 bodies')]"
do_ list
holds "list has the twelve after the level's thirteen, oldest first" "[t['name'] for t in r['things'][13:]] == ['made/' + ('box', 'ball', 'capsule')[i % 3] + '-' + str(i) for i in range(19, 31)] and r['made'] == {'there': 12, 'most': 128, 'ever': 30, 'left_out': 0}"
do_ show made/ball-28
holds "show says who made one, and when" "r['made_by'] == 'throw, in tick 280' and r['last_step']['game_did'] == ['throw: made it; gave a speed once']"
echo "\$ duniya show made/ball-1"
if out=$(timeout 60 "$BIN" show made/ball-1 --json 2>&1); then echo "   MISMATCH: a body that is gone was shown"; bad=$((bad + 1)); else echo "   yes: one that is gone is refused: $(printf '%s' "$out" | tr '\n' ' ' | cut -c1-400)"; fi
do_ look
holds "look has all of them in its report" "sum(t['name'].startswith('made/') for t in r['report']['things']) == 12"
do_ move made/ball-28 --to 0,3,0
do_ step 300
H=$(value "r['hash']")
holds "the hash at tick 600 is the one written down ($AT_600)" "r['hash'] == '$AT_600'"
do_ list
NAMES=$(value "json.dumps([t['name'] for t in r['things']])")

echo "== 2. again"
do_ rewind --to 0
do_ list
holds "at tick 0 none is there" "len(r['things']) == 13 and r['made'] is None"
do_ step 600
holds "the replay comes to the same hash" "r['hash'] == '$H' and r['same_as_first'] is True"
printf 'push made/ball-58 --by 0,90,0\nstep 50\n' > up.txt
do_ probe
do_ run up.txt --rollback
do_ rewind --to 450
do_ step 150
holds "and so from the middle, after ticks that were measured and a run that was put back" "r['hash'] == '$H'"
do_ tape-save made.tape
do_ session-new other
do_ tape-run made.tape --session other
holds "and so from the tape in another session" "r['hash'] == '$H' and r['same_as_saved'] is True"
do_ daemon-stop
do_ list
holds "the next daemon has the same things" "json.dumps([t['name'] for t in r['things']]) == '''$NAMES'''"

echo "== 3. swapped"
sed 's/^const KEEP: u64 = 12/const KEEP: u64 = 5/' game/src/game.blood > g.new && mv g.new game/src/game.blood
do_ swap
[ -n "${DUNIYA_SHOW:-}" ] || value "json.dumps(r)[:300]"
do_ step 1
holds "the new game takes away the seven too many by the numbers the old one kept" "r['made']['taken_away'] == 7 and r['made']['there'] == 5"
do_ step 199
AFTER=$(value "r['hash']")
do_ rewind --to 590
do_ step 210
holds "a rewind across the swap runs each game on its own ticks" "r['hash'] == '$AFTER'"

echo "== 4. no room"
sed -e 's/^const KEEP: u64 = 5/const KEEP: u64 = 500/' -e 's/^const EVERY: u64 = 10/const EVERY: u64 = 1/' game/src/game.blood > g.new && mv g.new game/src/game.blood
do_ swap
do_ step 200
[ -n "${DUNIYA_SHOW:-}" ] || value "json.dumps([r['made'], r['game'], len(r['moved'])])"
holds "the game stops at 128, and step says how often it was refused" "r['made']['there'] == 128 and 'was refused 77 bodies more' in r['game']['did'][0]['did']"
do_ list
holds "the list stays short and says what it leaves out" "len(r['things']) == 53 and r['made'] == {'there': 128, 'most': 128, 'ever': r['made']['ever'], 'left_out': 88}"
value "'bytes of that list: ' + str(len(json.dumps(r)))"

echo
if [ "$bad" = 0 ]; then echo "GREEN: what a game makes is seen, named, kept, taken back and swapped over; tick 600 is $AT_600"; else echo "RED: $bad did not hold"; exit 1; fi
