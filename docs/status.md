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
| A world for many players: up to 128 seats, joined and left by the tape. After going back 8 ticks at every one of 10,000, and among sixteen worlds at once on many threads, the hashes are those of one run straight through (Apple M4) | `MANY_FULL=1 blood test --release pkg/sim -k "field of" --timeout 900` |
| 2, 4 and 8 players over a pretend line of 200 ms that loses a fifth of all messages: every world ends as the one that had the true inputs from the start. What differs first is named (Apple M4) | `NET_FULL=1 blood test --release pkg/net -k "over a bad line" --show-output`, [its page](../pkg/net/README.md) |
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
| A mesh of where a walker can stand, with ways, rays and steering; and one hunter that sees or hears a player, goes after them, searches, gives up and goes home. It hunts in a test of the grey gym only: the room to walk in has nobody in it yet, and nobody has met it with a pad in the hand. Run on an Apple M4 only | `blood test pkg/nav pkg/mind`, `pkg/mind/tools/picture.py OUT.png` |

**A room to walk in** (macOS)

| What | Shown by |
|---|---|
| A grey test room in a window, with keys and mouse or a gamepad, and a camera that stays out of the walls, a prompt, and a pause menu that leaves no mark on the tape. The menu was never used by hand. A real gamepad and its rumble were not tried | `pkg/walk/tools/walk.sh` |
| That room by the deferred frame: five lamps with shadows, a torch in the hand, shade where things touch. With no window, 5 of 3,597 frames came late over a minute on a quiet M3. It was played in the window before its last parts came: shade, soft shadows and occlusion are seen only in pictures and a film taken off screen | `pkg/walk/tools/walk.sh`; with no window, `--script FILE --shots T,T` and `--pace` |
| Every session is a tape, and plays again tick for tick | `pkg/walk/tools/walk.sh --replay` |
| A figure that walks by motion matching over open motion data, its feet held to the ground: a walk at a person's pace, a run, a turn right about that plants a foot, and a head that turns to what is looked at | `pkg/walk/tools/clips.sh` once, then `walk.sh` |
| One grey scene that takes the picture and the figure from the player and gives them back with no cut. Whoever skips it has the world of whoever watched, held by hashes on both machines. Nobody has yet judged it with a pad in the hand | `pkg/walk/tools/scene.sh`, after `clips.sh` |
| The room as an app that needs no Duniya: 9.9 MB, 5.2 as a zip. It plays tapes with no window to the same hashes. Its window was never opened by hand. Command-Q and the Dock's Quit are tested without a window only, and it is not signed for other Macs | `pkg/walk/tools/ship.sh` |

**Things that somebody brings**

| What | Shown by |
|---|---|
| A GLB file is read as plain data: meshes, materials, pictures, skeleton, clips, morphs, with a warning for all that is left behind. Tried on 14 files; 400 damaged ones a seed do no harm. No level can use one yet | `blood test pkg/glb`, [its page](../pkg/glb/README.md) |
| A judge says what is wrong with its shape: a wrong unit, bodies inside out, holes, flicker. A picture of it from the front and the back, on macOS | `pkg/glb/tools/look-at.sh FILE.glb --picture OUT.png` |

**Pictures**

| What | Shown by |
|---|---|
| A small renderer that draws the same scene to the same bytes, with a depth and an id for every dot | `pkg/gfx/tools/look.sh` |
| A deferred frame: many lamps, shadowed spots, fog, a wet mirror, rain, glass, contact shade, soft shadows, occlusion, and MetalFX's upscale. 9.72 ms a frame of its 13.5 on a quiet machine, over a short run. The grey room's window uses it | `pkg/gfx/tools/frame.sh` |
| Subtitles timed by the tick, a prompt and a pause menu, in Latin, Greek and Cyrillic letters, and a judge that finds what a player could not read. Both renderers draw them, and the grey room uses them. Looked at off screen on an Apple M4; nobody has yet seen them in a window | `blood test pkg/text pkg/gfx`, `pkg/walk/tools/walk.sh --script FILE --shots T,T --menu 0` |

**Sound**

| What | Shown by |
|---|---|
| A mixer: up to 512 voices with places, 64 of them mixed, buses, ducking, rooms that ring, walls that muffle. The same samples to the bit however time is cut, and never a click or a clipped top in the tests | `blood test pkg/sound`, [its page](../pkg/sound/README.md) |
| What is wrong with a sound, said without hearing it: loudness, peaks, clicks, clipping, silences, and a picture of it | `pkg/sound/tools/listen.sh FILE.wav` |
| A way to a Mac's loudspeaker that never waits. It was opened with silence only | `blood test pkg/host` |
| The grey room is heard: a step when the figure puts a foot down, by its speed and by what it stands on; a gate that groans; lamps that hum; a low room that rings; walls that muffle. All of it made in code. A tape gives the same hashes with it, and it can be judged with no device | `pkg/walk/tools/walk.sh`, `--quiet` for none; `walk.sh --listen FILE.tape` |

Nobody has listened to any of it. The Mac's output was opened by the room with zeros only, and missed none of them in 25 seconds of play on a busy Apple M4.

`tools/check.sh` runs most of this, with the tests, and says what it left out. The window is never in it.

## What does not

- **There is no playable game**, and no finished picture. The rooms are grey test boxes.
- **No recorded sound, no music, no speech.** The grey room's few sounds are stand-ins made by rule. Nothing is streamed, and no enemy hears. Sound comes out on macOS only.
- **No story**, and no scene but the grey one: no acting, no faces, no cutscene editor. A script cannot yet do more than the game's own actions.
- **No aiming, no cover, no other people** where you can meet them: the one hunter lives in a test.
- **No faces, skin, hair or cloth.** The figure is one body in one set of clothes.
- **No baked light, no sun in the deferred frame**, and no light that bounces.
- **No assets of your own in a level.** Levels are functions in Blood. A GLB model can be read, judged and drawn by itself, and nothing puts it into a world. There is
  no `bring` command, and no importer for FBX or single pictures. A WAV file can be read, by code.
- **No saves** but tapes.
- **No Windows and no console.** On Linux there is no window.
- **`--host`**, to drive a daemon on another machine, is refused.
- **No multiplayer yet.** A world can have many players, and a session for 2 to 8 of them is proved over a pretend line. There is no transport, nobody can
  leave or join a match that runs, and nobody has played one. The commands steer the first player only.
- Open worlds are not what Duniya is for.

The [design](design/) describes much that is not built. Each chapter says so where it matters.
