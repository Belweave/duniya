# Drive it for five minutes

Run `bin/duniya new --list` to see the starters. Try `bin/duniya new ../sky --like hop` for a jumping game or `bin/duniya new ../one --bare` for a single file. In the new folder run `./duniya load` and `./duniya look`.

The first half is in a terminal, the second from an agent. Nothing here opens a window or makes a sound; pictures are files.

This is the engine's plain test room, where every command can be tried. **To make a game of your own**, lit and walkable, run `bin/duniya new ../my-game`
and go on in that folder: its `AGENTS.md` has the way from there, step by step.

## Once

[Set it up](../skills/duniya/references/setup.md). Then, in the repository's folder:

```sh
export PATH="$PWD/bin:$PATH"
duniya
```

The last line prints a short page of the first commands. `duniya step --help` works for any of them.

## In a terminal

A test room with a floor, four walls, a ramp, five crates, a ball and a figure. A small sample game
pulls the loose things together and holds them off the floor.

```sh
duniya load gym --replace                        # --replace throws away what the session held
duniya list
duniya move gym/crate-1 --to 0,3,-4.5
duniya step 600                                  # ten seconds of the world, in about 20 ms
duniya look --view from:4,4,6:at:0.5,1.5,-1      # prints where the picture is: open the "plain" one
```

You should see the crates and the ball hanging at about the figure's height.

**Change the game while it runs.** In `game/src/game.blood` change `FLOAT_AT` from `1.5` to `4.0` and save. Then:

```sh
duniya swap                                      # builds it, tries it on a copy, puts it in
duniya step 600
duniya look --view from:4,4,6:at:0.5,1.5,-1
```

The same crates now hang above the walls. The world was not restarted.

**Go back, and forward the same way.**

```sh
duniya rewind --to 600
duniya step 600                                  # look for "same_as_first":true
```

The number after `state-hash` is the same as the first time. Put `FLOAT_AT` back to `1.5` when you are done.

**Do something wrong on purpose**: `duniya stpe 5`, or `duniya move gym/crate-9 --to 0,1,0`. The answer
should tell you what to do next.

## From an agent

In the repository's folder, once:

```sh
claude mcp add duniya -- "$PWD/bin/duniya" mcp
```

Then start `claude` in that folder and ask, in your own words, for something like:

> Using only the duniya tools: load the gym, stack two crates on top of each other near the figure,
> run it for five seconds, and show me a picture of what happened.

The stack will not stand: the sample game pulls every loose thing towards the middle, on purpose. The answers
say so: `load` names the game's systems, and `step` and `show` name the one that pushed each crate (`drift`),
how often and how hard. To see physics alone, ask for the same again with the game left out
(`duniya load gym --replace --without-game`): then the stack stands. `pkg/cli/tools/who-moved.sh` shows both.

What to watch for: does the agent find its way without being told how, does it say who moved the crates, and does
what it says match the picture?

`claude mcp remove duniya` takes it out again. `duniya daemon-stop` ends what is running. It also ends by itself after
fifteen minutes of nothing.
