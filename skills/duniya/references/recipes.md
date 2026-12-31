# Recipes: from the yard to a street at night

Each is a few lines for a game that `duniya new` made, and says where each block goes. A test of the engine puts all of them into a new yard and draws
them, so they build as they stand. Then `./duniya swap`, `./duniya look --view ..`, and **open the picture**: change one number, look again.

A whole corner of a street, stall and all, is `pkg/kit/tools/corner/` in the engine's folder: 145 lines of the same words, to read or to begin from.

Three rules make most of a scene:

- **What glows lights nothing.** `glow`, a sign, a window, a tube are seen; the light on the wall beside them is a lamp's. Give both the same name (the
  last argument of `kit.sign`, `kit.lantern`, `kit.tube`, or `.with("name")` on any piece) and they flicker, dim and swing together.
- **Few lights, far apart in colour**: one warm and near, one cold and far, and wet ground (`wet: 0.8` and up) to show each twice.
- **A light can be too bright.** `look` says what is burnt out. A `glow` of 0.5 to 2 has a colour, at 4 it is pale and at 20 white. The glare (`bloom`) starts at `bloom_from`.

The words: `kit.Look` in `light.blood` is the air and the camera, and has every number with what it does. `./duniya words` lists all that the kit
has, and `./duniya words awning` says one in full, with every field and its unit.

## A lantern that sways

`level.blood`, into `let all`:

```blood
        kit.cable(kit.at(-7.0, 4.1, 2.6), kit.at(7.0, 4.1, 2.6), 0.5, 0.012, kit.PAINTED.tinted(kit.rgb(0.02, 0.02, 0.02)))
```

`level.blood`, above `kit.Level {`:

```blood
    kit.add(mut all, kit.lantern(kit.at(0.0, 3.0, 2.6), 0.24, 0.42, kit.rgb(1.8, 0.28, 0.10), "red"))
```

`light.blood`, into `lamps`:

```blood
        kit.Lamp { name: "red", at: kit.at(0.0, 3.0, 2.6), colour: kit.rgb(13.0, 3.2, 1.4), reach: 9.0, flicker: 0.15, glass: 0.0, wire: 0.6, sway: 6.0 }
```

The lamp and the lantern have one place and one name. `wire` is what it hangs on, drawn up from the lamp; `sway` is in degrees. A lamp with no `to` shines to
all sides and throws no shadow. `step 20`, look, `step 20`, look: it has moved.

```sh
./duniya look --view from:-2.6,1.6,-1.2:at:0,2.4,2.6
```

## A lit sign with a puddle under it

`level.blood`, into `let all`:

```blood
        kit.slab(kit.at(-7.0, -0.1, -0.4), kit.at(-2.4, 0.004, 3.8), kit.Stuff { wet: 1.0, ..kit.ASPHALT })
```

`level.blood`, above `kit.Level {`:

```blood
    kit.add(mut all, kit.sign(kit.at(-6.93, 2.2, 1.6), 1.9, 0.7, 90.0, "OPEN\nALL NIGHT", kit.rgb(1.7, 0.16, 0.08), kit.rgb(0.05, 0.02, 0.03), "sign"))
```

`light.blood`, into `lamps`:

```blood
        kit.Lamp { name: "sign", at: kit.at(-6.5, 1.5, 1.6), colour: kit.rgb(9.0, 2.0, 1.2), reach: 7.0, glass: 0.0 }
```

`90.0` is where it looks: along +x, for it hangs on the west wall. `\n` ends a line. For a lit board with dark letters swap the two colours. Water lies where
the ground is low; asphalt has more hollows than tiles, and `puddles` is how large they are. A mirror is seen from low and far, not from above.

```sh
./duniya look --view from:-1.6,1.0,0.6:at:-6.9,0.3,1.6
```

## A steaming pot

`level.blood`, into `let all`:

