#!/bin/sh
# Who moved it? An agent stacks two crates beside the figure in the gym, and the stack flies apart. This does
# the same with nothing but the program's own commands, and holds the answers to saying whose doing it was:
#   1. with the project's game: `load` names its systems, `step` and `show` name the one that moved the crates;
#   2. the same edits and steps with the game left out (`load gym --without-game`): the stack stands, no answer
#      names a system, and that holds after a rewind, on the world's tape and in the next daemon.
# It works in a temporary project with a copy of game/, leaves nothing running, and ends GREEN or RED (exit 1).
# About ten seconds once the program is built.
#
#   pkg/cli/tools/who-moved.sh                 build bin/duniya, then run it
#   DUNIYA_BIN=path pkg/cli/tools/who-moved.sh   use that program, without building
#   DUNIYA_SHOW=1 ...                          print every answer whole
GAME=game/src
. "$(dirname "$0")/answers.sh"
# The same edits both times: one crate on the floor a metre and a half from the figure, one on top of it.
stack() {
    do_ move gym/crate-4 --to 1.5,0.3,0
    do_ move gym/crate-5 --to 1.5,0.9,0
}
stands() { holds "$1" "(lambda p: abs(p['x'] - 1.5) < 0.01 and abs(p['y'] - 0.9) < 0.01 and abs(p['z']) < 0.01)(r['position'])"; }

echo "== 1. with the game"
do_ load gym
holds "load says a game runs and names its systems, before physics and after" "r['game']['runs'] and r['game']['before_physics'] == ['hand_over', 'drift'] and r['game']['after_physics'] == ['notice']"
stack
do_ step 120
[ -n "${DUNIYA_SHOW:-}" ] || value "json.dumps(r['game'])"
holds "both crates went more than half a metre" "all(m['distance_m'] > 0.5 for m in r['moved'] if m['name'] in ('gym/crate-4', 'gym/crate-5')) and game('gym/crate-4') is not None and game('gym/crate-5') is not None"
holds "step names drift, and nothing else, as what the game did to each" "game('gym/crate-4') == ['drift'] and game('gym/crate-5') == ['drift']"
holds "step says how much drift pushed" "any(d['system'] == 'drift' and d['things'] == 6 and 'pushed ' in d['did'] and 'kg m/s' in d['did'] for d in r['game']['did'])"
holds "the most affected are three, and the rest are counted" "len(r['game']['most']) == 3 and r['game']['left_out'] == 4"
holds "the system that only listens is said to have done nothing" "r['game']['idle'] == ['notice']"
STEP=$(value "json.dumps(r['game'], sort_keys=True)")
do_ show gym/crate-5
holds "show says the same of the one crate" "len(r['last_step']['game_did']) == 1 and r['last_step']['game_did'][0].startswith('drift: pushed ')"
do_ show gym/ramp
holds "show says the game did nothing to the ramp" "r['last_step']['game_did'] == []"
do_ rewind --to 0
do_ step 120
holds "after a rewind the same ticks give the same report" "json.dumps(r['game'], sort_keys=True) == '''$STEP''' and r['same_as_first'] is True"

echo "== 2. the game left out"
do_ load gym --replace --without-game
holds "load says the game is left out" "not r['game']['runs'] and r['game']['says'].startswith('left out') and r['image'] is None"
stack
do_ step 120
holds "neither crate moved from where physics let it settle" "game('gym/crate-4') is None and game('gym/crate-5') is None"
holds "no system is named for anything that moved, and step says why" "all(m['game'] == [] for m in r['moved']) and r['game']['did'] == [] and r['game']['state'].startswith('left out')"
H=$(value "r['hash']")
do_ show gym/crate-5
stands "the upper crate stands on the lower one"
do_ rewind --to 60
do_ step 60
holds "the same hash again after a rewind, still without the game" "r['hash'] == '$H' and r['game']['state'].startswith('left out')"
do_ tape-save bare.tape
do_ session-new other
do_ tape-run bare.tape --session other
holds "its tape is played without the game, to the same hash" "r['hash'] == '$H' and r['game'].startswith('left out')"
do_ daemon-stop
do_ show gym/crate-5
stands "the next daemon has the same stack"
do_ step 1
holds "and still no game" "r['game']['state'].startswith('left out')"

echo
if [ "$bad" = 0 ]; then echo "GREEN: with the game every answer names drift; without it the stack stands"; else echo "RED: $bad did not hold"; exit 1; fi
