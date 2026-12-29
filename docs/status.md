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
| A game starts, takes edits and is made an app or a page with a newer Blood on the machine than the one it was made with | `pkg/cli/tools/newer-blood.sh` |
| One definition a command. The help, the guide and the MCP schema are made from it | `duniya lint`, `pkg/cli/tools/one.sh` |
| An agent's own eyes: a picture, and a report counted from its dots of what is seen, hidden, and behind what | `duniya look`, `pkg/sense/tools/try.sh` |

**The game half**

| What | Shown by |
|---|---|
| New game code goes into the running world, which keeps its state. The call took 505 ms at the median and 793 at worst with other builds running; an overloaded machine took 1.0 to 1.4 seconds, the Linux laptop about 0.7 to 0.9 | `duniya swap`, `pkg/play/tools/try.sh` |
| What a swap took is said part by part, by name: a lamp, a shader, a picture or a sound that was written anew is there at once, for every tick of the session, and `look`, `film`, `rewind` and `tape-run` say whose light they draw with | `python3 -B pkg/kit/tools/faults.py` |
| A cone lamp with no shadow shines past what is `.with` it, its own post, and `look` names what cuts any other off, and after how many metres | `python3 -B pkg/kit/tools/faults.py --only post` |
| A lamp that is dark asks for no map, and none is drawn for it | `blood test pkg/gfx -k "a lamp that is dark"` |
| A light falls on a piece when it falls on some of it: its middle, a side or a corner, of a model what stands over its foot; also of what is only seen, set in a wall or flat on the ground. What is in a hand and has a name is refused | `python3 -B pkg/kit/tools/faults.py --only asked` |
| Whoever waits for a lift or a bridge that stands still somewhere else is told after `patience` that there is no way, and what for; a round goes on, and they cross when it comes | `python3 -B pkg/kit/tools/faults.py --only round` |
| What a lit look says is counted from the picture it saved: how bright it is, what is seen, and what hides what. A mesh hides what it covers and not what its box does; glass hides nothing | `python3 -B pkg/kit/tools/faults.py --only told` |
| The tape of a session that this engine cannot play is set aside, and the receipt names the file | `python3 -B pkg/kit/tools/faults.py --only kept` |
| Code that does not build, or fails on a copy of the world, is refused, and nothing changes | `pkg/live/tools/try.sh` |
| A game can make boxes, balls and capsules while it runs, 128 at once | `pkg/cli/tools/made.sh` |
| Scripts written as one table, checked by the compiler, saved with the world, and edited while they run | `blood test pkg/script`, [its page](../pkg/script/README.md) |
| Walkers with steps, slopes, moving ground and water; water that rises and falls; contacts and sensors told as events | `blood test pkg/sim pkg/phys` |
| A mesh of where a walker can stand, with ways, rays and steering, cut anew where something stands and joined to what moves where it rests; and legs that go somewhere over it, give way to one another and say at once when there is no way | `blood test pkg/nav pkg/mind` |
| On a trial ground made from a seed, 252 levels and 2,814 ways through the real host: everybody who can get there does, whoever cannot is told so within half a second, nobody falls. Two who squeeze by one another, and one on some flights of stairs, are now and then on the spot for more than half a second: 45 times, at most 1.6 s (Apple M4) | `WAYS_FULL=1 blood test --release pkg/stage -k "trial of ways" --timeout=300 --show-output` |

**A game of your own**

