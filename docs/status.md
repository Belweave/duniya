# What works today, and what does not

Duniya is early pre-alpha. This page has what can be run, each with a command that shows it, and what is not built. Run the commands from the repository's root. Numbers were taken in December 2026 on a MacBook Air M3 or an Apple M4, seldom quiet, unless they say otherwise.

`duniya doctor` checks an installation. **The shortest way in:** `bin/duniya new ../my-game`, and that folder's `AGENTS.md`.

## What works

**The world**

| What | Shown by |
|---|---|
| Physics stepped 60 times a second, the same bit for bit on arm64 macOS and x86-64 Linux | `pkg/sim/tools/same.sh` |
| Load, step, look, change, save, rewind and replay from a command line or over MCP. Every answer is a receipt | [the drive](drive.md), `pkg/cli/tools/drive.sh`, `duniya mcp` |
| New game code goes into the running world, which keeps its state: 505 ms at the median. Code that does not build, or fails on a copy of the world, changes nothing | `duniya swap`, `pkg/live/tools/try.sh` |
| Walkers, slopes, steps, moving ground, water, joints, ropes, and vehicles from parts in the game's own code | `blood test pkg/sim pkg/phys pkg/kit` |
| People who find their way, give way to each other and say when there is none; sight, hearing, fear and memory as parts | `blood test pkg/nav pkg/mind`, `python3 pkg/kit/tools/life.py` |
| Up to 128 seats in one world; 2 to 8 players over a pretend line that loses a fifth of all messages end in the same world | `NET_FULL=1 blood test --release pkg/net -k "over a bad line"`, [its page](../pkg/net/README.md) |

**A game**

| What | Shown by |
|---|---|
| One command makes a game that runs at once: a yard at night, one box, the islands of Hop, or a game of cards | `duniya new --list`, `pkg/kit/tools/try.sh` |
| Hop and Cards are played from the first tick to the last on the current code by recorded hands. A changed rule is named with its tick | `tools/games.py` |
| Words, menus, cameras, hands, seats, panes, places, effects and settings are the game's own files, and what it does not ask for is absent | the pages in a new game's folder; `python3 pkg/kit/tools/words.py`, `two.py`, `touch.py`, `places.py`, `settings.py` |
| The game in a window that takes edits while one plays | `duniya play` |
| Courses, rivers and streets from a number and a few wishes | `WAYS.md` of a new game |
| A finished game keeps no play history unless its maker asks | `KEPT.md` of a new game |

**Things**

| What | Shown by |
|---|---|
| GLB and FBX files read as plain data, held to being whole, with a warning for all that is left behind | `blood test pkg/glb pkg/fbx pkg/bring`, `duniya thing-check FILE.glb` |
| Models that stand, are pushed, get wet, play their clips and have parts that the game moves | `duniya guide models`, `blood test pkg/props pkg/stage -k part` |
| Things made by a small Blood program, and a shelf of forty to begin from | `duniya thing --list`, [making things](making.md), [the shelf](things.md) |
| A modelled body that becomes a person with eyes, a mouth and moves of others | `blood test pkg/figure`, [its page](../pkg/figure/README.md) |

**Pictures**

| What | Shown by |
|---|---|
| A deferred frame: many lamps with shadows, fog, wet mirrors, rain, glass, contact shade, soft shadows, occlusion, bloom, a grade, and MetalFX's upscale or our own. A game pays only for what it asks for | `pkg/gfx/tools/frame.sh`, [chapter 13](design/13-rendering.md) |
| Skies, sun, moon, lenses, mirrors, painted surfaces and shaders of the game's own | [looks](../skills/duniya/references/looks.md), `pkg/looks/tools/looks.sh draw` |
| 100,000 things at rest in one picture: 1.5 ms of processor and 12.7 of chip at 1920×1080 (Apple M4). When more stands than the chip's list holds, what found no room is left out and the maker is told | `look frame many --still 100000 --bare`, `blood test --release pkg/gfx -k stands` |
| A place larger than the chip, drawn from pages | `duniya cells`, [its page](../pkg/stream/README.md) |
| How a picture is made, over the picture: eighteen views by name | `duniya look --xray clay` |
| `look` gives what the player sees, with a report counted from the picture's dots | `duniya look` |

**Sound and film**

| What | Shown by |
|---|---|
| A mixer with places, rooms, walls, buses and ducking; sounds from layers, files or the game's own function; music as text; motors by Dhak. A game is silent until it asks | `blood test pkg/sound`, `python3 pkg/kit/tools/heard.py`, `duniya listen` |
| A camera that somebody holds, a reader of shots, and a scene taken for a film studio and cut back | `duniya shots`, `duniya take`, `duniya cut`, `FILM.md` of a new game |

**Out of the workshop**

| What | Shown by |
|---|---|
| A Mac app of about 10 MB. It is not signed for other Macs | `duniya app` |
| A page for a browser. Chrome 159 plays the native hashes, with keys, mouse, pad, touch and sound. Safari and Firefox were not tried | [`duniya page`](how/page-for-friends.md), `python3 pkg/page/tools/page_check.py` |
| An iPhone app, on Apple's simulator only | [its page](../pkg/phone/README.md) |

`tools/check.sh` runs most of this and says what it left out. The window is never in it, and nobody has listened to the sound but by numbers.

## What does not

- **No large game yet.** Two small ones, *Low Tide at the Lantern Lock* and *Home by Dinner*, play at [duniya.belweave.com/demos](https://duniya.belweave.com/demos/). They and the other demos there are finished and see no more work. The examples that lay here until 30 December 2026 are in this repository's history.
- **Light bounces only where a game asks for it, and only on Metal with ray queries** ([Light](design/18-light.md)): nothing is baked, narrow recesses stay black, and glass, cut-out leaves and figures do not take part in what is thrown on. What a mirror shows from outside the picture (`mirrored_room`) has no surface shader and no mirrors of its own. A fire throws no shadow, and a lamp to all sides does only when its game asks.
- **No aiming, no cover, nobody to fight or talk to**, unless a game writes it.
- **No online play yet.** The session is proved over a pretend line; there is no transport, and nobody can join or leave a match that runs.
- **No simulated cloth or hair**, and no faces beyond eyes, lids and a mouth.
- **No saved game.** Preferences and records last between plays; the world starts anew.
- **No Windows, no console, no Android, no phone that somebody held.** On Linux the world, the rules, plain pictures, pages and the bare starter's window work; there is no packaged app.
- **No recorded sound and no music of the engine's own.**
- **No dead keys and no input methods.** A letter is what a key writes by itself.
- **No editor.** Scenes are cut in Bloodshot; levels are plain values in a game's code.

The [design](design/) describes much that is not built. Each chapter says so where it matters.
