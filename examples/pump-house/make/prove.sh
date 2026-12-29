#!/bin/sh
# Plays the whole game by its inputs, from the first tick to behind the ending, saves the tape, and plays the tape twice, each time in a new world.
# Run it in the game's folder. It opens no window and makes no sound, and drops what the session `main` held.
# A new tape wants new hashes, with their reason: `tools/games.py --record pump-house --why "..."` in the engine's folder.
set -e
s() { duniya step "$@" --json | grep -oE '"told":\[[^]]*\]|"code":"[^"]*"' | grep -v '\[\]' || true; }
tap() { s 2 --press torch; s 2; }          # a held button is pressed once: let go of it before the next press
duniya load --replace >/dev/null
# The opening; the first lamp; and then in the watchman's way until he has them.
s 570; s 285 --to -3.4,-6.9; s 6 --tilt 4; tap; s 94; tap; s 6 --tilt -4; s 230 --to 0.8,-7.0; s 1404
# Behind his back down the stairs, through the arch at a run, the second lamp, the latch.
s 340; s 330 --to -5.6,-5.7; s 75 --to -6.9,-4.4; s 60 --to -6.9,-2.95; s 135 --to -2.6,-2.95; s 180 --hold run --to 6.9,-2.95
s 260 --to 7.8,1.6; s 70 --to 8.0,2.4; s 6 --tilt 5; tap; s 98; tap; s 5 --tilt -5; s 330 --to 7.7,-3.2; s 150 --to 7.0,-5.9; s 60 --press Use; s 190 --to 7.9,-2.0; s 960
# While he is in his hut: the wheel. Then over the raft to the third lamp, and the ending.
s 170 --to 7.3,-6.2; s 110 --to 5,-6.3; s 440 --to -5.8,-6.0; s 60 --to -6.9,-5.2; s 240 --to -7.0,0.6; s 90 --to -8.5,0.8; s 40 --press Use
s 260 --to -7.0,-4.8; s 290 --to 0,-5.4; s 110 --to 0,-3.2; s 160; s 200 --to 0,1.6; s 40; s 6 --tilt 6; tap; s 96; tap; s 780
duniya tape-save tapes/whole-game.tape | grep state-hash
for n in one two; do
  duniya session-new $n >/dev/null 2>&1 || true
  duniya tape-run tapes/whole-game.tape --session $n --replace | grep -oE '"to_tick":[0-9]*,"hash":"[0-9a-f]*"|"same_as_saved":[a-z]*'
done