| What | Shown by |
|---|---|
| One command makes a folder with a small game that runs at once: a yard at night, somebody who walks in it by the engine's own mover, camera and figure, lamps and a lit window, rain, steam, a gate, a prompt, a line of words, steps that are heard, a pause menu. Its level, light and rules are three short files. It needs no clips of anybody's motion: the engine makes a figure that walks and runs by rule (Apple M4) | `duniya new ../my-game`; all of it, as a stranger would do it: `pkg/kit/tools/try.sh` |
| What stands on the screen is the game's own few functions: words in its own TTF or OTF faces with edges and soft shadows, numbers, caps of keys, bars, rings, strokes, pictures, plates that are clear, torn, taped or cut from a picture, in rows and columns, turned and seen in part, on the screen, in the world or over a named thing, off the player's figure while the camera turns, held at the rim with an arrow; the menu too. One yard dressed twice, thin serifs without a plate and torn paper with stickers, with the same hashes as with none; Marble and the Pump House have words of their own. `look` shows them on any size of screen, with a pad and with the menu open, and says what cannot be read or is in the way. Seen in pictures and films made off screen; nobody has yet played with them in a window (Apple M3) | `python3 pkg/kit/tools/words.py --keep DIR --film`; `WORDS.md` in a new folder; `blood test pkg/text pkg/stage` |
| Other people in the level, in their own colours, who find the way round walls, crates, shut gates and each other, wait for a lift and ride it, cross a bridge that has turned and a barge that the water lifted, and jump or drop where the game lets them. `step` and `look` say what each does and why they do not get where they were sent (Apple M4) | `python3 pkg/kit/tools/life.py`, `blood test pkg/stage`; a new folder's `MORE.md` |
| What somebody sees, hears, fears and remembers as parts that a game puts together itself; a hunter made of them, one file to be copied and changed (a round, sight, hearing, a search, a catch); in the tests also a cat that keeps its distance and a statue that moves while nobody looks. Nobody has met any of them with a pad in the hand (Apple M4) | the same; `minds/hunter.blood` in a new folder |
| The player and everybody else in clothes, by the same words in the level: a long coat, a raincoat with its hood up or down, a jacket, a shirt, a skirt, boots, caps and hats, a diver's helmet, a scarf, a pack; each in its colour and of cloth, oilskin, leather or brass. One skin on the skeleton, some 14,000 to 17,000 triangles a person; a skirt that goes over both legs, held by a test at every phase of a walk and a run. With the player and eight more the slowest frame of a hundred took 8.6 to 8.7 ms of the chip, and 8.1 to 8.6 when they were capsules; the processor's part is some 30 us a person (Apple M4, a yard in the rain, 1920×1200) | `blood test pkg/stage -k coat`; `player:` in a new game's `level.blood` |
| Water that the game raises and drains, with what is loose floating up; questions to the world: what is between, who is seen from where, what the torch and a lamp shine on; somebody put elsewhere at once with no smear | the same |
| A look for each water (`kit.DARK_WATER` for a night), wheels and hatches that turn about any line, a lamp that is dark until the game says so, a wait of its own at each stop of a round; `game-state` says what the game remembers | `blood test pkg/stage pkg/kit`, `pkg/kit/tools/try.sh` |
| Lamps that turn, are carried or go where the game says, with their shadow, beam and hum; a scene at the start that glides to the player with no cut, and skipped ends in the same world | the same |
| A game is silent until it asks: how loud feet are, what groans when it goes and which lamps hum are numbers in its own files, 0 unless they say more | `blood test pkg/stage -k silent` |
| Sounds of a game's own from WAV files: once at a place, or a loop at a place, on a thing or everywhere, turned up and down by the game. They go into the app | the same, `duniya listen` |
| `look` gives what the player sees, lit, small, with full-size cuts of the places asked for, and says how dark it is, what is burnt out and whether the player can be made out (macOS; elsewhere it says that it is not lit). From a changed lamp to a written picture took 0.9 s with the daemon warm, of it 0.5 the compiler and 0.3 the picture, and 2.5 s with no daemon, no image and an empty cache of the compiler (Apple M4, quiet; the program `duniya` itself was built) | `duniya look --cut gate` |
| A changed level cannot be put into a running world, and `swap` says so: the place is begun anew with the player where they stood, and the tape of the old one is kept | `duniya swap` |
| A camera that somebody holds: a shot in a scene from a shoulder, a crane, a dolly, a drone and ten more, with marks, turns, whips, real lenses, focus and a change of hands, or one that walks behind somebody; and a hand on the camera one plays with, off unless a game asks. A move of 6 to 20 seconds is worked out in 0.4 to 3.4 ms when the game begins (Apple M4). No hash knows of it, and going back into its middle gives the same picture. Seen in films made with no window, and by nobody who had a pad in the hand | `blood test pkg/grip pkg/stage`, `python3 pkg/grip/tools/try.py`, `python3 pkg/grip/tools/films.py DIR`; `MORE.md` and `FEEL.md` of a new game |
| A reader of shots: where a move is abrupt, what holds it could not do, which wall or whom it goes through, when somebody leaves the picture or is hidden, and what mends it | `duniya shots` |
| A scene filmed for a film studio: an EXR in linear light for each picture at any size and rate, three stems, the camera's path, and what happened at which picture. Bloodshot 0.1.1 imports it and reads its dots to the bit. Its project keeps what somebody changed in it when the game is taken anew, and the cut comes back as a scene in the game's own words: 285 of 285 pictures the same to the byte in a yard where nothing goes by the clock. 1008 pictures of 1920×1080 are 3.0 GB in 156 s, or as movies to cut by 97 MB in 148 s (Apple M4). Bloodshot has not rendered a film of it: the released program lacks its renderer. No live pictures | `duniya take`, `duniya cut`, `duniya cut-back`; `FILM.md` of a new game; `python3 -B pkg/cut/tools/try.py` |
| How it feels is the game's: the camera (over the shoulder, through the eyes, from above, on the walls, behind a cart), and from the hand to the legs in parts that can be left out or written anew. A step round what stands out of a wall, a stop at a drop, a way back after a fall | `pkg/kit/tools/life.py --only feel`, `FEEL.md` of a new game |
| What the hands do is the game's: it names its actions and says which keys, mouse buttons and pad buttons do each, and a cap on the screen shows the one last used. A player can choose another key while it runs. Two actions on one key, a key that does nothing and an action that nobody named are refused by name | `HANDS` in a new game's `feel.blood`, `python3 -B pkg/kit/tools/two.py` |
| Two and more at one screen, by halves of a keyboard and by pads, who sit down by a press; a pad that is pulled out finds its seat again. A click on a thing of the world, a wheel, letters that are typed. All of it is on the tape, which comes to its hash in the program, the app and a browser with no window. In that browser the same was done live too, by made-up keys, letters, pointer and pad, and the tape that the page kept plays to its hash on the Mac. Tried by scripts and made-up events only: nobody has held two real pads, and there is one picture for all, not one each | the same, with `--app --page`; "Other hands" in `FEEL.md` |
| A player who is no person: a ball, a cart, a thing that flies, moved by the game's own rule. A whole small game of it, played to its end by its inputs, with the same hash twice (Apple M4) | `examples/marble/make/prove.py` |
| Somebody sent everywhere in a level by itself, to find where one falls out of it, gets stuck, or gets in and never out, each with a tape. It walks and jumps as a person does, so it is of no use to a ball | `duniya roam` |
| The game in a window that takes edits while one plays, and the same loop with no window and no sound. Whole games were played in it by hand on a Mac; whether anybody did so with a real gamepad is not known | `duniya play`, `duniya play --unseen FILE` |
| A short silent film of the last ticks, with `ffmpeg`; and what they sound like, by numbers and a picture | `duniya film`, `duniya listen` |
| The game as an app of 9.4 MB in about half a minute, which draws its first picture in an empty home and plays a tape to the same hash. Its window was never opened by hand, and it is not signed for other Macs | `duniya app --tape FILE` |

