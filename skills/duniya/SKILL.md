---
name: duniya
description: Set up and drive Duniya, a game engine written in Blood that agents work through one `duniya` program (command line, daemon and MCP server), and make a game of one's own with it. Use when a task mentions Duniya or the `duniya` command, touches a folder holding a `duniya.project` file, or asks to begin a game, build a level, light it, step or rewind a game world, look at it, or change game code while it runs.
---

# Duniya

A world stepped sixty times a second, the same way every time. You change it with commands, let ticks pass, look, and go back. **Early pre-alpha:** one command makes a small game of your own, lit, walkable and heard, and you go on from there. The window and the app want a Mac with Apple silicon.

## Set up

If `duniya` is not there yet, read [references/setup.md](references/setup.md). It says what to ask the person first.
If you have MCP tools named `duniya`, use them. If not, use the command line in the project's folder. They are the same commands.

```sh
claude mcp add duniya -- "$PWD/bin/duniya" mcp     # once, in the project's folder
```

## Make a game of your own

`bin/duniya new --list` lists starters. Add `--like hop` to begin on floating islands, or `--bare` for one file and a fixed camera. On Linux, `look` normally draws in plain daylight. Set `DUNIYA_SLOW_LIGHT=1` before starting the daemon to try the lit picture.

In the engine's folder, once, and then in the new one:

```sh
bin/duniya new ../my-game            # a yard at night in the rain: somebody who walks, lamps, a lit window, a gate that opens
cd ../my-game
./duniya load                        # builds the game (a few seconds the first time)
./duniya look                        # what the player sees. OPEN the picture
```

**Then read that folder's `AGENTS.md` and work by it**: it has the files, the round, and six things step by step (a thing in the level, a lamp that
flickers, a door that opens when somebody steps before it, a line of words, a sound, a picture looked at and an app). It is short, and a test of the engine
runs all of it. The round is: change a file in `game/src/`, `./duniya swap`, `./duniya look`. Nothing of the engine is built for it, so it takes a second or two.

**How do I ..?** Ask before you search: `./duniya guide a door that needs a key`, in your own words. It answers with one page of under 60 lines, code and all, that a check of the engine has built and played; `./duniya guide how` lists
them (a jump that feels good, a boss, a hundred enemies, an inventory, a menu, another language, two on one sofa, tests). It finds the parts of the pages below as well.

**Decide first how it feels, and do not take the yard's feel for the engine's.** `game/src/feel.blood` holds the camera, what the hands do and the walk, and `FEEL.md` has six others to put in as they
stand: through their eyes, from high above, cameras on the walls, as one drives, a body of your own, no person at all; and somebody's hand on the camera, for a game that wants one. Its part "Other hands" has two at one screen, a pointer that clicks on things of the world, letters that are typed, and a key that the player chooses. A game that keeps the yard's camera, coat and light is the yard again.
**Decide as early what its words look like.** The engine puts nothing on the screen: the prompt, a line, a bar, the menu are a few functions of the game's own in its `words.blood`, and `WORDS.md` shows two games' worth of them that have nothing in common. A game that keeps the yard's words is the yard again.
**A new game does nothing under a finger.** For a phone, or a page opened on one, `TOUCH.md` has areas, fingers one by one, tilting and shaking, each as code to put in; `step --touch` and `look --fingers` are how you try it.
When a level stands, `./duniya roam` goes everywhere in it by itself and says where one falls out and where one gets stuck.
When a scene stands, step until it is over and `./duniya shots` says what is wrong with its camera: you cannot see a jerk in a still. To have it cut by hand in a film studio and back as code: `take`, `cut`, `cut-back` ([commands](references/commands.md)).

**`MORE.md` beside it has the rest as pieces of code to put in:** other people who find their way, wait for a lift and say when there is none, one who hunts by sight and sound (and a copy of him to change), minds of your own, questions to the world, water that rises
and drains, lamps that turn, are carried or are sent about, a scene with no cut, a camera that somebody holds, sounds from WAV files, and how the player and others are dressed (`player: kit.you().with(.Coat, ..)`). `step` and `look` say of each person where they are and what they do;
`step 60 --press torch`, `--press skip`, `--hold softly` press what the game itself calls so: the names are in its `HANDS`, in `feel.blood`, and a wrong one is answered with those there are.

**To make it rich, read that folder's `RECIPES.md`** ([references/recipes.md](references/recipes.md) here): a lit sign and its puddle, lanterns that sway, steam,
an awning, a tube of light, fire, a power cut, a picture and a shape of your own. A new yard and a street at night are the same words.

**To make it look like no other, read `LOOKS.md`** ([references/looks.md](references/looks.md) here): a lens, a sky, a sun or a moon, pools and glasses that mirror, light in faces, surfaces and particles
painted by your own functions, and a whole picture as a cartoon or a print. All of it is off until the game asks, and costs nothing until then.

