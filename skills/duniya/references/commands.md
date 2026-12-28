# More commands

`duniya describe` lists them all, `duniya describe NAME --full` says everything about one. Add `--json` for one JSON answer.

**Views.** In a game of your own `look` is what the player sees, lit. In the test room it frames what can move. Or say where to stand, in either:

```sh
duniya look --view from:4,4,6:at:0.5,1.5,-1
```

The report marks each thing `seen`, `partly-hidden`, `hidden`, `outside` or `too-small`, with its dots, its box and what stands before it. Two files are written: one with numbered marks, one plain. Show people the plain one.

**The walker.** `step` holds its stick for you:

```sh
duniya step 60 --walk forward
duniya step 30 --jump
```

In a game of your own also `--run`, `--turn` and `--tilt` for the camera, `--use-it` for what a prompt offers, and `--to NAME` or `--to X,Z` to walk there, straight.

**What the kit has.** `duniya words` lists it, `duniya words lantern` says one with its fields. The words are read from the engine's own sources.

**A page.** `duniya page`, in a game's folder, makes `out/` + the game's name + ` page`: files for any web server, from any path. The answer has the size, the
browser it was tried in, a picture from that browser, and the line that shows it on this machine. With no browser here `--untried` makes it all the same, and says so.

**Tapes.** Save what happened, and play it on this machine or another. The hashes must agree. Play it in a session of its own, because a session that holds a changed world refuses:

```sh
duniya tape-save tapes/try-1.tape
duniya session-new replay
duniya tape-run tapes/try-1.tape --every 100 --session replay
```

**All or nothing.** A file of command lines, one a line, without the word `duniya`. If one is refused, the world is put back:

```sh
printf 'move gym/crate-1 --to 0,3,-4.5\nstep 60\n' > drop-crate.txt
duniya run drop-crate.txt --rollback
```

**What a frame costs.** `duniya film out/f.mp4 --ticks 120` says it in `cost`, by the chip's own clock; `measure` is only the world's.

**Speed.** `duniya probe` is a quick guess, `duniya measure` a proper one. Say which machine a number came from, and what else it was doing.