**The engine's test room to walk in** (macOS)

| What | Shown by |
|---|---|
| A grey test room in a window, with keys and mouse or a gamepad, and a camera that stays out of the walls, a prompt, and a pause menu that leaves no mark on the tape. The menu was never used by hand. A real gamepad and its rumble were not tried | `pkg/walk/tools/walk.sh` |
| That room by the deferred frame: five lamps with shadows, a torch in the hand, shade where things touch. With no window, 5 of 3,597 frames came late over a minute on a quiet M3. It was played in the window before its last parts came: shade, soft shadows and occlusion are seen only in pictures and a film taken off screen | `pkg/walk/tools/walk.sh`; with no window, `--script FILE --shots T,T` and `--pace` |
| Two whole games, Marble and the Pump House, played from the first tick to the end by recorded inputs on the code as it is now, with 739 hashes between. A changed picture passes; a changed rule is named with its tick | `tools/games.py` |
| Every session is a tape, and plays again tick for tick | `pkg/walk/tools/walk.sh --replay` |
| A figure that walks by motion matching over open motion data, its feet held to the ground: a walk at a person's pace, a run, a turn right about that plants a foot, and a head that turns to what is looked at | `pkg/walk/tools/clips.sh` once, then `walk.sh` |
| One grey scene that takes the picture and the figure from the player and gives them back with no cut. Whoever skips it has the world of whoever watched, held by hashes on both machines. Nobody has yet judged it with a pad in the hand | `pkg/walk/tools/scene.sh`, after `clips.sh` |
| The room as an app that needs no Duniya: 9.9 MB, 5.2 as a zip. It plays tapes with no window to the same hashes. Its window was never opened by hand. Command-Q and the Dock's Quit are tested without a window only, and it is not signed for other Macs | `pkg/walk/tools/ship.sh` |
| The room in a browser: a folder for any plain web server, 6.2 MB, 3.0 gzipped. It plays tapes to the native hashes, and keys, mouse and a pad were tried with made-up events. Run in Brave and Chrome with no window only; Safari and Firefox were not tried | `pkg/walk/tools/page.sh`; `page.sh --look` to play it |

