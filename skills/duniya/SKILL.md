---
name: duniya
description: Set up and drive Duniya, a game engine written in Blood that agents work through one `duniya` program (command line, daemon and MCP server). Use when a task mentions Duniya or the `duniya` command, touches a folder holding a `duniya.project` file, or asks to load a level, step or rewind a game world, look at it, push or move things in it, or change game code while it runs.
---

# Duniya

A world stepped sixty times a second, the same way every time. You change it with commands, let ticks pass, look, and go back. **Early pre-alpha:** there is a grey test room (`gym`), which is silent, and no playable game. A person can walk about in another, lit room that is heard, on a Mac: `pkg/walk/tools/walk.sh` opens a window.

## Set up

If `duniya` is not there yet, read [references/setup.md](references/setup.md). It says what to ask the person first.
If you have MCP tools named `duniya`, use them. If not, use the command line in the project's folder. They are the same commands.

```sh
claude mcp add duniya -- "$PWD/bin/duniya" mcp     # once, in the project's folder
```

## The loop

```sh
duniya load gym                      # a floor, walls, a ramp, five crates, a ball, a walker
duniya list                          # the names, and where each thing is
duniya push gym/ball --by 0,0,-40    # or: duniya move gym/crate-1 --to 0,3,-4.5
duniya step 120                      # two seconds
duniya look                          # a picture, and a report counted from its dots
```

Over MCP the same step is the tool `step` with `{"n":120}`, and `look` hands you the picture itself.

- **Read `not checked` in every answer.** It says what the answer does not prove. Pass it on when you report.
- **Nothing moves until you `step`.** `move` and `push` change the world at once, and the rest reacts in the ticks after.
- **Look before you say how something looks.** `list` and `show` give numbers, `look` gives the picture. Open it.
- **A refusal tells you what to do.** It has a code, what was wrong, and `next`. Do that, do not guess.
- **`duniya step --help`** works for every command, and `duniya guide` is the whole manual. Trust them over this page.

## Go back

```sh
duniya rewind --to 0
duniya step 120                      # "same_as_first":true, when nothing on the tape changed
```

The tape is kept, so stepping replays it. A new edit, or `step --fresh`, starts another future from there.
To compare two ideas, give each its own session. Every command takes `--session`.

```sh
duniya session-new try-1
duniya load gym --session try-1
duniya step 600 --session try-1
duniya session-drop try-1            # cannot be taken back: only drop what you made
```

`load` over a world you have already changed is refused. Make a session, or pass `--replace` if you are sure nobody needs it.

## Change the game while it runs

The sample game is `game/src/game.blood`. Edit it, then:

```sh
duniya swap                          # builds it, tries it on a copy of the world, puts it in
duniya step 600
duniya look
```

The world is not restarted. If the new code does not build, or fails on the copy, nothing changes and the old code still runs.
Blood is new, so do not write it from memory: run `blood guide` first, and `blood show NAME` before you use a name.

**Things drift toward the middle and float.** That is the sample game (`drift`), not a fault in physics. `step` and `show` name it, and `duniya load gym --without-game` leaves it out.

## When you finish

Say what you changed, the tick and the state hash, what you saw in the picture, and what nobody checked.
`duniya daemon-stop` ends the daemon. It also ends by itself after fifteen quiet minutes, and sessions come back with the next one.

More: [references/commands.md](references/commands.md) has saving tapes, views, scripts and timing.
