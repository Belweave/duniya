# To drive, to sail, to fly

The engine knows no car, no boat and no wing. The kit has their parts, functions in your game's own image: a wheel, an axle's bar, a motor, a keel, a screw, a wing, a rotor, a line of places. In `drives/` of a
new game lie five things made of them, whole files of forty to eighty lines each: a kart, a lorry with its trailer, a boat and its sea, two aeroplanes, a helicopter. **Copy one into `game/src/` and change it.**

All of them work the same way. In every tick the game asks what is under the wheels, and then goes through the tick in small steps, in each of which every part pushes the body a little:

```
kit.small_steps(k.body, 8) { mut r =>
    k.motor.drives(MOTOR, gas, 0.0, mut k.wheels, WHEELS, SHARES, r.dt)
    for i in 0..4u64 { k.wheels[i].rolls(WHEELS[i], mut r, under[i], steer[i], brake, 0.0) }
    r.air(0.6, wind)
}
```

`./duniya words Rolling` (`Wheel`, `Motor`, `Fin`, `Sea`, `Line`, `Joined` ..) says every part and its numbers. The recipes below go one after another into one new game, and each is tried as it stands here.

For a gradual gear change set `opens: 0.03, shuts: 0.08` on a `kit.Motor` with `changes: 0.18`. To hold a gear when the player taps the gas, add `forgets: 3.0`. All three times are in seconds.
With any of them on, `kit.Motored` keeps the old gear (`from`), clutch position (`shut`) and remembered pedal (`foot`) through a rewind. Leave all three at zero for the original tape format.

## A field, a road and nothing on it yet

A game of its own: nobody is in the level (`who: .Nobody`), the eye is behind whatever is driven, and there are four actions with names of their own.

`level.blood`, a new file:

```blood
namespace game

/// What the game can show, by name. Each recipe puts its own in.
fn forms() -> Vec<kit.Piece> {
    let out: Vec<kit.Piece> = []
    out
}
pub const LEVEL: kit.Level = kit.Level {
    name: "field", who: .Nobody, open: 1.0, forms: forms()
    pieces: [
        kit.slab(kit.at(-300.0, -1.0, -300.0), kit.at(300.0, 0.0, 300.0), kit.ASPHALT).named("road")
        kit.box(kit.at(0.0, 0.3, 40.0), kit.at(6.0, 0.2, 6.0), kit.PLANKS).turned(kit.at(-9.0, 0.0, 0.0))
    ]
}
```

`light.blood`, a new file:

```blood
namespace game

pub const LIGHT: kit.Light = kit.Light { look: kit.Look { sun: kit.rgb(3.4, 3.1, 2.6), sun_high: 38.0, sun_way: 70.0, above: kit.rgb(0.42, 0.50, 0.62), below: kit.rgb(0.16, 0.15, 0.14), sky: kit.rgb(0.42, 0.55, 0.75), exposure: 0.7 } }
```

`feel.blood`, a new file:

```blood
namespace game

pub const PACE: kit.Pace = kit.Pace {}
pub const HANDS: kit.Hands = kit.Hands {
    does: [kit.axis("steer"), kit.axis("gas"), kit.axis("brake"), kit.axis("lever"), kit.button("drift")]
    ways: [
        kit.way("keys", [kit.by("steer", "A D"), kit.by("gas", "W"), kit.by("brake", "S"), kit.by("lever", "Q E"), kit.by("drift", "Space")])
        kit.way("pad", [kit.by("steer", "pad.lstick.x"), kit.by("gas", "pad.rt"), kit.by("brake", "pad.lt"), kit.by("lever", "pad.rstick.y"), kit.by("drift", "pad.south")])
    ]
}
/// The eye is drawn along behind what is driven.
fn view(g: State) -> kit.View needs { api.World } {
    let p = kit.pose_of(g.seen)
    kit.View { stands: .Some(kit.Stand { eye: p.at.add(kit.at(g.eye.x, 2.2, g.eye.z)), at: p.at.add(kit.at(0.0, 0.6, 0.0)) }), wide: 58.0 }
}
fn pedals() -> kit.Pedals needs { api.World } {
    let h = kit.hand(HANDS, 0)
    kit.Pedals { gas: h.axis("gas"), brake: h.axis("brake"), steer: h.axis("steer"), hand: if h.down("drift") { 1.0 } else { 0.0 } }
}
```

`game.blood`, a new file:

```blood
namespace game

@derive(std.Json)
pub struct State {
    say: kit.Say = kit.Say {},
    /// The body that the eye is behind, and from where.
    seen: u64 = 0,
    eye: kit.V3 = kit.V3 { x: 0.0, y: 0.0, z: -6.0 },
}
fn happens(mut g: State) needs { api.World } {
    g.say.begin()
    if g.seen != 0 { let back = kit.pose_of(g.seen).way(kit.at(0.0, 0.0, -6.0)); g.eye = g.eye.add(back.sub(g.eye).scale(0.08)) }
}
fn after(mut _g: State) needs { api.World } {}
fn shown(g: State) -> Vec<kit.Shown> needs { api.World } {
    let all: Vec<kit.Shown> = []
    all
}
```

