# To the next level, and back

Asked as: next level, change level, second level, load another level, go to another place, level select, portal, through a door into another room, scene change, switch scenes
![a cellar of brick with a candle and a glowing plate](pictures/next-level.webp)

A game has as many places as you write, each with its own light, and one state for all of them. Here whoever walks onto the glowing plate stands in a cellar, and its plate brings them back.

```blood
// cellar.blood, a new file:
namespace game
pub const CELLAR: kit.Level = kit.Level {
    name: "cellar", start: kit.at(0.0, 0.0, -3.0), facing: 0.0, open: 0.0, ways_in: [kit.way_in("stairs", kit.at(0.0, 0.0, -3.0), 0.0)]
    pieces: [
        kit.slab(kit.at(-4.0, -0.4, -4.0), kit.at(4.0, 0.0, 4.0), kit.PAVING), kit.slab(kit.at(-4.0, 2.6, -4.0), kit.at(4.0, 3.0, 4.0), kit.STONE)
        kit.slab(kit.at(-4.4, 0.0, -4.4), kit.at(-4.0, 3.0, 4.4), kit.BRICK), kit.slab(kit.at(4.0, 0.0, -4.4), kit.at(4.4, 3.0, 4.4), kit.BRICK)
        kit.slab(kit.at(-4.0, 0.0, 4.0), kit.at(4.0, 3.0, 4.4), kit.BRICK), kit.slab(kit.at(-4.0, 0.0, -4.4), kit.at(4.0, 3.0, -4.0), kit.BRICK)
        kit.slab(kit.at(-0.6, 0.0, 2.4), kit.at(0.6, 0.03, 3.6), kit.shining(kit.rgb(0.3, 1.2, 2.0))), kit.mark("plate", kit.at(-0.6, 0.0, 2.4), kit.at(0.6, 2.0, 3.6))
    ]
}
pub const CANDLES: kit.Light = kit.Light {
    lamps: [kit.Lamp { name: "candle", at: kit.at(1.5, 1.9, 0.0), colour: kit.rgb(9.0, 5.0, 2.0), reach: 9.0, flicker: 0.4 }]
    look: kit.Look { above: kit.rgb(0.03, 0.03, 0.04), below: kit.rgb(0.02, 0.02, 0.02), exposure: 1.6 }
}
/// Who stands on the plate is gone at the end of this tick. `.AsLeft`: the other place is as it was when they left it; `.New`: as the level has it.
fn goes_down(mut g: State) needs { api.World } {
    let here = kit.here(); if g.wait > 0 { g.wait -= 1; return }
    if kit.stands_in(if here == "cellar" { CELLAR } else { LEVEL }, "plate") { g.wait = 90; g.trips += 1; kit.goes(if here == "cellar" { "yard" } else { "cellar" }, .AsLeft, [kit.comes("stairs")]) }
}

// level.blood, into `let all`:
        kit.slab(kit.at(-2.4, 0.0, -2.4), kit.at(-1.2, 0.03, -1.2), kit.shining(kit.rgb(0.3, 1.2, 2.0)))
        kit.mark("plate", kit.at(-2.4, 0.0, -2.4), kit.at(-1.2, 2.0, -1.2))
// level.blood, into `kit.Level`:
        ways_in: [kit.way_in("stairs", kit.at(-2.3, 0.0, -3.4), 13.0)]
// game.blood, into `State`:
    /// How often they went, and ticks until the plate works again.
    trips: u32 = 0, wait: u32 = 0,

// game.blood, in place of `happens`:
fn happens(mut g: State) needs { api.World } {
    g.say.begin()
    moves(mut g)
    // What is of the yard is asked in the yard. Whoever asks for the gate from the cellar is stopped, and told so.
    if kit.here() != "yard" { return }
    if kit.away(LEVEL, "gate") < 2.2 { g.say.offers("use", "Open the gate"); if kit.hand(HANDS, 0).pressed("use") { g.opened = true } }
    kit.slide(mut g.gate, LEVEL, "gate", g.opened, kit.at(0.0, 2.6, 0.0), 3.4)
}
// game.blood, in place of `after`:
fn after(mut g: State) needs { api.World } { goes_down(mut g) }
// door.blood, into `table`:
    kit.places(mut t, [kit.Place { level: CELLAR, light: CANDLES }])
```
```sh
./duniya load --replace
./duniya step 150 --walk forward
./duniya game-state trips --equals 1
./duniya look
```
**It comes late the first time?** `kit.readies("cellar")` some seconds before makes it while one plays. A fade is yours: dark before `goes`, light after. More: `duniya guide a ship from a harbour`.
