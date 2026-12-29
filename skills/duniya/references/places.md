# No player's body, once more, and from place to place

A game need not have somebody who walks, need not be over when it is over, and need not be one place. Three small games that have nothing in common: cards on a table, a kart race that is run once more, a ship that goes
from a harbour to an island through fog. Each is tried as it stands here.

## Cards on a table

Nobody is in the level: `who: .Nobody`. No body is made for a player, nothing falls, steps or is drawn that is not the game's, and no tick is spent on it. What the picture is about is then the game's to
say, in `view`: `stands:` for a camera in a place of its own, `about:` for one that follows a thing.

`level.blood`, a new file:

```blood
namespace game

/// A card is two thin boxes: its back, the same for all, and its face, which is given a colour where it is shown.
fn cards() -> Vec<kit.Piece> {
    [
        kit.box(kit.at(0.0, 0.0, 0.0), kit.at(0.16, 0.005, 0.24), kit.Stuff { colour: kit.rgb(0.22, 0.03, 0.03), ..kit.PAPER }).named("back")
        kit.box(kit.at(0.0, 0.005, 0.0), kit.at(0.16, 0.005, 0.24), kit.PAPER).named("face")
    ]
}
pub const LEVEL: kit.Level = kit.Level {
    name: "table", who: .Nobody, forms: cards()
    pieces: [kit.slab(kit.at(-0.7, -0.06, -0.6), kit.at(0.7, 0.0, 0.6), kit.Stuff { colour: kit.rgb(0.03, 0.16, 0.09), ..kit.PLASTER }).named("table"), kit.slab(kit.at(-4.0, -0.9, -4.0), kit.at(4.0, -0.8, 4.0), kit.PLANKS)]
}
```

`light.blood`, a new file:

```blood
namespace game

pub const LIGHT: kit.Light = kit.Light {
    lamps: [kit.Lamp { name: "over", at: kit.at(0.0, 1.7, 0.2), to: .Some(kit.at(0.0, 0.0, 0.0)), colour: kit.rgb(9.0, 7.0, 4.6), shadow: true }]
    look: kit.Look { above: kit.rgb(0.05, 0.05, 0.06), below: kit.rgb(0.02, 0.02, 0.02), exposure: 1.3 }
}
```

`feel.blood`, a new file:

```blood
namespace game

pub const PACE: kit.Pace = kit.Pace {}
pub const HANDS: kit.Hands = kit.Hands {
    does: [kit.button("once more")]
    ways: [kit.way("keys", [kit.by("once more", "R")]), kit.way("pad", [kit.by("once more", "pad.north")])]
}
fn view(_g: State) -> kit.View needs { api.World } { kit.View { stands: .Some(kit.Stand { eye: kit.at(0.0, 1.35, -0.75), at: kit.at(0.0, 0.0, -0.02) }), wide: 46.0 } }
```

`game.blood`, a new file:

```blood
namespace game

const MANY: u64 = 12
const COLOURS: [kit.Colour; 6] = [kit.rgb(0.8, 0.1, 0.08), kit.rgb(0.1, 0.3, 0.8), kit.rgb(0.1, 0.55, 0.15), kit.rgb(0.9, 0.6, 0.05), kit.rgb(0.45, 0.12, 0.6), kit.rgb(0.05, 0.5, 0.55)]

/// Twelve cards face down, two of each colour: two are turned up, and stay so if they are the same.
@derive(std.Json)
pub struct State {
    say: kit.Say = kit.Say {},
    /// The colour of each, which way up it is to be, and how far it is on its way there.
    deal: Vec<u64> = [],
    up: Vec<bool> = [],
    turned: Vec<f32> = [],
    tried: Vec<u64> = [],
    waits: u32 = 0,
    pairs: u32 = 0,
}
fn place_of(i: u64) -> kit.V3 { kit.at(((i % 4).to_f32() - 1.5) * 0.22, 0.0, ((i / 4).to_f32() - 1.0) * 0.3) }

fn deals(mut g: State) needs { api.World } {
    g.deal = [i / 2 for i in 0..MANY]
    g.up = [false for _ in 0..MANY]
    g.turned = [0.0f32 for _ in 0..MANY]
    // The last goes to one of all places, the one before it to one of those before.
    for k in 0..MANY - 1 { let (i, j) = (MANY - 1 - k, api.World.draw() % (MANY - k)); let c = g.deal[i]; g.deal[i] = g.deal[j]; g.deal[j] = c }
}
fn happens(mut g: State) needs { api.World } {
    g.say.begin()
    g.say.frees_pointer()
    if g.deal.is_empty() { deals(mut g) }
    for i in 0..MANY { kit.fade(mut g.turned[i], g.up[i], 0.3, 0.3) }
    if g.waits > 0 { g.waits -= 1; if g.waits == 0 { for i in g.tried { g.up[i] = false }; g.tried = [] }; return }
    let hand = kit.hand(HANDS, 0)
    let clicked: Option<kit.V3> = if hand.pointer(0) is .Some(p) { if p.pressed { p.at_height(0.0) } else { .None } } else { .None }
    if clicked is .Some(at) { for i in 0..MANY { let d = at.sub(place_of(i)); if !g.up[i] && d.x.abs() < 0.08 && d.z.abs() < 0.12 { g.up[i] = true; g.tried.push(i); g.say.plays(.Click, at, 0.6) } } }
    if g.tried.len() == 2 { if g.deal[g.tried[0]] == g.deal[g.tried[1]] { g.pairs += 1; g.tried = [] } else { g.waits = 60 } }
}
fn after(mut _g: State) needs { api.World } {}
fn shown(g: State) -> Vec<kit.Shown> needs { api.World } {
    let all: Vec<kit.Shown> = []
    for i in 0..g.deal.len() {
        let part = kit.eased(g.turned[i])
        let (at, turn) = (place_of(i).add(kit.at(0.0, 0.01 + 0.12 * kit.midway(part), 0.0)), kit.at(0.0, 0.0, 180.0 * (1.0 - part)))
        all.push(kit.shown("back", i, at).turned(turn))
        all.push(kit.shown("face", i, at).turned(turn).tinted(COLOURS[g.deal[i]]))
    }
    all
}
```

`words.blood`, a new file:

```blood
namespace game

pub const FILES: Vec<str> = []
fn screen(g: State, _f: kit.Frame) -> kit.Screen needs { api.World } { kit.Screen { marks: [kit.on_screen("pairs", 0.5, 0.0, kit.words("${g.pairs} of 6", kit.Ink { size: 30.0, tone: kit.Tone { hex: 0xf2ecdf }, shade: kit.Tone { hex: 0x05070a, covers: 0.95 }, soft: 7.0 }))] } }
```

`door.blood`, into `table`:

```blood
    kit.shows<State>(mut t) { g => shown(g) }
```

```sh
./duniya step 1
./duniya step 1 --point 0.45,0.5 --click
./duniya step 30
./duniya look
```

What takes the player for granted elsewhere says so by name with nobody in the level: `kit.player()`, `kit.stands_in(..)`, `kit.ahead()` and the legs stop the tick with `nobody-here` and what to ask instead.
One hears from where the picture is taken, or from `hears:` in the view. Two players who each have a body are `people: [kit.person("ann", ..).at_seat(0), kit.person("bo", ..).at_seat(1)]`: the first of them is then the player.

## A kart race that is run once more

A round of a road against one other, who is braver or shyer by chance. `R` runs the same race once more: the same rival, the same light, and your best lap is still there. `E` goes back to where you last crossed the
line, and `F` wants another rival. All of it is one tick each, however long the race was: nothing is loaded and nothing is built.

```sh
cp drives/kart.blood game/src/
```

`level.blood`, a new file:

```blood
namespace game

/// The ground, the line, and a post on either side of the road at every fourth of its places.
fn pieces() -> Vec<kit.Piece> {
    let all = [kit.slab(kit.at(-60.0, -1.0, -80.0), kit.at(140.0, 0.0, 140.0), kit.ASPHALT), kit.slab(kit.at(-4.5, 0.0, 3.0), kit.at(4.5, 0.01, 3.8), kit.PAPER).air()]
    for i in 0..ROAD.places.len() / 4 {
        let (at, way) = (ROAD.places[i * 4], ROAD.way(i * 4))
        for side in [5.4f32, -5.4] { all.push(kit.pillar(at.add(kit.at(way.z * side, 0.0, 0.0 - way.x * side)), 0.1, 0.7, kit.PLASTER)) }
    }
    all
}
pub const LEVEL: kit.Level = kit.Level {
    name: "round", who: .Nobody, open: 1.0, forms: kart_forms(), pieces: pieces()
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
    does: [kit.axis("steer"), kit.axis("gas"), kit.axis("brake"), kit.button("drift"), kit.button("again"), kit.button("line"), kit.button("other")]
    ways: [
        kit.way("keys", [kit.by("steer", "A D"), kit.by("gas", "W"), kit.by("brake", "S"), kit.by("drift", "Space"), kit.by("again", "R"), kit.by("line", "E"), kit.by("other", "F")])
        kit.way("pad", [kit.by("steer", "pad.lstick.x"), kit.by("gas", "pad.rt"), kit.by("brake", "pad.lt"), kit.by("drift", "pad.south"), kit.by("again", "pad.north"), kit.by("line", "pad.west"), kit.by("other", "pad.east")])
    ]
}
fn view(g: State) -> kit.View needs { api.World } {
    let p = kit.pose_of(g.kart.body)
    kit.View { stands: .Some(kit.Stand { eye: p.at.add(kit.at(g.eye.x, 2.2, g.eye.z)), at: p.at.add(kit.at(0.0, 0.6, 0.0)) }), wide: 58.0 }
}
```

`game.blood`, a new file:

```blood
namespace game

const ROAD: kit.Line = kit.line([kit.at(0.0, 0.0, 0.0), kit.at(0.0, 0.0, 70.0), kit.at(50.0, 0.0, 100.0), kit.at(100.0, 0.0, 60.0), kit.at(70.0, 0.0, 10.0), kit.at(40.0, 0.0, -30.0)], 5.0, 3.0, true)
const FAST: kit.Line = ROAD.cut(1.3, 40).paced(24.0, 16.0, 6.0, 13.0)

@derive(std.Json)
pub struct State {
    say: kit.Say = kit.Say {},
    eye: kit.V3 = kit.V3 { x: 0.0, y: 0.0, z: -6.0 },
    kart: Kart = Kart {},
    rival: Kart = Kart {},
    driver: kit.Driver = kit.Driver {},
    along: kit.Along = kit.Along {},
    /// How brave the other is: chance says so as the race begins.
    nerve: f32 = 0.0,
    /// Ticks of this lap, and of the best there ever was.
    lap: u32 = 0,
    best: u32 = 0,
    another: bool = false,
}
fn happens(mut g: State) needs { api.World } {
    g.say.begin()
    if g.kart.body == 0 {
        g.kart = a_kart(kit.at(0.0, 0.0, 0.0), 0.0)
        g.rival = a_kart(kit.at(1.8, 0.0, 6.0), 0.0)
        g.nerve = 0.6 + (api.World.draw() % 40).to_f32() * 0.01
    }
    let h = kit.hand(HANDS, 0)
    g.eye = g.eye.add(kit.pose_of(g.kart.body).way(kit.at(0.0, 0.0, -6.0)).sub(g.eye).scale(0.08))
    g.kart.goes(PLAYED, kit.Pedals { gas: h.axis("gas"), brake: h.axis("brake"), steer: h.axis("steer"), hand: if h.down("drift") { 1.0 } else { 0.0 } })
    let (me, it) = (kit.rig_of(g.kart.body), kit.rig_of(g.rival.body))
    g.rival.goes(PLAYED, g.driver.drives(kit.Rival { nerve: g.nerve, lane: 1.0 }, FAST, it, PLAYED.steering.reach(it, 1.05, PLAYED.wheels[0].tread), 1.05, [kit.Other { at: me.pose.at, goes: me.goes }]))
    let on = g.along.goes(ROAD, me.pose.at, me.goes, 10)
    g.lap += 1
    if on.lap {
        if g.best == 0 || g.lap < g.best { g.best = g.lap }
        g.lap = 0
        // The end of this tick is where `E` goes back to. The same name again: the line before is let go.
        kit.marks("line")
    }
    g.another = h.pressed("other")
    if h.pressed("again") || g.another { kit.again("start") }
    if h.pressed("line") { kit.again(if kit.marked("line") { "line" } else { "start" }) }
}
fn after(mut _g: State) needs { api.World } {}
/// `was` is the state of a moment ago, `now` the one of the point: what is not brought along is as it was there.
fn again(was: State, mut now: State) needs { api.World } {
    now.best = was.best
    if was.another { kit.another_deal() }
}
fn shown(g: State) -> Vec<kit.Shown> needs { api.World } {
    let all: Vec<kit.Shown> = []
    if g.kart.body == 0 { return all }
    g.kart.shown(PLAYED, 1, kit.rgb(0.7, 0.2, 0.1), mut all)
    g.rival.shown(PLAYED, 2, kit.rgb(0.2, 0.3, 0.7), mut all)
    all
}
```