```blood
        kit.box(kit.at(4.9, 0.79, -2.3), kit.at(1.3, 0.06, 0.7), kit.WOOD).rounded(0.008)
        kit.box(kit.at(4.9, 0.38, -2.3), kit.at(1.1, 0.76, 0.5), kit.PLANKS)
        kit.pot(kit.at(4.75, 0.82, -2.3), 0.17, 0.2, kit.STEEL)
        kit.bowl(kit.at(5.25, 0.82, -2.45), 0.09, kit.Stuff { colour: kit.rgb(0.5, 0.1, 0.06), rough: 0.25 })
        kit.bowl(kit.at(5.32, 0.82, -2.18), 0.09, kit.Stuff { colour: kit.rgb(0.5, 0.1, 0.06), rough: 0.25 })
```

`light.blood`, into `lamps`:

```blood
        kit.Lamp { name: "bulb", at: kit.at(4.9, 2.05, -2.3), to: .Some(kit.at(4.9, 0.8, -2.3)), colour: kit.rgb(11.0, 6.4, 2.8), wide: 130.0, soft: 0.7, reach: 7.0, glass: 0.045, wire: 0.6, sway: 1.5 }
```

`light.blood`, into `effects`:

```blood
        kit.steam(kit.at(4.75, 1.0, -2.3), 0.22).much(0.5)
```

Steam is white by what lights it: put a lamp over it or behind it. `kit.lathe` turns any round thing from (radius, height) after (radius, height).

```sh
./duniya look --view from:3.5,1.5,-1.4:at:5.0,1.05,-2.4
```

## An awning in the rain

`level.blood`, above `kit.Level {`:

```blood
    kit.add(mut all, kit.awning(kit.at(-3.0, 2.75, -8.0), 3.0, 1.4, 0.55, 0.0, kit.rgb(0.55, 0.05, 0.04), kit.rgb(0.75, 0.70, 0.58)))
    kit.add(mut all, kit.window(kit.at(-3.0, 1.55, -8.0), 1.8, 1.0, 0.0, kit.rgb(2.2, 1.2, 0.5), kit.PAINTED.tinted(kit.rgb(0.03, 0.10, 0.09)), ""))
```

`light.blood`, into `lamps`:

```blood
        kit.Lamp { name: "under-awning", at: kit.at(-3.0, 2.2, -7.3), colour: kit.rgb(7.0, 3.8, 1.6), reach: 6.0, glass: 0.0 }
```

The cloth glows because a lamp hangs under it and cloth is `thin: 0.3`. How hard it rains is `rain` in `NIGHT`, 0 to 1.

```sh
./duniya look --view from:-0.6,1.6,-3.9:at:-3.0,1.8,-8.0
```

## A flickering tube

`level.blood`, into `let all`:

```blood
        kit.tube([kit.at(2.2, 2.9, -7.94), kit.at(2.2, 3.2, -7.94), kit.at(3.0, 3.2, -7.94), kit.at(3.0, 2.3, -7.94), kit.at(3.3, 2.3, -7.94), kit.at(2.6, 1.75, -7.94), kit.at(1.9, 2.3, -7.94), kit.at(2.2, 2.3, -7.94), kit.at(2.2, 2.9, -7.94)], 0.014, kit.rgb(0.25, 2.2, 1.9), "tube")
```

`light.blood`, into `lamps`:

```blood
        kit.Lamp { name: "tube", at: kit.at(2.6, 2.5, -7.4), colour: kit.rgb(1.4, 7.0, 6.2), reach: 6.0, flicker: 0.85, glass: 0.0 }
```

`flicker` 0.1 is a steady old tube, 0.85 one that is about to go. `step 6` between two looks to see it.

```sh
./duniya look --view from:1.6,1.6,-4.4:at:2.6,2.3,-8.0
```

## Dust in a cone of light

`light.blood`, into `lamps`:

```blood
        kit.Lamp { name: "beam", at: kit.at(-1.6, 4.4, 15.4), to: .Some(kit.at(0.5, 0.0, 13.6)), colour: kit.rgb(120.0, 104.0, 78.0), wide: 30.0, soft: 0.25, reach: 14.0, glass: 0.0 }
```

`light.blood`, into `effects`:

```blood
        kit.dust(kit.at(-2.0, 0.1, 12.0), kit.at(2.0, 4.2, 16.4))
```

A beam is seen by `air` in `NIGHT`: 0.012 is a clear night, 0.03 a smoky room. A narrow cone with a hard edge (`soft: 0.25`) reads best.

