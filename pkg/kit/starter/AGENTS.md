# {{NAME}}: how to work on it

A game made with Duniya, an engine that is driven by commands. It is a yard at night in the rain, somebody who walks in it, lamps, a window with light behind it, and a gate that opens. All
of it is yours to change. The engine lies elsewhere and is not part of this folder: do not copy it, and do not build it. When a level, a lamp or a rule
changes, only this game's own code is built, in under a second or two.

## How do I ..

Ask in your own words, before you search these files: `./duniya guide a door that needs a key`, `./duniya guide jump higher when held`, `./duniya guide what is slow`. It answers with one short page, with code that a check of the engine builds and
plays, and names what is near. `./duniya guide how` lists them all: a boss, an inventory, a menu, bullets, another language, tests for your game. Every part of the pages below is found so too.

## The files

| File | What it says |
|---|---|
| `game/src/level.blood` | what is there: shapes and what they are made of, in metres. y is up, z ahead of where the player begins, and x to the side: who looks along +z has +x at the LEFT |
| `game/src/light.blood` | the lamps, the sky and the sun if you give it any, the lens, how dark the dark is, mist, rain, steam and smoke, how the picture is graded, and what of it changes when something happens |
| `game/src/feel.blood` | how it feels in the hand: the camera, what the hands do and which keys do it, how the body goes. Decide it first |
| `game/src/game.blood` | what happens, in every tick, sixty times a second |
| `game/src/words.blood` | what stands on the screen: the prompt, a line, what there is to do, the menu when the game is stopped. The engine puts nothing there. `WORDS.md` first |
| `game/src/door.blood` | the names of what the engine calls. Nothing to change until you add a system |
| `props/` | models of your own, if you bring any: see below |
| `FEEL.md` | other feels, each to put in as it stands, and how many pictures a second (its last part): through their eyes, from high above, cameras on the walls, as one drives, a body of your own, no person at all; the edges of a level; two players at one screen, the mouse as a pointer, letters, keys of the player's own |
| `WORDS.md` | what words can be made of and where they can stand, and two games' worth of it that nobody would take for one another |
| `TOUCH.md` | a phone, a tablet, a page on one: areas and fingers, the phone itself as a wheel, a knock in the hand, how large a thing must be. A new game has no controls for fingers: this page gives it some, and others |
| `HAND.md` | what the hand feels: hums, knocks, planks and stairs, triggers that push back, at the left or at the right, how strongly the player wants it, and five games' worth of it. A new game says nothing to the hand |
| `SOUND.md` | what is heard: sounds put together from layers, voices, a mix, a motor, time in music, how late one hears and how a player sets it. A new game says none of its own: this page gives it some |
| `MORE.md` | people who walk and hunt, water, a scene, sounds of your own, lamps that move, what people wear: each as code to put in |
| `FILM.md` | a scene filmed for a film studio, cut there by hand, and brought back as code |
| `DRIVES.md`, `drives/` | a kart, a lorry with its trailer, a boat on waves, two aeroplanes, a helicopter: a file each, to be copied into `game/src/` and changed; a road, and rivals who drive it. Nothing the game reads |
| `PLACES.md` | a game with nobody in it, one that is begun again, one of several places: cards on a table, a race once more, a ship from harbour to island. Nothing the game reads |
| `MINDS.md`, `minds/` | somebody who plays against you: they try futures by your game's own rule and go by prices that you say; how good they are, with nobody quicker; two on a frozen river, whole. And one who hunts. Nothing the game reads |
| `KEPT.md` | player settings, volume by group, the tick when the player leaves, and a replayable report. Nothing the game reads |
| `WAYS.md` | roads, streets and rivers made from a number: seamless, with what stands beside them, and whether one that you drew is whole. Nothing the game reads |
| `RECIPES.md` | ten finished things to put in: a sign and its puddle, a lantern that sways, an awning, fire, a power cut, a model from a file. Nothing the game reads |
| `LOOKS.md` | a look of its own: a lens, a sky, a sun or a moon, mirrors, skin, surfaces and particles of your own, a cartoon, a light of your own or none at all, and how much of the picture is reckoned. Nothing the game reads |
| `app.json`, `app/icon.png` | the name and the icon of the finished app or page |

## The round

```sh
./duniya load                      # builds the game and stands at tick 0. Once; from then on, swap
./duniya look                      # what the player sees, as a picture. Open it
./duniya step 120 --walk forward   # two seconds, the stick held
./duniya look --cut gate           # and the gate at full size
```

Change a file, then:

```sh
./duniya swap                      # the new code runs from the next tick. Another level: the place is built anew, the player stays
./duniya look
```