- `./duniya words` lists every shape, stuff, lamp and effect; `./duniya words Look` says every number of one. Ask it before you guess a name.
- `look` gives a small picture, and `--cut NAME` a part of it at full size. Ask for cuts, not for whole large pictures: they fill your memory.
- It counts how dark it is, what is burnt out and whether the player can be made out. **It does not say that it is good.** Only looking does.
- `film` for how something moves, `listen` for what it sounds like, `feel` for what a pad or a phone does in the hand (`HAND.md`): you cannot hear, and nobody at the machine is disturbed by either.
- **`TOO MUCH`** in a look: the place asks for more than a frame can bear. It says what of, and what to do.
- `./duniya page` makes a folder that any web server can show: the game in a browser with WebGPU, tried in one before it says so. Publishing it is the person's to decide.
- `play` opens a window with sound on somebody's screen: only when they ask for it. `play --unseen FILE` is the same loop with neither.

**What comes and goes** (bullets, coins, cards, foes) is no piece of the level: the level names its `forms`, and the game hands over a list of `kit.shown(FORM, NUMBER, PLACE)` after each tick,
by one line in `door.blood`: the recipe "Things the game makes and shows".

**Several pictures in one** (two at one screen, a map in a corner, a camera on a screen in the world, a mirror to drive by) are a list of `kit.pane(NAME)` after each tick, by one line in
`door.blood`: the recipe "A map in a corner". `look` counts each by itself, and `look --pane NAME` shows one.

**To drive, to sail, to fly:** a new game's `drives/` has a kart, a lorry and its trailer, a boat and its sea, two aeroplanes and a helicopter, each one file made of the kit's parts, to be copied into `game/src/` and changed;
`DRIVES.md` ([references/drives.md](references/drives.md) here) puts each in, with a road, rivals and joints. The engine knows no vehicle.

**Nobody in it, once more, somewhere else:** a game need not have somebody who walks (`who: .Nobody`), begins again in one tick from its start or a point of its own (`kit.again`, `kit.marks`), and goes from one level to another
with its state as it is (`kit.readies`, `kit.goes`). `PLACES.md` ([references/places.md](references/places.md) here) has cards on a table, a race once more and a ship that sails to an island, and what goes back or along and what does not.

**Somebody who plays against you:** `kit.Mind` tries futures in every tick by your game's own rule and goes by the prices you say, so it knows no kart and no ball. How good it is, is how far and how steadily it thinks, never a
better body. `MINDS.md` ([references/minds.md](references/minds.md) here) has two on a frozen river, one who wants past and one who guards, and how to let a hundred of them play before a person does.
**Player settings** live in your game state. Register the fields once with `kit.settings` in `door.blood`. Change them as you play. Use `kit.sound(..).among("rain")` and
`g.say.volume_of("rain", x)` to turn down just the rain. Ask `kit.leaves()` in every tick to get one last turn when the player puts the game away.

**What a finished game keeps.** By default it keeps preferences and a short log. For a replayable report, `kit.tape` keeps the last minutes or the whole play.
See `KEPT.md` ([references/kept.md](references/kept.md) here) for both examples and where the files go.

**A road, a street, a river:** do not draw one point by point. `kit.Wish` says what a course is to be like, and each number gives another, seamless, with ground, rails, signs and trees that never stand in it. `WAYS.md`
([references/ways.md](references/ways.md) here) has a road and a river, and `route.wrongs` says what is wrong with one drawn by hand.

**A model of one's own** is one line in `level.blood`, with the file in the game's folder:

```blood
        kit.model("props/barrel.glb", kit.at(2.0, 0.0, 1.0)).named("barrel").loose(25.0)
```

Then `./duniya swap`, and `./duniya look --cut barrel`. `./duniya show barrel` says how large it is, what one bumps into and why, and what of the file is not shown. A figure with clips
moves on the spot with `.plays("idle")`; the game turns a wheel, a lid or a turret by its name in the file (`.parts`, `kit.model_part`: the recipe "A part of a model that moves"). What comes well out of a model maker: one binary `.glb` (an `.fbx` is read too, its pictures beside it), metres, y up, front along +z, named by what it is, 200 to 20,000
triangles, one or two materials, pictures of 1024 dots, no Draco or meshopt. `./duniya guide models` has the rest. Ask whose a model is before it goes into anything others get.

**A thing with no model maker**: write a small Blood program with `pub fn make(mut shop: forge.Shop)` and run `./duniya thing make things/make/wheel.blood`; it is built, run, checked and drawn. `./duniya guide making` has the whole of it on one page. Whatever a model comes from: `./duniya thing check FILE`
before it goes into a level, and `./duniya thing look FILE`, and open the picture.

Start your agent's client in the new folder and it finds the MCP server there by itself (`.mcp.json`).

## The loop, in the engine's test room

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
- **`game-state` says what a game remembers,** field by field: whether a door counts as open, how far a wheel is round.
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

## Change the sample game while it runs

The engine's own folder is a project too, with a sample game for the test room: `game/src/game.blood`. Edit it, then:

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