`words.blood`, a new file:

```blood
namespace game

pub const FILES: Vec<str> = []
fn timed(ticks: u32) -> str { kit.clock_text(ticks.to_f32() / 60.0) }
fn screen(g: State, _f: kit.Frame) -> kit.Screen needs { api.World } {
    kit.Screen { marks: [kit.on_screen("lap", 0.5, 0.0, kit.words("${timed(g.lap)}   best ${if g.best > 0 { timed(g.best) } else { "none" }}", kit.Ink { size: 30.0, tone: kit.Tone { hex: 0xf2ecdf }, shade: kit.Tone { hex: 0x05070a, covers: 0.95 }, soft: 7.0 }))] }
}
```

`door.blood`, into `table`:

```blood
    kit.shows<State>(mut t) { g => shown(g) }
    kit.keeps<State>(mut t) { was, mut now => again(was, mut now) }
```

```sh
./duniya step 180 --push gas=1
./duniya game-state --only nerve
./duniya step 1 --press again
./duniya game-state --only nerve
./duniya step 60 --push gas=1
./duniya look --view from:-3.0,2.4,-4.0:at:0.5,0.4,6.0
```

`step` says in `game.began_again` at which ticks that was; the tape has the key like any other, so `rewind`, `tape-run` and a page do the same again.

What goes back with a point, and what does not:

| | Goes back | Unless |
|---|---|---|
| the world: everybody, every body, water, joints, what the game made | always | |
| your `State` | always; from `start` it is a new one | `again(was, mut now)` brings something along: `now.best = was.best` |
| chance (`api.World.draw`) | yes: the same race | in `again`: `kit.another_deal()` goes on from where chance was, `kit.deal(7)` is a number of your own, as the day's |
| the clock (`kit.seconds()`, `api.World.tick()`: waves, a lamp that sways, a day) | yes | in `again`: `kit.clock_runs_on()` |
| who sits at which seat, where the player looks, their torch | no | |
| the tape and its tick, and the points themselves | no | `kit.unmarks("line")` lets one go |

A number of a body that you kept in `was` names nothing in `now`: what was made after the point is not there. What the state said in the tick of the point, as a sound, it says again; `now.say.begin()` in `again` keeps it
quiet. A point is the whole world and your whole state: `kit.marks` as somebody crosses a line is nothing, in every tick it is a waste. There is room for 16 of them and 32 MB. A game that is changed while it runs keeps its points as long as its
level is the same one; `kit.marked("line")` says whether it is there.

## A ship that sails from a harbour to an island

Two levels, each with its own light, and one state. A hundred metres out the fog rises, and when nothing is to be seen any more the ship is in the other place: there it sinks again. A fire burns on the island for
forty seconds, also while nobody is there: that is this game's own rule, for a place that was left stands still.

```sh
cp drives/boat.blood game/src/
```

`level.blood`, a new file:

```blood
namespace game

fn bed() -> kit.Piece { kit.slab(kit.at(-300.0, -9.0, -300.0), kit.at(300.0, -8.0, 300.0), kit.EARTH) }
pub const LEVEL: kit.Level = kit.Level {
    name: "harbour", who: .Nobody, open: 1.0, forms: boat_forms(), ways_in: [kit.way_in("quay", kit.at(4.0, 0.0, 0.0), 0.0), kit.way_in("sea", kit.at(4.0, 0.0, 100.0), 180.0)]
    pieces: [bed(), kit.slab(kit.at(-14.0, -8.0, -12.0), kit.at(1.5, 0.9, 14.0), kit.STONE), kit.slab(kit.at(-12.0, 0.9, -8.0), kit.at(-5.0, 5.4, 4.0), kit.PLASTER), kit.pillar(kit.at(0.6, 0.9, 12.0), 0.09, 3.2, kit.IRON)]
}
pub const ISLAND: kit.Level = kit.Level {
    name: "island", who: .Nobody, open: 1.0, forms: boat_forms(), ways_in: [kit.way_in("sea", kit.at(0.0, 0.0, -100.0), 0.0)]
    pieces: [bed(), kit.ball(kit.at(0.0, -9.0, 20.0), 12.0, kit.EARTH), kit.ball(kit.at(9.0, -6.0, 26.0), 8.6, kit.EARTH), kit.pillar(kit.at(0.0, 3.05, 18.0), 0.5, 0.12, kit.IRON)]
}
```

`light.blood`, a new file:

```blood
namespace game

const EVENING: kit.Look = kit.Look { sun: kit.rgb(3.0, 2.1, 1.2), sun_high: 16.0, sun_way: 250.0, above: kit.rgb(0.32, 0.36, 0.48), below: kit.rgb(0.10, 0.11, 0.13), sky: kit.rgb(0.62, 0.52, 0.46), exposure: 0.8 }
const NIGHT: kit.Look = kit.Look { sun: kit.rgb(0.10, 0.13, 0.20), sun_high: 50.0, sun_way: 30.0, above: kit.rgb(0.06, 0.08, 0.13), below: kit.rgb(0.02, 0.03, 0.04), sky: kit.rgb(0.03, 0.05, 0.09), exposure: 1.5 }
pub const LIGHT: kit.Light = kit.Light {
    lamps: [kit.Lamp { name: "quay", at: kit.at(0.6, 4.2, 12.0), colour: kit.rgb(26.0, 20.0, 11.0), reach: 22.0, glass: 0.12 }]
    look: EVENING, changes: [kit.Change { name: "fog", look: kit.Look { air: 0.4, sun: kit.rgb(0.3, 0.3, 0.3), ..EVENING } }]
}
pub const DARK: kit.Light = kit.Light {
    lamps: [kit.Lamp { name: "fire", at: kit.at(0.0, 3.7, 18.0), colour: kit.rgb(60.0, 28.0, 8.0), reach: 40.0, flicker: 0.3, glass: 0.3 }]
    look: NIGHT, changes: [kit.Change { name: "fog", look: kit.Look { air: 0.4, ..NIGHT } }]
}
```

`feel.blood`, a new file:

```blood
namespace game

pub const PACE: kit.Pace = kit.Pace {}
pub const HANDS: kit.Hands = kit.Hands {
    does: [kit.axis("steer"), kit.axis("gas"), kit.axis("brake"), kit.button("wood")]
    ways: [
        kit.way("keys", [kit.by("steer", "A D"), kit.by("gas", "W"), kit.by("brake", "S"), kit.by("wood", "E")])
        kit.way("pad", [kit.by("steer", "pad.lstick.x"), kit.by("gas", "pad.rt"), kit.by("brake", "pad.lt"), kit.by("wood", "pad.west")])
    ]
}
fn view(g: State) -> kit.View needs { api.World } {
    if g.ship.body == 0 { return kit.View { stands: .Some(kit.Stand { eye: kit.at(12.0, 4.0, -12.0), at: kit.at(4.0, 0.0, 0.0) }) } }
    let p = kit.pose_of(g.ship.body)
    kit.View { stands: .Some(kit.Stand { eye: p.at.add(p.way(kit.at(0.0, 0.0, -9.0))).add(kit.at(0.0, 3.6, 0.0)), at: p.at.add(p.way(kit.at(0.0, 0.0, 6.0))) }), wide: 55.0 }
}
```