**Things that somebody brings**

| What | Shown by |
|---|---|
| A GLB file is read as plain data: meshes, materials, pictures, skeleton, clips, morphs, with a warning for all that is left behind. Tried on 14 files; 400 damaged ones a seed do no harm | `blood test pkg/glb`, [its page](../pkg/glb/README.md) |
| A judge says what is wrong with its shape: a wrong unit, bodies inside out, holes, flicker. A picture of it from the front and the back in good light, as a level shows it, on macOS | `pkg/glb/tools/look-at.sh FILE.glb --picture OUT.png` |
| A new game stands a model of its own folder in one line, for good, loose or only seen, and a figure moves on the spot by its clip. `swap` takes a changed file, `show` says its shape and why, a tape refuses other models, the app carries them. Tried with models made in code, on an Apple M4, and in no window | `kit.model(..)`, `duniya guide models`, `pkg/kit/tools/try.sh` |
| A game turns and moves the parts of a model by the names they have in the file: wheels, a lid, a turret, and what hangs on them. Plain values after each tick, in no state and on no tape; a name that is not there is refused with those that are. A film of a kart that rolls and steers round a bend was looked at in stills, on an Apple M4 | `kit.model_part`, `duniya guide models`; `blood test pkg/props pkg/stage -k part` |
| It stands in a level by one line: with its pictures, bumps, metal, holes and glass, a shape to bump into that is chosen by a rule and said (an animal is a long slab with round ends), and a weight. Rain wets it, if no roof is over it. A tape with a pushed one plays again to the same hash. Apple M4 only; seen in pictures, and in a window by nobody | `pkg/walk/tools/walk.sh --with FILE.glb`, ["Bring a model"](../pkg/props/README.md#bring-a-model) |
| A figure of a GLB moves by its own clips, bent on the chip, with light and shadow following, and goes over from one clip into the next. Seen in pictures only, on an Apple M4 | `pkg/glb/tools/look-at.sh FILE.glb --picture OUT.png --clip NAME` |

**Pictures**

| What | Shown by |
|---|---|
| A new game can be as rich as the stall, in plain values: 16 stuffs that are painted by rule, turned, bent and hanging shapes, signs with words, windows, lanterns that sway with their lamps, awnings, smoke, steam, fire, sparks, dust, rain, a grade, a glare, and looks that turn into one another. The corner of a street, 145 lines of the words that a new game's folder names, takes 9.6 ms a frame and 10.2 for the 99th of 100 (Apple M3, quiet, 1920×1200 from 1280×800). Rain and snow stop at what is large, still and overhead, 48 pieces at most; they fall through what moves. | `pkg/kit/tools/corner.py`; nine recipes, `pkg/kit/tools/recipes.py`; `duniya words` |
| A game of one's own as a page for a browser, by one command: 5.4 MB, 2.1 gzipped, from any folder of any web server. It plays a tape to the hash of the Mac, and its picture of the same tick is 1.9 of 255 apart in the mean. At 1920×1200 it kept the browser's 60 frames a second; with no rate one followed the other after 8.0 ms, 9.4 for the 99th of 100 (Chrome 159 with no window, Apple M3). Safari and Firefox were not tried. No touch | `duniya page`; `pkg/kit/tools/corner.py --page --times` |
| A page is heard, from the first click or key a browser allows. For the Pump House's tape it makes the samples that `duniya listen` makes on a Mac, 24 bits, at the tape's beginning and at its end. A frame 40 ms late is not heard; one 300 ms late is a gap that glides out and in, with no click to be counted; a page that is hidden falls silent and comes back; without a loudspeaker the game plays on. The game's sounds come packed to a fifth, after the first picture. **Nobody has listened to it**: Chrome 159 with no window and a loudspeaker that is none, Apple M4 | `python3 pkg/page/tools/sound_check.py all`, [its page](../pkg/page/README.md#sound) |
| What a page says before its game begins is the game's: marks of its own while it waits for the first click, HTML of its own before the first picture, or nothing. The mouse is asked for only by a game that it turns | `pkg/page/tools/front_check.py`, [its page](../pkg/page/README.md#what-stands-before-the-game) |
| The same game as an app for an iPhone, all of it Blood, **on Apple's simulator and on no phone yet**: the gym, Marble and the Pump House come to the Mac's hashes, pictures of both are the Mac's but for the light on rain and sparks (the simulator draws with the Mac's own chip, and lacks a thing or two), and in its window it turns, is put away and comes back. Silent, and no finger does anything | `python3 pkg/phone/tools/try.py`, [its page](../pkg/phone/README.md) |
| A small renderer that draws the same scene to the same bytes, with a depth and an id for every dot | `pkg/gfx/tools/look.sh` |
| A deferred frame: many lamps, shadowed spots, fog, a wet mirror that holds still, rain, glass, contact shade, soft shadows, occlusion, bloom, a grade, signs lit by a picture, light through cloth, and MetalFX's upscale, or our own where there is no Metal. 10.24 ms a frame of its 13.5 on a quiet machine, over a short run. The grey room's window uses it | `pkg/gfx/tools/frame.sh` |
| A look of a game's own, from its own files: a lens that is held on somebody and pulled to something else, what moves drawn out; a sky from an `.hdr` file or a function, that lights the place; a sun or a moon with shadows, in haze and through cloth; pools and glasses that mirror what is on no screen; light in faces; surfaces and leaves painted by the game's functions or from PNG files; and shaders that make of one level a cartoon or a print in eight colours. What it does not ask for costs nothing and moves no dot. Looked at in stills, on an Apple M4 | `pkg/looks/tools/looks.sh draw`; from a game's files alone `python3 -B pkg/looks/tools/yard.py`; [the page](../skills/duniya/references/looks.md) |
| Shapes, surfaces and effects by rule, with no artist: brick to cloth, and fire, smoke, steam, sparks, dust, snow, fireflies, mist, rain. Looked at in stills and on a Mac only | `pkg/scenery/tools/page.sh`, [its page](../pkg/scenery/README.md) |
| A rich little scene at 60 frames a second: the ramen stall, 1920×1200 from 1280×800, 10.27 ms for the 99th of 100 frames, over ten seconds and with no window. Quality in four fixed steps | `tools/quiet.sh run out/ramen pace`, [its page](../examples/ramen/README.md) |
| Words over the picture in Latin, Greek and Cyrillic letters, and a judge that finds what a player could not read and what stands in the way of the player or of a thing. Both renderers draw them, and the grey room uses them. Looked at off screen on an Apple M4; nobody has yet seen them in a window | `blood test pkg/text pkg/gfx`, `pkg/walk/tools/walk.sh --script FILE --shots T,T --menu 0` |

