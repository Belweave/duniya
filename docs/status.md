# What works today, and what does not

Duniya is early pre-alpha. This page has what can be run, each with the command that shows it, and what is not built. Run the
commands from the repository's root, after [setting up](../skills/duniya/references/setup.md).

**The shortest way in:** `bin/duniya new ../my-game`, and that folder's `AGENTS.md`.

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
| The same commands for an agent, over MCP: 15 tools, and `call` for the rest. Tried with Claude Code and with a plain client | `duniya mcp`, with [the skill](../skills/duniya/SKILL.md) |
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
| A mesh of where a walker can stand, with ways, rays and steering; and a hunter that sees or hears a player, goes after them, searches, gives up and goes home. Nobody has met one with a pad in the hand | `blood test pkg/nav pkg/mind`, `pkg/mind/tools/picture.py OUT.png` |

**A game of your own**

| What | Shown by |
|---|---|
| One command makes a folder with a small game that runs at once: a yard at night, somebody who walks in it by the engine's own mover, camera and figure, lamps and a lit window, rain, steam, a gate, a prompt, a line of words, steps that are heard, a pause menu. Its level, light and rules are three short files. It needs no clips of anybody's motion: the engine makes a figure that walks and runs by rule (Apple M4) | `duniya new ../my-game`; all of it, as a stranger would do it: `pkg/kit/tools/try.sh` |
| Other people in the level, in their own colours, who find the way round walls, crates, shut gates and each other. One can hunt: a round, sight, hearing, a search, a catch, all as numbers that a swap changes while they walk. `step` and `look` say what each does (Apple M4) | `python3 pkg/kit/tools/life.py`; a new folder's `MORE.md` |
| The player and everybody else in clothes, by the same words in the level: a long coat, a raincoat with its hood up or down, a jacket, a shirt, a skirt, boots, caps and hats, a diver's helmet, a scarf, a pack; each in its colour and of cloth, oilskin, leather or brass. One skin on the skeleton, some 14,000 to 17,000 triangles a person; a skirt that goes over both legs, held by a test at every phase of a walk and a run. With the player and eight more the slowest frame of a hundred took 8.6 to 8.7 ms of the chip, and 8.1 to 8.6 when they were capsules; the processor's part is some 30 us a person (Apple M4, a yard in the rain, 1920×1200) | `blood test pkg/stage -k coat`; `player:` in a new game's `level.blood` |
| Water that the game raises and drains, with what is loose floating up; questions to the world: what is between, who is seen from where, what the torch and a lamp shine on; somebody put elsewhere at once with no smear | the same |
| A look for each water (`kit.DARK_WATER` for a night), wheels and hatches that turn about any line, a lamp that is dark until the game says so, a wait of its own at each stop of a round; `game-state` says what the game remembers | `blood test pkg/stage pkg/kit`, `pkg/kit/tools/try.sh` |
| Lamps that turn, are carried or go where the game says, with their shadow, beam and hum; a scene at the start that glides to the player with no cut, and skipped ends in the same world | the same |
| Sounds of a game's own from WAV files: once at a place, or a loop at a place, on a thing or everywhere, turned up and down by the game. They go into the app. Nobody has listened | the same, `duniya listen` |
| `look` gives what the player sees, lit, small, with full-size cuts of the places asked for, and says how dark it is, what is burnt out and whether the player can be made out (macOS; elsewhere it says that it is not lit). From a changed lamp to a written picture took 0.9 s with the daemon warm, of it 0.5 the compiler and 0.3 the picture, and 2.5 s with no daemon, no image and an empty cache of the compiler (Apple M4, quiet; the program `duniya` itself was built) | `duniya look --cut gate` |
| A changed level cannot be put into a running world, and `swap` says so: the place is begun anew with the player where they stood, and the tape of the old one is kept | `duniya swap` |
| The game in a window that takes edits while one plays, and the same loop with no window and no sound. The window was never opened by hand | `duniya play`, `duniya play --unseen FILE` |
| A short silent film of the last ticks, with `ffmpeg`; and what they sound like, by numbers and a picture | `duniya film`, `duniya listen` |
| The game as an app of 9.4 MB in about half a minute, which draws its first picture in an empty home and plays a tape to the same hash. Its window was never opened by hand, and it is not signed for other Macs | `duniya app --tape FILE` |