```sh
./duniya look --view from:0.9,1.5,9.4:at:-0.4,2.0,15.0
```

## A lamp post, and a fire in a drum

`level.blood`, into `let all`:

```blood
        kit.lathe(kit.at(-4.6, 0.0, 4.4), [(0.0, 0.0), (0.27, 0.0), (0.28, 0.75), (0.25, 0.75), (0.24, 0.45), (0.0, 0.45)], kit.IRON)
```

`level.blood`, above `kit.Level {`:

```blood
    kit.add(mut all, kit.post(kit.at(5.6, 0.0, 3.0), 3.3, 0.8, 270.0, kit.PAINTED.tinted(kit.rgb(0.04, 0.09, 0.08))))
```

`light.blood`, into `lamps`:

```blood
        kit.Lamp { name: "post", at: kit.post_lamp(kit.at(5.6, 0.0, 3.0), 3.3, 0.8, 270.0), to: .Some(kit.at(4.6, 0.0, 3.0)), colour: kit.rgb(34.0, 25.0, 13.0), wide: 120.0, soft: 0.7, reach: 10.0, glass: 0.07 }
```

`light.blood`, into `effects`:

```blood
        kit.fire(kit.at(-4.6, 0.5, 4.4), 0.34)
```

A fire brings its own light. It, smoke and sparks can stand anywhere; nothing takes fire by them.

```sh
./duniya look --view from:0.4,1.8,-6.6:at:0.4,1.3,4.4
```

## A power cut, and a gate that throws up dust

`light.blood`, into `effects`:

```blood
        kit.puff(kit.at(0.0, 0.1, 6.0), 2.2).named("gate-dust").waits()
```

`light.blood`, into `changes`:

```blood
        kit.Change { name: "dark", look: kit.Look { lamps: 0.0, exposure: 2.2, ..NIGHT } }
        // The sky turns grey by itself, five minutes from the start and over two.
        kit.Change { look: kit.Look { above: kit.rgb(0.20, 0.23, 0.30), below: kit.rgb(0.07, 0.07, 0.07), sky: kit.rgb(0.16, 0.19, 0.26), rain: 0.0, mist: 0.06, exposure: 1.1, ..NIGHT }, from: 300.0, over: 120.0 }
```

`game.blood`, into `State`:

```blood
    cut: f32 = 0.0,
    dusty: f32 = 0.0,
```

`game.blood`, at the end of `happens`:

```blood
    let moves = g.gate > 0.0 && g.gate < 1.0
    // As long as the gate moves there is dust, and it takes two seconds to settle.
    kit.fade(mut g.dusty, moves, 0.3, 2.0)
    g.say.dims(LIGHT, "gate-dust", g.dusty)
    // The light goes in the moment the gate begins to open, and comes back when it is up.
    kit.fade(mut g.cut, moves, 0.05, 0.6)
    g.say.dims(LIGHT, "dark", g.cut)
```

`g.say.dims(LIGHT, NAME, 0 to 1)` reaches a lamp, an effect that has a name and a change, all three. Say it in every tick: what nobody speaks of is as the
light file has it.

```sh
./duniya step 420 --to 0,4.6
./duniya step 60 --hold use
./duniya look
./duniya step 260
./duniya look
```

## A picture and a shape of your own

`level.blood`, into `let all`:

```blood
        // A poster: its colour by its place, 0 to 1 from the left and from the top. `true` instead of `false` and it gives light.
        kit.face(kit.at(-5.0, 1.7, 5.98), 0.8, 1.1, kit.PAPER).turned(kit.at(0.0, 180.0, 0.0)).shows(kit.painted(96, 128, false, { x, y => if (x - 0.5) * (x - 0.5) + (y - 0.4) * (y - 0.4) < 0.06 { kit.rgb(0.62, 0.08, 0.05) } else { kit.rgb(0.55, 0.48, 0.34).scale(0.5 + 0.5 * y) } }))
        // A roof tile leaning at the wall: points, and three corners a triangle, counter-clockwise from outside.
        kit.mesh(kit.at(-3.4, 0.0, 5.6), kit.Mesh { points: [kit.at(-0.3, 0.0, 0.0), kit.at(0.3, 0.0, 0.0), kit.at(0.0, 0.9, 0.3), kit.at(0.0, 0.0, 0.4)], corners: [0, 2, 1, 0, 3, 2, 3, 1, 2, 0, 1, 3] }, kit.STONE)
```

