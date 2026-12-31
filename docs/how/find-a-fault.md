# My game does something wrong: find out why

Asked as: bug, debug, debugger, find a bug, print, log, console, breakpoint, something is wrong, falls through the floor, crash, it does not work

There is no `print` and no debugger that stops. There is something better: what happened can be gone back to, as often as you like, and it happens again to the last bit. So look for the tick, and then for the reason.

```sh
./duniya step 400 --to gate
./duniya step 2 --press use
./duniya step 60
./duniya game-state
./duniya rewind --to 400
./duniya game-state opened --equals false
./duniya step 62   # says "same_as_first": true
./duniya game-state opened --equals true
```

1. **Make it happen, and keep it.** By `step` with what the hands do; or somebody plays it, `./duniya play`, and the tape is there: `./duniya session-new again`, `./duniya tape-run .duniya/play/session.tape --session again`. `./duniya tape-save tapes/fault.tape` keeps it for good.
2. **Find the tick.** `rewind --to 200`, look, `step 100`, look: halve what is left each time. Ten looks find one tick among a thousand.
3. **Ask what the game thinks** there: `game-state`, or `game-state boss.phase`. Ask what is there: `show NAME`, `list`, and `look --view above`.
4. **Something you want to know is not in it?** Give `State` a field for it, `seen: str = ""`, and write it where you wonder: `g.seen = "far $far, left ${b.left}"`. That is your `print`, and it is kept for every tick.
5. **Change the code, and play the same again:** `./duniya tape-run tapes/fault.tape --anew --replace`. The same hands on the new game.

| What you see | Look here |
|---|---|
| nothing changed after an edit | the answer of `swap`: is what you changed under `new`? |
| the crate moves by itself | `step` says under `game` which system pushed what, how often |
| a word, a lamp or a sound is not there | `look`: what is said of something by a name that nothing has |
| one falls through the floor, or gets stuck | `./duniya roam` goes everywhere by itself, and gives a tape of each place. A floor as thin as paper is the usual reason: half a metre costs nothing |
| the tick stops, `nobody-here` | the game asks for the player in a level that has none |
| it differs from run to run | it cannot: the same tape is the same game. What differs is what the hands did |

**What can go wrong:** you mend what you see and not what did it. Before a mend, make it a test that fails: [test-my-game.md](test-my-game.md). A fault that is ours and not yours: send the tape.