**Sound**

| What | Shown by |
|---|---|
| A mixer: up to 512 voices with places, 64 of them mixed, buses, ducking, rooms that ring, walls that muffle. The same samples to the bit however time is cut, and never a click or a clipped top in the tests | `blood test pkg/sound`, [its page](../pkg/sound/README.md) |
| What is wrong with a sound, said without hearing it: loudness, peaks, clicks, clipping, silences, and a picture of it | `pkg/sound/tools/listen.sh FILE.wav` |
| A way to a Mac's loudspeaker that never waits. It was opened with silence only | `blood test pkg/host` |
| The grey room is heard: a step when the figure puts a foot down, by its speed and by what it stands on; a gate that groans; lamps that hum; a low room that rings; walls that muffle. All of it made in code. A tape gives the same hashes with it, and it can be judged with no device | `pkg/walk/tools/walk.sh`, `--quiet` for none; `walk.sh --listen FILE.tape` |

Those who played with it called the engine's own steps strange on every floor, and a gate that groaned disturbing: so a game is silent until it asks, and brings its own sounds. The rest is judged by numbers alone. The Mac's output missed no sample in 25 seconds of play on a busy Apple M4.

`tools/check.sh` runs most of this, with the tests, and says what it left out. The window is never in it.

## What does not

- **No large game.** Two small whole ones were made with Duniya by a coding agent, *Low Tide at the Lantern Lock* and *Home by Dinner*, and play at [duniya.belweave.com/demos](https://duniya.belweave.com/demos/). Their sources are not here; [Marble](../examples/marble/README.md) and [the Pump House](../examples/pump-house/README.md) are. What `duniya new` makes is a beginning.
- **No recorded sound of the engine's own, no music, no speech.** Its few sounds are stand-ins made by rule, and sound like it. A game brings its own as WAV files, whole in memory: nothing is streamed. Sound comes out on macOS only.
- **No story**: no acting, no faces, and no cutscene editor of our own: a scene is cut in Bloodshot. A scene moves the picture and the figures and says lines.
- **No aiming and no cover.** Those who hunt know no posts, do not agree with one another and open no doors, unless a game writes that; nobody can be fought or talked to.
- **No faces that move, no hair and no eyes that light goes into, and skin only by a cheap rule, no cloth that is simulated.** Everybody has one body and one face, made by rule. A coat hangs by a rule, picture by picture: no wind moves it, it knows nothing of arms, walls or other people, and on a high step it stands out over the knee like a tent. The grey room's figure is still made of capsules.
- **No baked light**, and no light that bounces. A lamp that shines to all sides throws no shadow. A sky goes through walls unless a box is said to shut it out.
- **A brought model stands, is pushed, has parts that the game moves, or plays its clips on the spot.** A part is only seen: a door that stops somebody is a piece of its own. Its morphs do not move, and its varnish, sheen and the shade a picture holds are not shown. Levels are plain values in a game's own code. There is
  no `bring` command, and no importer for FBX or single pictures. A WAV file can be read, by code.
- **No saves** but tapes, and one place in a game: there is no way from one level to another.
- **No game on a phone that somebody held.** The app for an iPhone has run on a simulator only, with no sound and no touch; its speed on a phone is not known.
- **No Windows and no console.** On Linux there is no window, no lit picture and no app: a game's rules, its tapes and a plain `look` work there, and a new game's world comes to the hash it has on a Mac.
- **`--host`**, to drive a daemon on another machine, is refused.
- **No multiplayer yet.** A world can have many players, and a session for 2 to 8 of them is proved over a pretend line. There is no transport, nobody can
  leave or join a match that runs, and nobody has played one. Several at one screen is there; a picture for each of them is not.
- **No dead keys and no input methods.** A letter is what a key writes by itself: no ´ and then e, no Chinese, Japanese or Korean, on the Mac. On Linux no letter is told, as there is no window. Touch is not read, though the tape has room for four fingers.
- **No open world.** There is no terrain, and nothing is streamed: a level is one place, loaded whole.

The [design](design/) describes much that is not built. Each chapter says so where it matters.