`words.blood`, a new file:

```blood
namespace game

pub const FILES: Vec<str> = []
fn screen(_g: State, _f: kit.Frame) -> kit.Screen needs { api.World } { kit.Screen {} }
```

`door.blood`, into `table`:

```blood
    kit.shows<State>(mut t) { g => shown(g) }
```

```sh
./duniya step 5
./duniya look --view from:-8.0,2.5,-8.0:at:0.0,0.5,8.0
```

## A kart that drifts

```sh
cp drives/kart.blood game/src/
```

`level.blood`, into `forms`:

```blood
    kit.add(mut out, kart_forms())
```

`game.blood`, into `State`:

```blood
    kart: Kart = Kart {},
```

`game.blood`, at the end of `happens`:

```blood
    if g.kart.body == 0 { g.kart = a_kart(kit.at(0.0, 0.0, 0.0), 0.0); g.seen = g.kart.body }
    g.kart.goes(PLAYED, pedals())
```

`game.blood`, into `shown`:

```blood
    g.kart.shown(PLAYED, 1, kit.rgb(0.7, 0.2, 0.1), mut all)
```

```sh
./duniya step 60
./duniya show shown/kart-1
./duniya look --view from:-2.4,1.2,2.6:at:0.0,0.3,0.0
```

`PLAYED` is lively: 50 km/h in 1.7 s. Hold the drift button in a bend: the back tyres let go, the stick says how far it slides, and letting go catches it. `HIRED` is a real one: 3.6 s, a brake at the back
alone, and tyres that let go hard. Neither turns round in a bend: past `aslant` degrees it is turned back. What to change for what:

| It should | Change |
|---|---|
| slide further, or not so far | `aslant`: how many degrees before it is turned back, 0 for never; and how hard, `turns_back` |
| hold more, or less | `Tread.grip`: of the front wheels for how it turns in, of the back ones for how soon its tail comes round |
| slide further before it lets go, and be easier to catch | `Tread.leans`, `Tread.keeps`, `Steering.catches`, `steadies` |
| lean less, or not fall over | `set_weight`: its weight lower; a bar: `kit.sway(20000.0, k.wheels[0], k.wheels[1])` for `more`, and less of it for the other |
| go over bumps softly | `Wheel.swings` 2, `up` and `down` longer |
| be slow beside the road | `k.goes(PLAYED, p, .Some(kit.GRASS))` when `g.along.goes(..).off` says so |

## A lorry and its trailer

```sh
cp drives/lorry.blood game/src/
```

`level.blood`, into `forms`:

```blood
    kit.add(mut out, lorry_forms())
```

`game.blood`, into `State`:

```blood
    lorry: Lorry = Lorry {},
```

`game.blood`, at the end of `happens`:

```blood
    if g.lorry.body == 0 { g.lorry = a_lorry(kit.at(12.0, 0.0, 10.0), 0.0) }
    g.lorry.goes(kit.Pedals { gas: 0.4, steer: 0.3 })
```

`game.blood`, into `shown`:

```blood
    g.lorry.shown(1, kit.rgb(0.3, 0.4, 0.6), mut all)
```

```sh
./duniya step 120
./duniya show shown/lorry-1
./duniya look --view from:0.0,4.0,22.0:at:11.0,1.5,6.0
```

The trailer is a body of its own that hangs on the lorry by `kit.join(body, trailer, .Ball { at, leans: 75.0 })`. `kit.join` also makes a door or a drawbridge (`.Hinge`), a lift (`.Slide`), a rope (`.Rope`, or
links with a `.Ball` between each two), a spring, and one out of two (`.Weld`); `api.World.run_joint` is its motor, `aim_joint` sends it somewhere, `unjoin` lets go. `api.World.joint(n).force` is what it
bears, so a game can let a rope break.

## A boat on waves

```sh
cp drives/boat.blood game/src/
```

`level.blood`, into `forms`:

```blood
    kit.add(mut out, boat_forms())
```

`game.blood`, into `State`:

```blood
    boat: Boat = Boat {},
```

`game.blood`, at the end of `happens`:

```blood
    if g.boat.body == 0 { g.boat = a_boat(kit.at(400.0, 0.0, 0.0), 30.0) }
    g.boat.goes(kit.Pedals { gas: 0.8 })
```

`game.blood`, into `shown`:

```blood
    g.boat.shown(1, kit.rgb(0.8, 0.8, 0.75), mut all)
    sea_shown(kit.pose_of(g.boat.body).at, 22, mut all)
```