- **Open every picture.** `look` counts how dark it is, what is burnt out and whether the player can be made out. It cannot tell whether it is good.
- **Nothing moves until you `step`.** The answer's `player` says where they are, which prompt is on the picture, which lines came up and what was heard.
- **`swap` says what it took,** part by part: `new: light (the lamp `high` has another colour); the same: level, sounds, ..`. If what you changed is not in it, it was not saved. `look` says whose light it drew.
- **A refusal changes nothing** and says what to mend: the compiler's words, with the file and the line.
- **What does the game think?** `game-state` says every field of `State` as it is now, `game-state NAME` one of them.
- **Go somewhere:** `step 400 --to gate`, or `--to 2.5,-1`. It goes straight and does not walk round things, and the camera turns that way too. **Do what a prompt says:** `step 30 --press use`.
- **Go back:** `rewind --to 0`, then `step` makes the same ticks again. A `step` with an input starts another future.
- **The words are on every look.** Under `ON THE SCREEN` stands what cannot be read or is in the way. On another screen: `look --screen 1170x2532`; with a pad: `--pad`; with the menu open: `--menu 0`.
- **See it from elsewhere:** `look --view from:4,3,-6:at:0,1,2`, `--view above`. **See everything in plain day:** `look --plain`.
- **What can be put in:** `./duniya words` lists every shape, stuff, lamp and effect with what it is for; `./duniya words Lamp` says every field of one, in its
  unit. `RECIPES.md` shows the richest of them at work: read it before you dress a place.
- **Is the level closed?** `./duniya roam` goes everywhere in it by itself, half a minute or so, and says where one falls out and where one gets stuck, each with a tape that does it again.
- **When a look says `TOO MUCH`,** the place asks for more than a frame can bear; it says what of, and what to do.
- **Everything else:** `./duniya guide`, and `./duniya NAME --help` for one command. Over MCP the same commands are tools (`.mcp.json` is there).

Blood is a new language: do not write it from memory. `blood guide` is two pages, and the files here show all that a small game needs.
A list has one item a line, with no comma needed at a line's end; a number for a length is written `2.0`, not `2`; a count becomes a length with `.to_f32()`, for there is no `as`.

**The yard is nobody's game.** Its light, its camera, its coat, its keys and its words are there so that something is; a game of yours that still has them after an hour is this one again. What the engine
insists on is little: ticks, things and a picture.

## Six things, step by step

Each can be put in as it stands. They are run by a test of the engine, in this order.

**1. A thing in the level.** In `level.blood`, into the list under `let all`:

```blood
        kit.pillar(kit.at(-3.4, 0.0, 2.4), 0.3, 0.92, kit.IRON).named("barrel").loose(25.0)
```

`kit.slab` is a box from corner to corner, `kit.box` one by its middle and its size; then `kit.ball`, `kit.pillar`, `kit.stairs`, and shapes with a soft
edge, a bend or a hole (`./duniya words`). What it is of: `kit.STONE`, `PLASTER`, `BRICK`, `TILES`, `EARTH`, `WOOD`, `IRON`, `ASPHALT`, `PLANKS` and
more, or your own: `kit.Stuff { wet: 0.8, ..kit.STONE }`. `.loose(kg)` can be pushed,
`.goes()` is sent by the game (`kit.slide`, `kit.swing` for a door, `kit.turns` for a wheel or a hatch), `.air()` stops nobody, `.turned(kit.at(0.0, 45.0, 0.0))` turns it, in degrees.

Stairs are many pieces, so they are put in one by one, under the list and just above `kit.Level {`. What a loop hands out is lent: `.clone()` makes it yours.

```blood
    for p in kit.stairs(kit.at(5.4, 0.0, 2.6), kit.at(0.0, 0.0, 0.34), 0.2, 1.8, 9, kit.STONE) { all.push(p.clone()) }
```

**2. A lamp that flickers.** In `light.blood`, into the list under `lamps`:

```blood
        kit.Lamp { name: "failing", at: kit.at(5.6, 2.5, -2.4), to: .Some(kit.at(5.4, 0.0, -2.2)), colour: kit.rgb(26.0, 24.0, 15.0), wide: 120.0, flicker: 0.9 }
```

`flicker` is from 0, steady, to 1, about to fail. A lamp with `to` is a cone and throws shadows. One without shines to all sides; it goes
through walls and throws none, unless it has `round_shadow: true` (`MORE.md`). One that is to be dark at first has `waits: true`, and burns when the game says so: `g.say.dims(LIGHT, "failing", 1.0)`, in every tick.

**3. A door that opens when somebody steps before it.** In `level.blood`, into the same list: the door, and a mark that nobody sees.

