# Tests for my game

Asked as: test, tests, automatic test, unit test, test my game, regression, ci, assert, check that nothing broke, continuous integration

A test is a file of the same commands you type, one a line: what the hands do, and then what must be so. `game-state NAME --equals`, `--least` or `--most` refuses when it is not, and the file stops there with the line's number.

```text
# tests/gate.txt: whoever comes to the gate can open it, and it is up after four seconds.
step 460 --to gate
game-state opened --equals false
step 2 --press use
step 240
game-state opened --equals true
game-state gate --least 0.99
```

```sh
printf 'step 460 --to gate\ngame-state opened --equals false\nstep 2 --press use\nstep 240\ngame-state opened --equals true\ngame-state gate --least 0.99\n' > gate.txt
./duniya load --replace
./duniya run gate.txt --rollback   # says "lines": 6
```

**All of them, in a session of their own**, so that yours is left alone. This is `tests/all.sh`; it ends with an error when one does not hold, which is all that a build server wants to know:

```text
set -e
./duniya session-new tests
for t in tests/*.txt; do ./duniya load --replace --session tests >/dev/null; ./duniya run "$t" --session tests >/dev/null && echo "ok $t"; done
./duniya session-drop tests
```

A tick takes some millionths of a second to some thousandths, so a minute of play is tested in about a second.

**A whole play as a test:** play it once to its end, `tape-save tapes/whole.tape`, and after each change `tape-run tapes/whole.tape --anew --replace`, then the same questions. It says what came of the same hands in the new game. After a change of a rule the hands may miss what they met before: then it is played anew.

**Rules without a world:** a file `game/src/rules_tests.blood` with `test "three apples are one slot" { .. }` is Blood's own way; what a rule is given and answers is tested there without a tick.

**What can go wrong:** nobody tests how it looks. `look --view .. ` in the file makes the picture, and somebody has to open it. A test that has never failed proves nothing yet: break the rule once and see it say so.