A thing that you place a hundred times costs its shape once. What one bumps into: a box, a ball, a pillar and a turned thing always, a pipe from 3 cm on, your
own mesh as it is; cloth, cables, faces and whatever is `.air()` never.

```sh
./duniya look --view from:-3.6,1.6,2.6:at:-4.2,1.2,6.0
```

## A model from a file

A `.glb` in the game's folder, `props/keeper.glb` here, is a piece like the others. The first is a figure with a clip of its own, on the step that is empty for it;
the second lies there and can be pushed.

`level.blood`, into `let all`:

```blood
        kit.model("props/keeper.glb", kit.at(0.0, 0.4, -0.5)).turned(kit.at(0.0, 180.0, 0.0)).named("keeper").plays("first")
        kit.model("props/chest.glb", kit.at(-2.6, 0.0, -1.9)).named("chest").loose(18.0)
```

```sh
./duniya show chest
./duniya look --view from:-1.2,1.7,-4.6:at:-0.5,0.9,-0.4
```

The place is where its foot stands. `show` says how large it is, what one bumps into and why, and what of the file is not shown. `./duniya guide models` has all its words, and what comes
well out of a model maker: one binary `.glb`, metres, y up, front along +z, up to 20,000 triangles, one or two materials, pictures of 1024 dots. An app and a page carry it, and
want `props/credits.txt` that says whose it is. A file you wrote again is taken by the next `swap`. A scene that is lit for made shapes suits a model as well: hang a lamp near it, for
metal and glass show what they mirror.

## A part of a model that moves

The wheels of a kart, a lid, a propeller, a turret. The level says which parts of the file the game moves, by the names they have there, and after each tick the game hands over how each one is.
Here is a cart, `props/cart.glb`, that goes to and fro on wheels that roll, with a turret that looks round.

`level.blood`, into `let all`:

```blood
        kit.model("props/cart.glb", kit.at(-4.6, 0.0, -1.0)).named("cart").goes().parts(["wheel_fl", "wheel_fr", "wheel_rl", "wheel_rr", "turret"])
```

`game.blood`, into `State`:

```blood
    /// How far the cart has gone, in metres.
    gone: f32 = 0.0,
```

`game.blood`, at the end of `happens`:

```blood
    let was = g.gone
    g.gone = 1.5 * (api.World.tick().to_f32() * 0.02).sin()
    if g.gone != was { let _ = api.World.set_target(kit.body(LEVEL, "cart"), kit.at(-4.6, 0.0, g.gone - 1.0).raw(), api.UPRIGHT) }
```

`door.blood`, into `table`:

```blood
    kit.model_parts<State>(mut t) { g =>
        // A wheel of 15 cm has turned by the way over its radius.
        let roll = kit.at(g.gone / 0.15 / kit.TO_RADIANS, 0.0, 0.0)
        let out = [kit.model_part("cart", w).turned(roll) for w in ["wheel_fl", "wheel_fr", "wheel_rl", "wheel_rr"]]
        out.push(kit.model_part("cart", "turret").turned(kit.at(0.0, 60.0 * g.gone, 0.0)))
        out
    }
```

```sh
./duniya step 40
./duniya show cart
./duniya look --view from:-2.6,1.3,1.6:at:-4.6,0.4,-0.2
```

Degrees are about the model's own x, y and z: y is up and z is where its front is. A front wheel is `.turned(kit.at(roll, steer, 0.0))`. A steering wheel on a slanted column is
`.turned(kit.at(0.0, steer, 0.0)).by_its_own()`: about the axes that the part has in the file. `show` says where each part turns; one whose origin lies elsewhere than its hinge is told
`.through(kit.at(..))`. It is a picture and nothing else: what one bumps into stays as it was, and no state and no tape holds it. A name that the file does not have is refused with those it has.

## Things the game makes and shows