```sh
./duniya step 90
./duniya show shown/boat-1
./duniya look --view from:399.0,2.4,4.0:at:403.0,0.6,9.0
```

`SEA` is the sea: a few trains of waves, and `SEA.height(p, kit.seconds())` is how high it stands at a place, for the boat, for a buoy (one `kit.Float`) and for the tiles it is drawn with, so they never part.
Lay no pool of the level under it. In a pool, which is flat, say `kit.water_level(LEVEL, "lake")` in its place, and `kit.no_float(LEVEL, "lake")` in every tick, or the pool floats the boat a second time. For a sailing
boat give `SAIL` a sail, `WATTS` 0 and the keel an `area` of 1.1 and a `slim` of 2.4.

## An aeroplane, and one with no motor

```sh
cp drives/plane.blood game/src/
```

`level.blood`, into `forms`:

```blood
    kit.add(mut out, plane_forms("trainer", TRAINER))
    kit.add(mut out, plane_forms("glider", GLIDER))
```

`game.blood`, into `State`:

```blood
    plane: Plane = Plane {},
    glider: Plane = Plane {},
```

`game.blood`, at the end of `happens`:

```blood
    if g.plane.body == 0 { g.plane = a_plane(TRAINER, kit.at(-40.0, 0.0, -100.0), 0.0, 0.0); g.glider = a_plane(GLIDER, kit.at(-60.0, 60.0, 0.0), 0.0, 27.0) }
    // The easy way to fly: the hand says a bank and a climb, and `Pilot` finds the stick for it. The real one is `kit.Flaps { pitch, roll, yaw }` from the hand itself.
    let easy = g.plane.pilot.flies(kit.rig_of(g.plane.body), 0.0, 3.0, TRAINER.slow, TRAINER.quick)
    g.plane.goes(TRAINER, if kit.rig_of(g.plane.body).pace() < 29.0 { kit.Flaps {} } else { easy }, 1.0, 0.0, kit.at(0.0, 0.0, 0.0))
    let glides = g.glider.pilot.flies(kit.rig_of(g.glider.body), 20.0, -1.0, GLIDER.slow, GLIDER.quick)
    g.glider.goes(GLIDER, glides, 0.0, 0.0, kit.at(0.0, 0.0, 0.0))
```

`game.blood`, into `shown`:

```blood
    all.push(kit.shown_as("trainer", 1, g.plane.body))
    all.push(kit.shown_as("glider", 1, g.glider.body))
```

```sh
./duniya step 60
./duniya show shown/glider-1
./duniya look --view from:-30.0,3.0,-86.0:at:-40.0,1.0,-97.0
```

A wing is six `kit.Fin`s, and a tail and a keel are one each: square metres, how slim it is, how it is set, where it lets go. If the nose will not come up, set the tail (`set`) more below 0 or move the wing's
`middle` ahead; if it swings up and down, the wing further back.

## A helicopter

```sh
cp drives/copter.blood game/src/
```

`level.blood`, into `forms`:

```blood
    kit.add(mut out, copter_forms())
```

`game.blood`, into `State`:

```blood
    copter: Copter = Copter {},
```

`game.blood`, at the end of `happens`:

```blood
    if g.copter.body == 0 { g.copter = a_copter(kit.at(-14.0, 0.0, 6.0), 40.0) }
    g.copter.goes(0.0, 0.0, 0.2, if g.copter.body != 0 && kit.pose_of(g.copter.body).at.y < 4.0 { 0.4 } else { 0.0 }, kit.at(0.0, 0.0, 0.0))
```

`game.blood`, into `shown`:

```blood
    g.copter.shown(1, kit.rgb(0.2, 0.45, 0.4), mut all)
```

```sh
./duniya step 90
./duniya show shown/copter-1
./duniya look --view from:-6.0,3.0,16.0:at:-14.0,3.0,6.0
```

## A road round, and one who drives it

A line of places is a race's road, and as well a guard's walk, a camera's rail or a train's track. Who drives along it gives back the same `kit.Pedals` as your own hands, so the kart does not know who has it.

`road.blood`, a new file:

```blood
namespace game

const MIDDLE: kit.Line = kit.line([kit.at(0.0, 0.0, 0.0), kit.at(0.0, 0.0, 70.0), kit.at(50.0, 0.0, 100.0), kit.at(100.0, 0.0, 60.0), kit.at(70.0, 0.0, 10.0), kit.at(40.0, 0.0, -30.0)], 5.0, 3.0, true)
/// The line of a good driver, and how fast the kart can take it: at most 24 m/s, 16 m/s² aside, gaining 6 and braking 13.
const FAST: kit.Line = MIDDLE.cut(1.3, 40).paced(24.0, 16.0, 6.0, 13.0)
const RIVAL: kit.Rival = kit.Rival { nerve: 0.9, lane: 1.0, guards: 0.6 }
```

