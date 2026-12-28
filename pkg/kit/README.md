# kit

What a game of your own is said with: its level, its light, what can be read and heard, and the few things a game does in every tick. Plain values and
small functions. A hot image has these sources beside [`api`](../api/README.md)'s, so nothing is granted (`caps: []`).

```sh
bin/duniya new ../my-game         # a folder with a small game that runs at once, made from starter/
blood test pkg/kit                # the words of a level and a light: what is refused, and how it is said
python3 pkg/kit/tools/life.py     # people, water, a scene, sounds, lamps: the worked yard played, and every piece of a new folder's MORE.md
pkg/kit/tools/try.sh              # a stranger's trial: every command the new folder's AGENTS.md names, in a copy of the engine
python3 pkg/kit/tools/recipes.py  # every recipe of the skill put into a new yard, built, drawn (--keep DIR for the pictures; it wants a Mac)
python3 pkg/kit/tools/corner.py   # a street corner of 145 lines (tools/corner/) in a new game: walked round, looked at, timed; --page in a browser too
python3 pkg/kit/tools/plant.py    # one fault at a time, each of which a test must catch
```

| File | What is in it |
|---|---|
| `level.blood` | `Level`, `Piece`, `Stuff`; `slab`, `box`, `ball`, `pillar`, `stairs`, `mark`; `Pool`, `WATER`, `DARK_WATER`; what a piece can do: `.goes()`, `.loose(kg)`, `.air()`, `.turned(..)` |
| `model.blood` | `kit.model(FILE, PLACE)`: a `.glb` of the game's folder as a piece; `.plays`, `.scaled`, `.bumps`, `.underfoot`, `.by_origin`, `.any_size`; `Level.models` |
| `shapes.blood` | `lathe`, `bowl`, `pot`, `pipe`, `cable`, `cloth`, `face`, `boards`, `roof`; `mesh` and `painted` for a shape and a picture of your own |
| `dress.blood` | things of several pieces, for `kit.add(mut all, ..)`: `sign`, `window`, `lantern`, `awning`, `post`; and `tube` |
| `light.blood` | `Light`, `Lamp`, `Look` (air, rain, grade, glare), `Change` (what of it another value has when the game says so) |
| `effects.blood` | `smoke`, `steam`, `fire`, `puff`, `sparks`, `dust`, `fireflies`, `mist`, for the light's `effects` |
| `say.blood` | `Say`: prompts, lines, sounds and dimmed lamps, as a part of the game's state |
| `people.blood` | `Person`, `person(..)` in the level, and `you()`, the player; what they wear (`Wear`, `.with`, `.of`, `.dressed`; `NIGHT` is the player's who is told nothing); `Folk` in the state: `begin`, `goes`, `turns`, `hunts`, `noise`, `opens`, `forgets`; `Hunter`, a kind of hunter as numbers, and `Hunt`, what came of a tick of it; `puts` |
| `ask.blood` | What a game asks the world: `between`, `is_clear`, `in_cone`, `is_seen`; the torch (`torch_on`, `torch_shines_on`, `torch_shines_at`); water (`fills`, `water_level`, `depth_of`, `stepped_in_water`, `stands_on`) |
| `lamps.blood` | Lamps that move, beside those that swing on a wire (`light.blood`): `.turns`, `.carried`, `Say.moves`; `lamp_now`, `lamp_shines_at` |
| `scene.blood` | `Scene`, a table of acts by the second (`after(1.0).looks(..)`), and `Playing`, how far one is |
| `sounds.blood` | `sound(..)`, WAV files of the game's own: `.at`, `.on`, `.everywhere`, `.speech`; `Say.plays_own`, `Say.loud` |
| `do.blood` | `walk`, `slide`, `swing`, `turns`, `turned_about`, `stands_in`, `away`, `pressed`, `throws`; and `game`, which puts into an image's table what is the same in every game |
| `tools/yard/` | the worked example of all that: a guard on his round, a bottle to throw, a gate, a pool that drains, a scene at the start. A check and no game |
| `starter/` | the new game, as `duniya new` copies it. `{{NAME}}` and its like are filled in then |

**How a level reaches the engine.** `kit.game` names the entries `kit.level` and `kit.light` in the image's table, and they answer with these values.
[`stage`](../stage/README.md) makes the physics, the frame and the sounds of them. So a change of a level or a lamp builds the game's image and nothing of the
engine. The level is a constant, worked out by the compiler, so that `kit.body(LEVEL, "gate")` asks for no memory in a tick.

**A model** is a path and how it stands, so the level stays plain values and a constant. The program that asks the image for its level reads the files, from the
game's folder, before it makes the place (`stage.Said.with_models`), and [`props`](../props/README.md) makes the shape and the look of them. An app is told by
its own level which files to carry (`pkg/ship`).

**The same words as the stall's.** `scenery` makes every picture and shape by rule and `stage` puts them on, for a new game as for `examples/ramen`. A stuff's `colour`
is what the surface is on the whole; its pattern only says where it is lighter, darker, rough or wet. `duniya words` lists it all, from these sources.

**What is held.** `Level.fault` and `Light.fault` say in words what cannot be, and name the piece. What a game says (`Say`) is in its state, so it is in the
hash and a tape says the same again. The light decides nothing: two lights over one level give the same world.

**Who thinks for the people.** The image cannot: the mesh of the ground and the walls are the host's, and an image may have no part of the physics. So what
one of them remembers lies in the game's state (`Folk`), as numbers that only the engine reads, and goes over to the host for a tick's thought and back
([`play`](../play/README.md#those-who-walk-by-themselves)). A rewind, a tape, a snapshot and a swap have it with everything else. The numbers of a `Hunter` are not in it:
they are handed over in every tick, so an edit of them holds from the next. A tick with six who hunt takes 22 to 30 us, physics and all, and asks for no
memory (a quiet Apple M4, a release build: `blood test --release pkg/stage -k "six who hunt" --show-output`; an image built for a swap is slower and was not timed). Its lamps and its sounds are only shown and heard: no hash knows of them, but what a game says of them (`Say`) is state, as its words are.

**What people wear** is only drawn: `pkg/stage` sews it once when the place is made and bends it in every picture. No state holds it and no hash knows of it.

**What a field costs.** `Say` and `Me` leave out of their text what was never said, so a game from before a word was added has the hashes it had.

**`FORM`** is the number of these words. A program and an image that were made from different forms refuse each other in words. Raise it when a field changes its meaning.