**The engine's test room to walk in** (macOS)

| What | Shown by |
|---|---|
| A grey test room in a window, with keys and mouse or a gamepad, and a camera that stays out of the walls, a prompt, and a pause menu that leaves no mark on the tape. The menu was never used by hand. A real gamepad and its rumble were not tried | `pkg/walk/tools/walk.sh` |
| That room by the deferred frame: five lamps with shadows, a torch in the hand, shade where things touch. With no window, 5 of 3,597 frames came late over a minute on a quiet M3. It was played in the window before its last parts came: shade, soft shadows and occlusion are seen only in pictures and a film taken off screen | `pkg/walk/tools/walk.sh`; with no window, `--script FILE --shots T,T` and `--pace` |
| Every session is a tape, and plays again tick for tick | `pkg/walk/tools/walk.sh --replay` |
| A figure that walks by motion matching over open motion data, its feet held to the ground: a walk at a person's pace, a run, a turn right about that plants a foot, and a head that turns to what is looked at | `pkg/walk/tools/clips.sh` once, then `walk.sh` |
| One grey scene that takes the picture and the figure from the player and gives them back with no cut. Whoever skips it has the world of whoever watched, held by hashes on both machines. Nobody has yet judged it with a pad in the hand | `pkg/walk/tools/scene.sh`, after `clips.sh` |
| The room as an app that needs no Duniya: 9.9 MB, 5.2 as a zip. It plays tapes with no window to the same hashes. Its window was never opened by hand. Command-Q and the Dock's Quit are tested without a window only, and it is not signed for other Macs | `pkg/walk/tools/ship.sh` |
| The room in a browser: a folder for any plain web server, 6.2 MB, 3.0 gzipped. It plays tapes to the native hashes, and keys, mouse and a pad were tried with made-up events. Run in Brave with no window only; Safari and Firefox were not tried. No sound | `pkg/walk/tools/page.sh`; `page.sh --look` to play it |

**Things that somebody brings**