Coins, bullets, cards, notes that fall, foes: what comes and goes is no piece of the level. The level names the forms there are, and after each tick the game hands over a list of what is there now:
which form, a number of its own, and where. Here eight coins turn in the air until somebody walks through them.

`level.blood`, into `kit.Level`:

```blood
        forms: [kit.pillar(kit.at(0.0, -0.02, 0.0), 0.17, 0.04, kit.Stuff { rough: 0.3, ..kit.WHITE }).turned(kit.at(90.0, 0.0, 0.0)).named("coin")]
```

`game.blood`, into `State`:

```blood
    /// The coins that were taken, by number.
    taken: Vec<u64> = [],
```

`game.blood`, at the end of `happens`:

```blood
    for i in 0u64..8 { if !g.taken.contains(i) && coin_at(i).sub(kit.player()).length() < 1.2 { g.taken.push(i); g.say.plays(.Click, coin_at(i), 0.6) } }
```

`coins.blood`, a new file:

```blood
namespace game

fn coin_at(i: u64) -> kit.V3 { kit.at(-4.2 + 0.7 * i.to_f32(), 1.1, 1.2) }

fn coins(g: State) -> Vec<kit.Shown> needs { api.World } {
    let turn = api.World.tick().to_f32() * 3.0
    [kit.shown("coin", i, coin_at(i)).turned(kit.at(0.0, turn + 20.0 * i.to_f32(), 0.0)).tinted(kit.rgb(1.0, 0.62, 0.16)) for i in 0u64..8 if !g.taken.contains(i)]
}
```

`door.blood`, into `table`:

```blood
    kit.shows<State>(mut t) { g => coins(g) }
```

```sh
./duniya step 20
./duniya list
./duniya show shown/coin-3
./duniya look --view from:-1.8,1.9,-2.2:at:-1.8,1.0,1.2
```

The number is how one is known from tick to tick: the picture has it on its way between two, and one whose number is new is simply there. `.sized(..)` makes it larger or flat, `.glows(0.4)` dims
what its stuff glows, `.seen_to(40.0)` leaves it out from afar, `.jumps()` says that it was never between here and where it was, `.moves(kit.model_part(..))` turns a part of a form that is a model,
and `kit.shown_as("crate", 1, body)` lies as a body does that `api.World.make_box` made. All of one form are one mesh and one draw, so three thousand are no matter for the picture; the list costs the
game about a third of a millisecond for each thousand. It is a picture and no more: nobody bumps into it, and no state, tape or hash has it. A form's name that the level does not have is refused by
`load`, and said by the `step` or `swap` after which the game first asked for it.


## A swarm that goes by a rule of its own

Birds, fish, bees, leaves in a gust, sparks, spray: thousands of small things that the GAME moves. The game has whatever list it likes, moves it by whatever rule it likes, and after each tick hands over where each is and how fast it goes. All of
one kind are one draw. Here four hundred bees go round the round step in the middle of the yard, each on its way to a place of its own, and out of the way of whoever comes near.

`bees.blood`, a new file:

```blood
namespace game

@derive(Copy, std.Json) pub struct Bee { at: kit.V3 = kit.V3 {}, goes: kit.V3 = kit.V3 {} }
/// Two triangles for a wing, and a body: for one of size 1, x to its left, z ahead. The last number is how far that corner swings with the beat.
const BEE: Vec<kit.Tip> = kit.both_sides([kit.tip(0.0, 0.0, 0.1, 0.0), kit.tip(0.0, 0.0, -0.1, 0.0), kit.tip(0.5, 0.0, 0.0, 0.3), kit.tip(0.0, 0.12, 0.0, 0.0), kit.tip(0.0, 0.0, 0.4, 0.0), kit.tip(0.0, 0.0, -0.4, 0.0)])

/// THE RULE. Each is drawn to where it wants to be now, and away from the player.
fn bees_go(mut all: Vec<Bee>, tick: u64) needs { api.World } {
    if all.is_empty() { for i in 0u32..400 { all.push(Bee { at: kit.at(kit.chance(i.to_f32(), 0.5, 1) * 4.0 - 2.0, 1.5, kit.chance(i.to_f32(), 0.5, 2) * 4.0) }) } }
    let you = kit.player().add(kit.at(0.0, 1.0, 0.0))
    for i in 0..all.len() {
        let a = tick.to_f32() * 0.02 + i.to_f32() * 2.4
        let want = kit.at(1.2 * std.f32.sin(a), 1.4 + 0.5 * std.f32.sin(a * 1.7), 1.2 * std.f32.cos(a * 1.1))
        let off = all[i].at.sub(you)
        let flees = if off.length() < 1.2 { off.scale(9.0) } else { kit.V3 {} }
        all[i].goes = all[i].goes.scale(0.96).add(want.sub(all[i].at).scale(0.08)).add(flees.scale(1.0 / 60.0))
        all[i].at = all[i].at.add(all[i].goes.scale(1.0 / 60.0))
    }
}
fn bees_shown(all: Vec<Bee>) -> kit.Throng needs { api.World } {
    let out = kit.throng(.Winged).of(BEE).coloured(kit.rgb(0.75, 0.45, 0.08))
    for i in 0..all.len() { out.put(all[i].at, all[i].goes, 0.05, api.World.tick().to_f32() * 0.37 + 0.1 * i.to_f32(), 0.0, 1.0, 0.0) }
    out
}
```

