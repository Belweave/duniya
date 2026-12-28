# What works today, and what does not

Duniya is early pre-alpha. This page has what can be run, each with the command that shows it, and what is not built. Run the
commands from the repository's root, after [setting up](../skills/duniya/references/setup.md).

Two kinds of machine have run it: a MacBook Air M3 with macOS 27, and an Intel laptop (Haswell) with x86-64 Linux, which draws with a
software renderer. Numbers are of the MacBook unless they say otherwise, and it was seldom quiet.

## What works

**The world and its commands**

| What | Shown by |
|---|---|
| A world of physics stepped 60 times a second. A tape of 10,000 ticks gives the same 100 of 100 state hashes on both machines | `pkg/sim/tools/same.sh` |
| The same through the program itself: a tape recorded by commands, with 11 edits in it, replayed by two daemons | `pkg/cli/tools/same.sh` |
| Load, step, look at, change, save, rewind and replay a world from a command line, each session a world of its own | [the drive](drive.md), or `pkg/cli/tools/drive.sh` |
| The same commands for an agent, over MCP: 14 tools, and `call` for the rest. Tried with Claude Code and with a plain client | `duniya mcp`, with [the skill](../skills/duniya/SKILL.md) |
| Every answer is a receipt: what changed, what proves it, what was not checked. An answer says what the game did apart from what physics did | `pkg/cli/tools/who-moved.sh` |
| One definition a command. The help, the guide and the MCP schema are made from it | `duniya lint`, `pkg/cli/tools/one.sh` |
| An agent's own eyes: a picture, and a report counted from its dots of what is seen, hidden, and behind what | `duniya look`, `pkg/sense/tools/try.sh` |

**The game half**

| What | Shown by |
|---|---|
| New game code goes into the running world, which keeps its state. The call took 505 ms at the median and 793 at worst with other builds running; an overloaded machine took 1.0 to 1.4 seconds, the Linux laptop about 0.7 to 0.9 | `duniya swap`, `pkg/play/tools/try.sh` |
| Code that does not build, or fails on a copy of the world, is refused, and nothing changes | `pkg/live/tools/try.sh` |
| A game can make boxes, balls and capsules while it runs, 128 at once | `pkg/cli/tools/made.sh` |
| Scripts written as one table, checked by the compiler, saved with the world, and edited while they run | `blood test pkg/script`, [its page](../pkg/script/README.md) |
| Walkers with steps, slopes, moving ground and water; water that rises and falls; contacts and sensors told as events | `blood test pkg/sim pkg/phys` |

**A room to walk in** (macOS)

| What | Shown by |
|---|---|
| A grey test room in a window, with keys and mouse or a gamepad, and a camera that stays out of the walls. A real gamepad and its rumble were not tried | `pkg/walk/tools/walk.sh` |
| Every session is a tape, and plays again tick for tick | `pkg/walk/tools/walk.sh --replay` |
| A figure that walks by motion matching over open motion data, its feet held to the ground. In a turn right about at a run both feet leave the ground for a quarter of a second | `pkg/walk/tools/clips.sh` once, then `walk.sh` |
| One grey scene that takes the picture and the figure from the player and gives them back with no cut. Whoever skips it has the world of whoever watched, held by hashes on both machines. Nobody has yet judged it with a pad in the hand | `pkg/walk/tools/scene.sh`, after `clips.sh` |
| The room as an app that needs no Duniya: 9.6 MB, 5.1 as a zip. It plays tapes with no window to the same hashes. Its window was never opened by hand. Command-Q and the Dock's Quit are tested without a window only, and it is not signed for other Macs | `pkg/walk/tools/ship.sh` |

**Pictures**

| What | Shown by |
|---|---|
| A small renderer that draws the same scene to the same bytes, with a depth and an id for every dot | `pkg/gfx/tools/look.sh` |
| A deferred frame, off screen: many lamps, shadowed spots, fog, a wet mirror, rain, glass, and MetalFX's upscale. 8.12 ms a frame of its 12.7 on a quiet machine, over a short run. No window uses it | `pkg/gfx/tools/frame.sh` |

`tools/check.sh` runs most of this, with the tests, and says what it left out. The window is never in it.

## What does not

- **There is no playable game**, and no finished picture. The rooms are grey test boxes.
- **No sound** of any kind.
- **No story**, and no scene but the grey one: no acting, no faces, no cutscene editor. A script cannot yet do more than the game's own actions.
- **No aiming, no cover, no other people**, and nothing that thinks.
- **No faces, skin, hair or cloth.** The figure is one body in one set of clothes.
- **No baked light, no sun in the deferred frame**, and no light that bounces.
- **No assets of your own.** Levels are functions in Blood, and there is no importer for models, motion, pictures or sound.
- **No saves** but tapes.
- **No Windows and no console.** On Linux there is no window.
- **`--host`**, to drive a daemon on another machine, is refused.
- **No multiplayer yet.** A world has one player and nothing goes over a network. The engine is being kept ready for it.
- Open worlds are not what Duniya is for.

The [design](design/) describes much that is not built. Each chapter says so where it matters.