| What | Shown by |
|---|---|
| A GLB file is read as plain data: meshes, materials, pictures, skeleton, clips, morphs, with a warning for all that is left behind. Tried on 14 files; 400 damaged ones a seed do no harm | `blood test pkg/glb`, [its page](../pkg/glb/README.md) |
| A judge says what is wrong with its shape: a wrong unit, bodies inside out, holes, flicker. A picture of it from the front and the back in good light, as a level shows it, on macOS | `pkg/glb/tools/look-at.sh FILE.glb --picture OUT.png` |
| A new game stands a model of its own folder in one line, for good, loose or only seen, and a figure moves on the spot by its clip. `swap` takes a changed file, `show` says its shape and why, a tape refuses other models, the app carries them. Tried with models made in code, on an Apple M4, and in no window | `kit.model(..)`, `duniya guide models`, `pkg/kit/tools/try.sh` |
| It stands in a level by one line: with its pictures, bumps, metal, holes and glass, a shape to bump into that is chosen by a rule and said, and a weight. A tape with a pushed one plays again to the same hash. Apple M4 only; seen in pictures, and in a window by nobody | `pkg/walk/tools/walk.sh --with FILE.glb`, ["Bring a model"](../pkg/props/README.md#bring-a-model) |
| A figure of a GLB moves by its own clips, bent on the chip, with light and shadow following, and goes over from one clip into the next. Seen in pictures only, on an Apple M4 | `pkg/glb/tools/look-at.sh FILE.glb --picture OUT.png --clip NAME` |

**Pictures**

| What | Shown by |
|---|---|
| A new game can be as rich as the stall, in plain values: 16 stuffs that are painted by rule, turned, bent and hanging shapes, signs with words, windows, lanterns that sway with their lamps, awnings, smoke, steam, fire, sparks, dust, rain, a grade, a glare, and looks that turn into one another. The corner of a street, 145 lines of the words that a new game's folder names, takes 9.6 ms a frame and 10.2 for the 99th of 100 (Apple M3, quiet, 1920×1200 from 1280×800). Rain and snow stop at what is large, still and overhead, 48 pieces at most; they fall through what moves. | `pkg/kit/tools/corner.py`; nine recipes, `pkg/kit/tools/recipes.py`; `duniya words` |
| A game of one's own as a page for a browser, by one command: 5.4 MB, 2.1 gzipped, from any folder of any web server. It plays a tape to the hash of the Mac, and its picture of the same tick is 1.9 of 255 apart in the mean. At 1920×1200 it kept the browser's 60 frames a second; with no rate one followed the other after 8.0 ms, 9.4 for the 99th of 100 (Chrome 159 with no window, Apple M3). Safari and Firefox were not tried. No sound, no touch | `duniya page`; `pkg/kit/tools/corner.py --page --times` |
| A small renderer that draws the same scene to the same bytes, with a depth and an id for every dot | `pkg/gfx/tools/look.sh` |
| A deferred frame: many lamps, shadowed spots, fog, a wet mirror that holds still, rain, glass, contact shade, soft shadows, occlusion, bloom, a grade, signs lit by a picture, light through cloth, and MetalFX's upscale, or our own where there is no Metal. 10.24 ms a frame of its 13.5 on a quiet machine, over a short run. The grey room's window uses it | `pkg/gfx/tools/frame.sh` |
| Shapes, surfaces and effects by rule, with no artist: brick to cloth, and fire, smoke, steam, sparks, dust, snow, fireflies, mist, rain. Looked at in stills and on a Mac only | `pkg/scenery/tools/page.sh`, [its page](../pkg/scenery/README.md) |
| A rich little scene at 60 frames a second: the ramen stall, 1920×1200 from 1280×800, 10.27 ms for the 99th of 100 frames, over ten seconds and with no window. Quality in four fixed steps | `tools/quiet.sh run out/ramen pace`, [its page](../examples/ramen/README.md) |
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

- **There is no finished game.** What `duniya new` makes is a beginning.
- **No recorded sound of the engine's own, no music, no speech.** Its few sounds are stand-ins made by rule, and nobody has listened to them. A game brings its own as WAV files, whole in memory: nothing is streamed. Sound comes out on macOS only.
- **No story**: no acting, no faces, no cutscene editor. A scene moves the picture and the figures and says lines.
- **No aiming and no cover.** Those who hunt know no posts, do not agree with one another and open no doors; nobody can be fought or talked to.
- **No faces that move, no skin or hair that light goes into, no cloth that is simulated.** Everybody has one body and one face, made by rule. A coat hangs by a rule, picture by picture: no wind moves it, it knows nothing of arms, walls or other people, and on a high step it stands out over the knee like a tent. The grey room's figure is still made of capsules.
- **No baked light, no sun in the deferred frame**, and no light that bounces.
- **A brought model stands, is pushed, or plays its clips on the spot.** Its morphs do not move, and its varnish, sheen and the shade a picture holds are not shown. Levels are plain values in a game's own code. There is
  no `bring` command, and no importer for FBX or single pictures. A WAV file can be read, by code.
- **No saves** but tapes, and one place in a game: there is no way from one level to another.
- **No Windows and no console.** On Linux there is no window, no lit picture and no app: a game's rules, its tapes and a plain `look` are to work there, and the new game was not yet tried there.
- **`--host`**, to drive a daemon on another machine, is refused.
- **No multiplayer yet.** A world can have many players, and a session for 2 to 8 of them is proved over a pretend line. There is no transport, nobody can
  leave or join a match that runs, and nobody has played one. The commands steer the first player only.
- Open worlds are not what Duniya is for.

The [design](design/) describes much that is not built. Each chapter says so where it matters.