`game.blood`, into `State`:

```blood
    bees: Vec<Bee> = [],
```

`game.blood`, at the end of `happens`:

```blood
    bees_go(mut g.bees, api.World.tick())
```

`door.blood`, into `table`:

```blood
    kit.throngs<State>(mut t) { g => [bees_shown(g.bees)] }
```

```sh
./duniya step 200
./duniya look --view from:3.0,1.8,-2.0:at:0.0,1.4,0.0
```

`.Winged` heads where it goes; `.Soft` is a round dot, for fireflies; `.Flat` lies level, for foam or light on water, and is a ring with `leans`; `.Streaks` is as long as it goes while the shutter is open, for spray. With `.glowing(light, hides)` it shines.
They meet nothing, throw no shadow and stand in no report. **A state is written out as text in every tick, for its hash**: some hundreds of things in it are nothing, some thousands cost more than the rest of a game. Then let the list's type write its bits (a `std.Json` of
its own), and answer for the hash yourself: `fn hash_now(mut g: State) -> u64` beside `hash` in `door.blood` may leave the list out and mix in a number of its own for it.

## A crowd, each built otherwise

Two dozen people who stand about and are two dozen people: tall and small, broad and slight, in colours of their own. How somebody is built is `kit.Build`: metres from sole to crown, and how many times as broad, as long in the
leg and as large in the head as is usual for that height. They walk with the stride their legs have. Nobody bumps into anything otherwise for it.

`level.blood`, into `kit.Level`:

```blood
        people: crowd(),
```

`crowd.blood`, a new file:

```blood
namespace game

/// Numbers that look thrown and are the same each time: part of one, from 0 to 1.
fn part(i: u32, k: u32) -> f32 { ((i * 7919 + k * 104729) % 1009).to_f32() / 1009.0 }

fn crowd() -> Vec<kit.Person> {
    let out: Vec<kit.Person> = []
    for i in 0u32..24 {
        let coat = kit.rgb(0.05 + 0.4 * part(i, 1), 0.05 + 0.3 * part(i, 2), 0.05 + 0.4 * part(i, 3))
        let who = kit.person("guest-$i", kit.at(-5.2 + 0.8 * (i % 6).to_f32(), 0.0, 1.4 + 0.8 * (i / 6).to_f32()), 150.0 + 60.0 * part(i, 4))
            .built(kit.Build { tall: 1.55 + 0.4 * part(i, 5), broad: 0.88 + 0.3 * part(i, 6), legs: 0.97 + 0.06 * part(i, 7) })
        out.push(match i % 3 { 0 => who.with(.Coat, coat).with(.Hat, coat), 1 => who.with(.Jacket, coat), _ => who.with(.Shirt, coat).with(.Skirt, kit.rgb(0.1, 0.1, 0.12)) }.coarse(2.0))
    }
    out
}
```

```sh
./duniya look --view from:-2.6,2.6,-3.4:at:-3.2,0.9,2.6
```

