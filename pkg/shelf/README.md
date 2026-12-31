# shelf

Forty small things and six stuffs that a game can take at once, each made by a program of under a hundred lines with three numbers to change. They are no presets: a game copies the program and the hand that makes it, and changes both.

```sh
duniya thing --list                                              # all there are, by rows
duniya thing crate                                               # things/crate.glb, checked and drawn, in a twentieth of a second
duniya thing crate --list                                        # what can be changed about it, its clips, its parts
duniya thing house things/town.glb --with floors=3 --with wide=6 --with style=crooked
duniya thing bricks                                              # three pictures that repeat without a seam: colour, bumps, roughness
duniya thing blob --code                                         # things/make/blob.blood and style.blood: yours now
duniya thing-make things/make/blob.blood --word plump=1.4        # and made from there
blood test pkg/shelf                                             # all forty in three hands: whole, no foot slides, every number does something
```

[All of them on one page](../../docs/things.md), in the engine's own light.

| File | What is in it |
|---|---|
| `style.blood` | The hand: `Style` with sides, roundness, thickness, crookedness, and a colour and a kind of stuff for each of twenty words (`Of`). `plain()`, `crooked()`, `neon()`; what a program calls: `box`, `block`, `beam`, `log`, `turn`, `ball`, `pipe`, `lump`, `wears`, `begins`, `done` |
| `shelf.blood` | The list, `make`, `nearest` |
| the others | One thing each: `pub fn make(mut shop: forge.Shop)` |

```blood
let s = style.of(mut shop)                       // plain, unless the words say another
let m = s.begins("stool")
m.part("seat", s.box(0.4, 0.05, 0.4, .Wood).moved(forge.at(0.0, 0.45, 0.0)))
for x in [-0.15f32, 0.15] { for z in [-0.15f32, 0.15] { m.part("legs", s.log(forge.at(x, 0.0, z), forge.at(x, 0.44, z), 0.03 * s.fat, 0.025 * s.fat, .Dark)) } }
s.done(mut shop, m)
```

**A hand of your own** is one function in the `style.blood` of your game that answers a `Style`. Every thing you have copied is of that hand from then on.

**Who walks** has the clips `idle`, `walk`, `jump` and `hit` (the bird also `fly`). They play on the spot; the game moves the body. In one round of `walk` go: blob 0.5 m in 0.6 s, hound 0.5 in 0.7, bird 0.13 in 0.5, robot 0.74 in 0.9, listener 1.25 in 1.5, each times its size over the
usual one; then no foot slides (held by a test, 5 percent of a stride at most). `kit.shown(..).plays("walk", seconds)` takes a clip at any moment, `.out_of("idle", ..)` comes softly from another.

**Parts that turn**: `leaf` of the door, `lid` of the chest, `sails` of the windmill, `roller` and `bucket` of the well, `wheel_l` and the rest of the cart, `sail` and `rudder` of the boat, `handle` of the lantern: `kit.model_part`.

## What is weak

- 500 to 12,000 triangles each: right for tens, and for hundreds of one kind. There are no coarser forms for far off.
- Colours are at the points; no thing has a picture on it. The six stuffs are pictures for pieces of the level, and iron is no metal unless its piece is.
- In the crooked hand a wall's end is bent, so two walls side by side do not meet to the millimetre.
- The letters on a sign, the light of a lamp and the smoke of a fire are the level's.