```blood
        kit.box(kit.at(0.0, 1.27, 16.35), kit.at(1.3, 2.5, 0.08), kit.WOOD).named("back-door").goes()
        kit.mark("step", kit.at(-1.2, 0.0, 13.6), kit.at(1.2, 2.0, 16.2))
```

In `game.blood`, two fields more in `State`:

```blood
    near_door: bool = false,
    door: f32 = 0.0,
```

At the end of `happens`:

```blood
    kit.swing(mut g.door, LEVEL, "back-door", g.near_door, kit.at(-0.65, 0.0, 16.35), 100.0, 1.2)
```

And `after`, whole, in place of the one that is there:

```blood
fn after(mut g: State) needs { api.World } { g.near_door = kit.stands_in(LEVEL, "step") }
```

**4. A line of words, and 5. a sound**, the first time. One field more in `State`, and at the end of `happens`:

```blood
    greeted: bool = false,
```

```blood
    if g.near_door && !g.greeted {
        g.greeted = true
        g.say.tells("There is a light on.", 3.0)
        g.say.plays(.Creak, kit.at(0.0, 1.2, 16.3), 1.0)
    }
```

These six are the engine's own for a first evening: `.Click`, `.Thud`, `.Chime`, `.Drip`, `.Creak`, `.Hiss`. Nothing else is heard unless the
game asks: `steps: 1.0` in the level for feet, `.goes().groans(0.6)` for a gate, `hum: 0.5` in a lamp, files of your own (`MORE.md`), and **what this game itself makes: `SOUND.md`**. Ask for few: what goes on all
the time wears on whoever plays. You cannot hear them: `./duniya listen` says what the last seconds sound like, by numbers and with a picture.

**6. Look at it, and keep it.**

```sh
./duniya swap
./duniya step 460 --to 0,4.6
./duniya step 240 --press use
./duniya step 560 --to 0,14.8
./duniya look --cut back-door
./duniya listen --ticks 560
./duniya film out/walk.mp4 --ticks 180
./duniya tape-save tapes/first.tape
./duniya app --start
```

`film` is silent, ten seconds at most, and wants `ffmpeg`. `app` wants a Mac and makes `out/{{NAME}}.app`, which needs neither the engine nor this folder.
What somebody plays in it is not kept, neither on their disk nor in memory: the app leaves `run.txt`, what its last run said, in their `~/Library/Application Support/`, in the
folder that has the app's identifier. Player preferences live alongside it. If you want a report from a player that you can play again, that is one line: `KEPT.md`.

**A page for a browser:** `./duniya page` makes a folder in `out/` that any web server can show, from any path. It says how large it is, in which browser it was
tried and how to look at it here. Its sound begins at the first click or key, as every browser wants it. It wants a keyboard and a mouse or a gamepad, and a browser with
WebGPU; another browser is told so in words. Until then `f.waits` is true in `words.blood`: say
there what the hands do. While it loads the page shows a plain line; `"page": { "front": "page/front.html" }` in `app.json` puts HTML of your own before it, with its `<style>`
(`body[data-now=loading]`, `ready` and `playing`, and `--loaded` from 0 to 1, are there for it).

## More than that

[MORE.md](MORE.md) has each of these as pieces of code, in an order in which they can be put in. All are run by a test of the engine.

- **Somebody else:** `people: [kit.person("guard", kit.at(..), 90.0)]` in the level; in `after`, `g.folk.begin(LEVEL, g.torch)`, then `g.folk.goes(LEVEL, "guard", kit.at(..), 1.4)`.
  They find the way round walls, crates, shut gates and each other. `g.folk.heads(..)` answers `.Goes`, `.There`, `.NoWay` or `.Waits`; `step` says where each is, what they do and why they do
  not get there. `.goes().rests().rests_by(..)` behind a piece makes a lift of it that they wait for and ride.
- **Clothes:** `player: kit.you().with(.Coat, kit.rgb(..)).with(.Hat, kit.rgb(..))` in the level, and the same words behind a `kit.person(..)`: coats, a raincoat with its hood up or
  down, a jacket, a skirt, hats, a scarf, a pack, boots. `./duniya words Wear` has them all.
- **One who hunts:** `g.folk.hunts(LEVEL, "guard", GUARD)`, with a `kit.Hunter` of numbers: a round, how far and wide it sees, what it hears. It answers what he is doing and
  whether he has caught the player. What follows is yours: `kit.puts(LEVEL, "player", ..)` sets somebody elsewhere at once. For another kind of hunter copy `minds/hunter.blood` and change it.