`level.blood`, into `pieces`:

```blood
        // The road, one smooth piece along its line: from its left edge to its right one. And a kerb on its left for ten places.
        kit.mesh(kit.at(0.0, 0.01, 0.0), MIDDLE.laid([kit.lip(1.0, 0.0, 0.0), kit.lip(-1.0, 0.0, 0.0)], 3.0), kit.PAVING).named("circuit")
        kit.mesh(kit.at(0.0, 0.01, 0.0), MIDDLE.stretch(24, 10).laid([kit.lip(1.0, 0.8, 0.0), kit.lip(1.0, 0.7, 0.07), kit.lip(1.0, 0.0, 0.0)], 2.0), kit.PAPER)
```

`game.blood`, into `State`:

```blood
    rival: Kart = Kart {},
    driver: kit.Driver = kit.Driver {},
    along: kit.Along = kit.Along {},
```

`game.blood`, at the end of `happens`:

```blood
    if g.rival.body == 0 { g.rival = a_kart(kit.at(1.5, 0.0, 6.0), 0.0) }
    let (me, it) = (kit.rig_of(g.kart.body), kit.rig_of(g.rival.body))
    let most = PLAYED.steering.reach(it, 1.05, PLAYED.wheels[0].tread)
    g.rival.goes(PLAYED, g.driver.drives(RIVAL, FAST, it, most, 1.05, [kit.Other { at: me.pose.at, goes: me.goes }]))
    // How the player stands: laps, metres, gates, off the road, the wrong way. Lost, they begin again at the last gate.
    let on = g.along.goes(MIDDLE, me.pose.at, me.goes, 10)
    if on.wrong { g.say.tells("The other way!", 0.2) }
    if on.lost { let _ = kit.put(g.kart.body, g.along.again(MIDDLE, 0.3, 0.0)); g.kart = Kart { body: g.kart.body } }
```

`game.blood`, into `shown`:

```blood
    g.rival.shown(PLAYED, 2, kit.rgb(0.2, 0.3, 0.7), mut all)
```

```sh
./duniya step 240
./duniya show shown/kart-2
./duniya look --view from:2.0,6.0,58.0:at:8.0,0.0,74.0
```

`nerve` above 1 dares more than the kart can, `strays` lets one wander, `looks` is how far ahead they look, `presses` how hard, `guards` how far they move over before who attacks (0 never). Whoever is beside them is left the road that they are on. 

What is laid along a line is cut across once: `kit.lip(part, off, up)` is a corner of the cut, at so many half widths to the left and `off` metres more. `Line.half` is how wide the road is at each place, and
`.banked(12.0, 20.0)` leans it into its bends. The same makes a river, a rail or a wall: say its corners up the left side, over the top and down the right. `MIDDLE.beside(i, 6.0, 0.0)` is a place for a post.

Nobody gets on by cutting a corner: `Along` goes from place to place, and who leaves the
line is `lost` until they come back or begin again.

## A stand that waves

Figures that only have to be seen: a file with a clip is a form, and each that is shown plays the clip at a moment of its own. Here ninety-six people sit up beside the road and a wave goes along them.

`level.blood`, into `forms`:

```blood
    out.push(kit.model("props/fan.glb", kit.at(0.0, 0.0, 0.0)).named("fan"))
```

`stand.blood`, a new file:

```blood
namespace game

/// Eight metres beside the road, four rows, each a step higher and further back. They look at the road, which is towards -x from them.
fn stand(mut all: Vec<kit.Shown>) needs { api.World } {
    let time = api.World.tick().to_f32() / 60.0
    for i in 0u32..96 {
        let (seat, row) = ((i % 24).to_f32(), (i / 24).to_f32())
        let shirt = [kit.rgb(0.9, 0.2, 0.15), kit.rgb(0.15, 0.4, 0.9), kit.rgb(0.95, 0.8, 0.2), kit.rgb(0.95, 0.95, 0.9)][(i * 7 % 4).to_u64()]
        all.push(kit.shown("fan", i.to_u64(), kit.at(8.0 + 0.9 * row, 0.4 * row, 20.0 + 0.7 * seat)).turned(kit.at(0.0, 270.0, 0.0)).plays("wave", time + 0.1 * seat).tinted(shirt))
    }
}
```

`game.blood`, into `shown`:

```blood
    stand(mut all)
```

```sh
./duniya step 40
./duniya look --view from:-3.0,2.6,24.0:at:9.0,1.2,28.0
```

The seconds are the game's: let them stand and everybody holds still, give all the same and they wave as one. They are taken to a sixtieth, and those who stand alike are reckoned once, so thousands take the processor no
more reckoning than the clip is long. `.moves(kit.model_part("fan", "head").turned(..))` turns a bone of one of them, if the form names it in `.parts([..])`.