`game.blood`, a new file:

```blood
namespace game

/// How far out the other place is wanted, where the fog begins, and where nothing is seen any more.
const WANTED: f32 = 45.0
const FOG: f32 = 60.0
const GONE: f32 = 105.0
/// Ticks that a fire burns.
const BURNS: f32 = 2400.0

@derive(std.Json)
pub struct State {
    say: kit.Say = kit.Say {},
    ship: Boat = Boat {},
    /// The ship's number in the harbour and at the island: a body is a thing of one place.
    hulls: Vec<u64> = [0, 0],
    island: bool = false,
    fire: f32 = 1.0,
    trips: u32 = 0,
}
fn happens(mut g: State) needs { api.World } {
    g.say.begin()
    if g.ship.body == 0 { let way = kit.way_in("quay", kit.at(4.0, 0.0, 0.0), 0.0); g.ship = a_boat(way.at, way.facing); g.hulls[0] = g.ship.body }
    let h = kit.hand(HANDS, 0)
    g.ship.goes(kit.Pedals { gas: h.axis("gas"), brake: h.axis("brake"), steer: h.axis("steer") })
    let p = kit.pose_of(g.ship.body).at
    let out = kit.at(p.x, 0.0, p.z).length()
    let to = if g.island { "harbour" } else { "island" }
    if out > WANTED { kit.readies(to) }
    // Where it is not ready the fog stands and the ship sails on in it, as long as that takes.
    if out > GONE { kit.goes(to, .AsLeft) }
    g.say.dims(if g.island { DARK } else { LIGHT }, "fog", std.f32.clamp((out - FOG) / (GONE - FOG - 10.0), 0.0, 1.0))
    if g.island {
        g.fire = std.f32.max(g.fire - 1.0 / BURNS, 0.0)
        if out < 14.0 && g.fire < 0.5 { g.say.offers("wood", "Put wood on the fire"); if h.pressed("wood") { g.fire = 1.0 } }
        g.say.dims(DARK, "fire", g.fire)
    }
}
fn after(mut _g: State) needs { api.World } {}
/// The tick ends in the other place. The ship lies there where it was left, or is not there at all: it is put on the way in, as fast as it was.
fn arrived(mut g: State) needs { api.World } {
    let c = kit.came()
    g.island = c.here == "island"
    g.trips += 1
    if g.island { g.fire = std.f32.max(g.fire - c.away.to_f32() / BURNS, 0.0) }
    let i: u64 = if g.island { 1 } else { 0 }
    let .Some(way) = (if g.island { ISLAND } else { LEVEL }).way("sea") else { return }
    if g.hulls[i] == 0 { g.hulls[i] = a_boat(way.at, way.facing).body }
    g.ship.body = g.hulls[i]
    let turn = kit.turn_of(kit.at(0.0, way.facing, 0.0))
    let _ = api.World.put_body(g.ship.body, way.at.add(kit.at(0.0, 0.15, 0.0)).raw(), turn)
    let _ = api.World.set_velocity(g.ship.body, kit.turned_by(turn, kit.at(0.0, 0.0, 10.0)).raw(), kit.at(0.0, 0.0, 0.0).raw())
}
fn shown(g: State) -> Vec<kit.Shown> needs { api.World } {
    let all: Vec<kit.Shown> = []
    if g.ship.body == 0 { return all }
    g.ship.shown(1, kit.rgb(0.8, 0.8, 0.75), mut all)
    sea_shown(kit.pose_of(g.ship.body).at, 22, mut all)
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
    kit.places(mut t, [kit.Place { level: ISLAND, light: DARK }])
    kit.arrives<State>(mut t) { mut now => arrived(mut now) }
```