Those who wear the same share it, whatever its colours and however they are built, so the hundredth costs little more than the second. A level takes 400. `.coarse(2.0)` lets a coarser mesh stand for one who is small in
the picture a little sooner; 4 is hard to see on one of hundreds who move. Send them somewhere with `g.folk.goes(..)`.

## A map in a corner, and a screen that shows another place

A picture can be made of several, and each is a line: what it looks through, and where it stands. The first here is the player's own, the second a map from above in a corner, and the third is no part of
the picture: a camera in the alley, whose picture stands on a screen in the yard. It is drawn only while somebody sees that screen.

`level.blood`, into `let all`:

```blood
        kit.box(kit.at(-0.9, 1.75, 1.6), kit.at(1.5, 0.94, 0.06), kit.IRON).named("monitor").shows(.View)
        kit.box(kit.at(-0.9, 0.64, 1.6), kit.at(0.08, 1.28, 0.08), kit.IRON)
```

`panes.blood`, a new file:

```blood
namespace game

fn panes(_g: State) -> Vec<kit.Pane> { [
    kit.pane("me").of(0)
    kit.pane("map").part(0.74, 0.04, 0.23, 0.36).through(kit.eye(kit.at(0.0, 30.0, 0.0), kit.at(0.0, 0.0, 0.0)).flat(16.0)).without([.Fog, .Weather, .Glare, .Mirrors])
    kit.pane("alley").on("monitor").through(kit.eye(kit.at(-1.6, 3.4, 7.2), kit.at(0.4, 0.6, 13.0)).wide(60.0))
] }
```

`door.blood`, into `table`:

```blood
    kit.panes<State>(mut t) { g => panes(g) }
```

```sh
./duniya step 20
./duniya look
./duniya look --view from:-1.5,1.9,-1.4:at:-0.9,1.7,1.6
./duniya look --pane map
./duniya look --pane alley
```

Two at one screen are two such lines: `kit.pane("left").part(0.0, 0.0, 0.497, 1.0).of(0)` and `kit.pane("right").part(0.503, 0.0, 0.497, 1.0).of(1)`, each behind the walker of its seat, or
`.sees(kit.View { about: .Some(g.cart), through: true, .. })` behind anything else (`through`, or the camera stands on the body it is about). `kit.cell(i, beside, under, gap)` is a field of a grid.
The list is new after each tick, so a part that is a number of the game's slides, and one that is not in it is gone. A mark is laid in one of them by `.seen_in("left")`: it stays off that player's
figure, and its arrow stands at that part's rim. Who has a seat hears; of two who hear one sound the nearer does. Each part costs what its dots cost, and what it is `without` it does not pay for;
shadow maps, figures and shapes are made once for all. A map that is `.without([.Light, .Smooth, ..])` and the rest of the list is a drawing in plain colours, in one pass, and in a corner costs next to nothing.
`kit.pane_under(panes(g), p.x, p.y)` says which one a pointer is in. A mirror to drive by is `.on("mirror").mirrors()` through `kit.in_mirror(eye, middle, out)`. None of it is in the state or on a
tape: `film --pane map` films one of them from a tape that knows nothing of it.

## When it is too much

`look` says `TOO MUCH`, with what to do: more than six cones that want shadows in one view, too many triangles, too much rain. A level holds 5,000 pieces, 60 of them loose or sent (what the game
shows by `kit.shows` is none of them and has no limit), 64 lamps, 24 effects and 32 pictures (a pattern counts two, a sign or a window one); more is refused by name. `fine: lighter(1)` in `LIGHT`, up to 3, is
for a slower machine, and `ms` in `kit.Fine` has the dots follow the time.

**What is far has fewer triangles, by itself**, and nobody sees it: a coarser mesh stands for a thing where it is off by less than a dot. Say `.coarse(3.0)` behind a piece or a form of which hundreds stand about, and it may be off by three;
`.coarse(0.0)` and it never is. `coarse` in `kit.Fine` is multiplied with all of them: `fine: kit.Fine { coarse: 0.0 }` for a picture of few dots, where each one counts.

`film` says what a frame takes: `./duniya film out/look.mp4 --ticks 120` and read `cost`. A frame at 60 a second has 13.5 ms; the corner takes 9.7 on an
Apple M3. Other work on the machine makes it more.
