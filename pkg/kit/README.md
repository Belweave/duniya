# kit

What a game of your own is said with: its level, its light, what can be read and heard, and the few things a game does in every tick. Plain values and
small functions. A hot image has these sources beside [`api`](../api/README.md)'s, so nothing is granted (`caps: []`).

```sh
bin/duniya new ../my-game         # a folder with a small game that runs at once, made from starter/
blood test pkg/kit                # the words of a level and a light: what is refused, and how it is said
pkg/kit/tools/try.sh              # a stranger's trial: every command the new folder's AGENTS.md names, in a copy of the engine
python3 pkg/kit/tools/recipes.py  # every recipe of the skill put into a new yard, built, drawn (--keep DIR for the pictures; it wants a Mac)
python3 pkg/kit/tools/corner.py   # a street corner of 145 lines (tools/corner/) in a new game: walked round, looked at, timed; --page in a browser too
python3 pkg/kit/tools/plant.py    # one fault at a time, each of which a test must catch
```

| File | What is in it |
|---|---|
| `level.blood` | `Level`, `Piece`, `Stuff`; `slab`, `box`, `ball`, `pillar`, `stairs`, `mark`; what a piece can do: `.goes()`, `.loose(kg)`, `.air()`, `.turned(..)` |
| `shapes.blood` | `lathe`, `bowl`, `pot`, `pipe`, `cable`, `cloth`, `face`, `boards`, `roof`; `mesh` and `painted` for a shape and a picture of your own |
| `dress.blood` | things of several pieces, for `kit.add(mut all, ..)`: `sign`, `window`, `lantern`, `awning`, `post`; and `tube` |
| `light.blood` | `Light`, `Lamp`, `Look` (air, rain, grade, glare), `Change` (what of it another value has when the game says so) |
| `effects.blood` | `smoke`, `steam`, `fire`, `puff`, `sparks`, `dust`, `fireflies`, `mist`, for the light's `effects` |
| `say.blood` | `Say`: prompts, lines, sounds and dimmed lamps, as a part of the game's state |
| `do.blood` | `walk`, `slide`, `swing`, `stands_in`, `away`, `pressed`; and `game`, which puts into an image's table what is the same in every game |
| `starter/` | the new game, as `duniya new` copies it. `{{NAME}}` and its like are filled in then |

**How a level reaches the engine.** `kit.game` names the entries `kit.level` and `kit.light` in the image's table, and they answer with these values.
[`stage`](../stage/README.md) makes the physics, the frame and the sounds of them. So a change of a level or a lamp builds the game's image and nothing of the
engine. The level is a constant, worked out by the compiler, so that `kit.body(LEVEL, "gate")` asks for no memory in a tick.

**The same words as the stall's.** `scenery` makes every picture and shape by rule and `stage` puts them on, for a new game as for `examples/ramen`. A stuff's `colour`
is what the surface is on the whole; its pattern only says where it is lighter, darker, rough or wet. `duniya words` lists it all, from these sources.

**What is held.** `Level.fault` and `Light.fault` say in words what cannot be, and name the piece. What a game says (`Say`) is in its state, so it is in the
hash and a tape says the same again. The light decides nothing: two lights over one level give the same world.

**`FORM`** is the number of these words. A program and an image that were made from different forms refuse each other in words. Raise it when a field changes its meaning.