- **Somebody who plays against you,** on wheels, on foot or at sea: `kit.Mind` tries futures by your game's own rule. `MINDS.md` has the parts and a game of two.
- **A mind that is no hunter's:** the parts are there for anybody: `kit.sees`, `g.folk.hears`, `kit.Gauge`, `g.folk.follows`, `.flees`, `.circles`, `.goes_round`. MORE.md has a cat made of them.
- **Asking the world:** `kit.between`, `kit.is_seen`, `kit.TORCH.shines_on`, `kit.lamp_shines_at`, `kit.lamp_shines_on`, `kit.depth_of`, `kit.stands_on`.
- **Water:** `pools: [kit.Pool { name: "pool", .. }]`, `kit.fills(LEVEL, "pool", height, seconds)`. What is light enough floats up with it. `look: kit.DARK_WATER` for a night.
  Nobody swims.
- **Lamps that move:** `wire` and `sway` hang one and swing it; `.turns(24.0)`, `.carried("guard")` behind a lamp, or `g.say.moves(..)`. What is `.with("NAME")` goes along.
- **A scene:** a `kit.Scene` of acts by the second, played by `g.playing.plays(..)`. It gives the picture back with no cut, and Enter skips it.
- **What is heard, all of it yours:** `kit.made("bell", [..])` puts a sound together from layers, `kit.sounds` in the door says after each tick which voices sound, where and how, `kit.mix` which goes down under
  which, `kit.tempo(120.0, 4)` keeps time in music. SOUND.md.
- **Sounds of your own:** WAV files in `sounds/`, named in the level: once at a place, or a loop at a place, on a thing, or everywhere.

`step 60 --press torch` presses what does the action `torch` once, `--hold softly` holds it as long as the step is; both take several names, `--press jump,use`. The names are those of `HANDS` in `feel.blood`.

Every picture stays in `.duniya/looks`, some megabytes each. It is yours to empty.

## For a person

`./duniya play` opens a window: W A S D and the mouse, Shift to run, Space to jump, E to do what the prompt says, F for the torch, Escape for the menu; or a
gamepad. While it is open it takes every change of the files by itself. `./duniya play --unseen FILE` goes through the same loop with no window and no
sound. **Do not open a window or make a sound on somebody's machine unasked.**

What was played is kept as `.duniya/play/session.tape`: `./duniya session-new again`, then `./duniya tape-run .duniya/play/session.tape --session again`,
and you stand where they stood and can `look` at what they saw.

## A model of your own

The round step called `stand` in the middle of the yard is left empty for one. Put the file into a folder `props` beside `game`, and a line into the
list in `level.blood`. The first is a figure with a clip of its own, the second something that can be pushed:

```blood
        kit.model("props/keeper.glb", kit.at(0.0, 0.4, -0.5)).turned(kit.at(0.0, 180.0, 0.0)).named("keeper").plays("first")
        kit.model("props/chest.glb", kit.at(-3.1, 0.0, -0.6)).named("chest").loose(18.0)
```

Then `./duniya swap` and `./duniya look --cut keeper`. The place in the line is where the middle of its **foot** stands. With neither `.loose(kg)` nor `.goes()`
it stands for good; `.air()` is only seen. What one bumps into is chosen by a rule: `./duniya show chest` says what it was and why, how large the thing is and
what of the file is not shown, and `.bumps(.Box)` is a choice of your own. A file that was written again is taken by the next `swap`, or by the open window.

**Out of the program that made it:** one binary `.glb` with its pictures in it (an `.fbx` is taken too, with its pictures beside it), in metres, y up, the front along +z, named by what it is (`barrel.glb`: then a
wrong unit is found). Up to 20,000 triangles for a thing and one or two materials; pictures of 1024 dots at most, larger ones are made smaller; clips baked to the bones, walking on the
spot. Not packed with Draco or meshopt. `./duniya guide models` has all of it, with what does not come.

**Something to put in at once**: `./duniya thing --list` has forty things and creatures from a shelf, `./duniya thing crate` writes `things/crate.glb`, and `./duniya thing crate --code` gives you its program to change.

**With no such program**: a wheel, a chair, a tree or a sheet of tiles is made by a small Blood program of your own, `./duniya thing make things/make/wheel.blood`: `./duniya guide making`. `./duniya thing check FILE` says
what is wrong with any model part by part, and `./duniya thing look FILE` draws it from all sides without a chip.

`./duniya app` and `./duniya page` carry the models, pictures and skies that the game names. Each folder of them wants a `credits.txt`, as `props/credits.txt`, that says who made each and on which terms it may be given away.

## What is not there

Simulated cloth, conversations between characters, posts and cover for those who hunt, and general saved games. For faces with bones see `duniya words Face`. For long sounds played from a file see `SOUND.md`. On Linux, `look` uses daylight unless the daemon starts with `DUNIYA_SLOW_LIGHT=1`. The Bare starter runs in an X11 window with Mesa llvmpipe and `play --quiet`. No packaged Linux app.