```sh
./duniya step 1
./duniya look --view from:14.0,5.0,-14.0:at:0.0,1.0,4.0
./duniya step 700 --push gas=1
./duniya step 400 --push gas=0.4
./duniya look --view from:-14.0,4.0,-6.0:at:2.0,1.5,18.0
```

`step` says in `game.went` when it went where, by which way, and for how long nobody had been there. What a thing is called goes with the place: at the island there is no `harbour/piece-2`, and whoever asks for one is told so.

What the words of places do:

| | |
|---|---|
| `kit.places(mut t, [kit.Place { level: ISLAND, light: DARK }])` | the places of the game beside the one it begins in, 16 with it. One state, one tape, one clock, one chance for all |
| `kit.readies("island")` | it is wanted soon: its pictures and sounds are made while the game goes on, a little for each picture. Say it early, and as often as you like |
| `kit.ready("island")` | how far that is, 0 to 1: for a lift that goes as long as it must, a fog that stands until then |
| `kit.goes("island", .AsLeft)` | there at the end of this tick, or of the first in which it is ready. `.AsLeft`: as it was left, or as the level has it if nobody was there. `.New`: as the level has it |
| `kit.goes("island", .AsLeft, [kit.comes("pier")])` | whoever plays at seat 0 comes in by the way called `pier` in the level's `ways_in`, turned as that says, standing. `.at_seat(1)`: that one. `.keeps_speed()`: as fast as they went, turned with them. Who is not named is where they stood when they left, or where the level puts them |
| `kit.arrives<State>(mut t) { mut now => .. }` | in `door.blood`: once, in the tick that ends there. What your state knows of bodies by their numbers is of the other place: put it right here |
| `kit.came()` | in there and later: `here`, `from`, `way`, `new`, and `away`, the ticks for which nobody was here. A place that is left stands still: that plants grew or a fire went out is your rule, by that number |
| `kit.lets_go("harbour")` | forgets how it was left. It is new for whoever comes back, and gives its room back |

- **How the change looks is yours.** The engine cuts, from one picture to the next. A fog, a dark, a door that shuts, a scene: put it before `goes` and take it away after `arrives`.
- **A lamp or a sound that is said in the tick of arriving is dropped**, for it was said with the numbers of the place that was left. Say it from the next tick on.
- **Sounds go along.** Those of the place that is left fade in a third of a second, those of the other begin. A loop that is `.everywhere()` and stands word for word in both levels goes on as if nothing were.
- **Several pictures in one** (`kit.panes`) go along: the list is asked for in the new place at once, and none of them glides over from the old one. A pane that is `.on("monitor")` needs a piece of that name in the level where one is, so
  make the list by `now.here`. In a level with nobody a pane is `.through(kit.eye(from, at))`, or `.sees(..)` a view with an `about` or a `stands`; if all of the picture is such panes, the view of `kit.feel` is not needed.
- **What is held is held on.** A key, a button, a finger that is a game's own goes on in the other place. A finger in an area goes on if the new screen has an area of that name, and is let go if not; the areas are those of the new
  screen from its first picture on. `g.say.lets_go()` in `arrives`, or in any tick, ends all of it: whatever is down does nothing more until it was lifted. After `again` a finger that the point remembers is told as `lost`, and the one
  that is on the glass now as come new.
- **What it costs.** Each place left is kept whole: the ship's harbour is 6 kB. Places left and points to begin again from have 32 MB together; when that is full one stays where one is and is told why, and `lets_go` or `unmarks`
  makes room. A window keeps the meshes and pictures of a place that was left too, some megabytes, until it is let go.
- **When it is seen.** With `readies` said some seconds before, nothing is late but the change itself: for the island one picture of a Mac's window has 12 ms more to do and is not late; on a page it comes 20 to 40 ms after the one before,
  and 50 to 60 for a place with every stuff there is. With no `readies` it is all made in the one tick, and that is seen.
- `film` and `listen` go through a change. `take` is of a scene in one place, and refuses one that crosses.
- **A game that is played together over a line** can neither begin again nor go to another place yet: it is stopped with those words.
