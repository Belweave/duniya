# More commands

`duniya describe` lists them all, `duniya describe NAME --full` says everything about one. Add `--json` for one JSON answer.

**Views.** `look` frames the whole level unless you say where to stand:

```sh
duniya look --view from:4,4,6:at:0.5,1.5,-1
```

The report marks each thing `seen`, `partly-hidden`, `hidden`, `outside` or `too-small`, with its dots, its box and what stands before it. Two files are written: one with numbered marks, one plain. Show people the plain one.

**The walker.** `step` holds its stick for you:

```sh
duniya step 60 --walk forward
duniya step 30 --jump
```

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

**Speed.** `duniya probe` is a quick guess, `duniya measure` a proper one. Say which machine a number came from, and what else it was doing.
