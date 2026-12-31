# A road, a river, a street, from a number

A track drawn by hand has steps, trees in the road and bends that nobody sees coming. The kit makes ways instead: the game says in a few lines what it would like, and every number (a **seed**) gives another way like that, whole,
the same to the last bit on every machine. The maker knows no kart: **what a course is like is your game's**, in its `Wish`. Below, one small game with a road, then the same game with a river.

`./duniya words Wish` (`Stretch`, `Bend`, `WayKind`, `Likes`, `Mover`, `Stands`, `Route` ..) says every part and its numbers. `examples/ways` in the engine's folder is a whole small game on one: a boat down a river, and four worlds for a road.

## A course from a number

Nobody is in the level, and the eye goes round. The way is made when the game is loaded, in some milliseconds, and not by the compiler, which would take minutes.

`course.blood`, a new file:

```blood
namespace game

fn bend(runs: kit.Span, turns: kit.Span, round: kit.Span) -> kit.Bend { kit.Bend { runs, turns, round } }
const WISH: kit.Wish = kit.Wish {
    long: kit.span(600.0, 1000.0), kind: kit.WayKind { half: 6.0, hills: 12.0, leans: 8.0 }
    stretches: [
        kit.Stretch { name: "straight", least: 1, most: 2, bends: [bend(kit.span(80.0, 130.0), kit.span(40.0, 110.0), kit.span(30.0, 50.0))] }
        kit.Stretch { name: "sweeper", love: 1.5, bends: [bend(kit.span(0.0, 30.0), kit.span(80.0, 180.0), kit.span(42.0, 70.0))] }
        kit.Stretch { name: "hairpin", most: 3, bends: [bend(kit.span(20.0, 60.0), kit.span(150.0, 200.0), kit.span(18.0, 24.0))] }
    ]
}
/// The first from `seed` on out of which something comes. Another number, another course.
fn found(w: kit.Wish, seed: u32) -> kit.Route { for s in seed..seed + 2000 { if w.makes(s) is .Some(m) { return m.route.clone() } }; kit.route([kit.leg(40.0, 180.0, 40.0), kit.leg(40.0, 180.0, 40.0)], w.kind) }
const THINGS: Vec<kit.Stands> = [kit.Stands { what: "tree", round: 1.2, high: 7.0, off: kit.span(3.0, 50.0), many: 12.0, group: kit.span(1.0, 4.0), size: kit.span(0.7, 1.5) }]
fn plain(r: f32, g: f32, b: f32) -> kit.Stuff { kit.Stuff { colour: kit.rgb(r, g, b), rough: 1.0 } }
fn tree() -> kit.Mesh {
    let (points, corners): (Vec<kit.V3>, Vec<u32>) = ([kit.at(0.0, 7.0, 0.0)], [])
    for i in 0u32..7 { let a = i.to_f32() * 0.8976; points.push(kit.at(1.5 * std.f32.cos(a), -0.4, 1.5 * std.f32.sin(a))); for q in [(i + 1) % 7 + 1, i + 1, 0] { corners.push(q) } }
    kit.Mesh { points, corners, smooth: false }
}
/// The way, its rails and what carries it, the ground that comes up to its edge, and what stands beside it: never in it, whatever the number.
fn laid(r: kit.Route) -> kit.Level {
    let (land, zero): (kit.Terrain, kit.V3) = (r.terrain(90.0, 3.0), kit.at(0.0, 0.0, 0.0))
    let all: Vec<kit.Piece> = [kit.mesh(zero, r.road(9.0), TOP).named("way")]
    for m in land.meshes(9.0) { all.push(kit.mesh(zero, m, LAND)) }
    for m in [r.verge(land, true, 5.0), r.verge(land, false, 5.0)] { all.push(kit.mesh(zero, m, VERGE)) }
    for m in [r.rails([kit.lip(0.0, 0.3, -1.0), kit.lip(0.0, 0.3, 0.7), kit.lip(0.0, 0.0, 0.7), kit.lip(0.0, 0.0, -1.0)], 9.0, kit.Rails {}), r.decks(1.0, 3.0, 9.0)] { if !m.corners.is_empty() { all.push(kit.mesh(zero, m, PALE)) } }
    for m in kit.many_of(r.stands(land, THINGS, 7), 0, tree()) { all.push(kit.mesh(zero, m, TREE)) }
    for m in marks(r) { all.push(kit.mesh(zero, m, PALE).air()) }
    kit.Level { name: "course", who: .Nobody, open: 1.0, pieces: all }
}
const LAND: kit.Stuff = plain(0.16, 0.22, 0.07)
const VERGE: kit.Stuff = plain(0.36, 0.28, 0.14)
const PALE: kit.Stuff = plain(0.62, 0.58, 0.50)
const TREE: kit.Stuff = plain(0.03, 0.10, 0.05)
```

`level.blood`, a new file:

```blood
namespace game

fn way() -> kit.Route { found(WISH, 1) }
const TOP: kit.Stuff = plain(0.06, 0.06, 0.075)
/// What goes by under one's wheels: without it nobody sees how fast they go.
fn marks(r: kit.Route) -> Vec<kit.Mesh> { [r.lays(r.dashes(12.0, 3.0, 0.0, 0.2), 0.04), r.lays(r.seams(kit.span(7.0, 15.0), 0.2, 3), 0.03)] }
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
pub const HANDS: kit.Hands = kit.Hands { does: [kit.button("go")], ways: [kit.way("keys", [kit.by("go", "Space")])] }
/// From the driver's seat.
fn view(g: State) -> kit.View needs { api.World } { kit.View { stands: .Some(kit.Stand { eye: g.eye.add(kit.at(0.0, 2.2, 0.0)), at: g.ahead.add(kit.at(0.0, 0.8, 0.0)) }), wide: 64.0, eases: 0.0, body: false } }
```

`game.blood`, a new file:

```blood
namespace game

@derive(std.Json) pub struct State { say: kit.Say = kit.Say {}, line: Vec<kit.V3> = [], tick: u32 = 0, eye: kit.V3 = kit.V3 {}, ahead: kit.V3 = kit.V3 {} }
fn happens(mut g: State) needs { api.World } {
    g.say.begin()
    if g.line.is_empty() { g.line = way().line.places.clone() }
    g.tick += 1
    let k = (g.tick / 5).to_u64()
    let (a, b, t) = (g.line[k % g.line.len()], g.line[(k + 1) % g.line.len()], (g.tick % 5).to_f32() / 5.0)
    g.eye = a.scale(1.0 - t).add(b.scale(t)); g.ahead = g.line[(k + 8) % g.line.len()]
}
```

`words.blood`, a new file:

```blood
namespace game

pub const FILES: Vec<str> = []
```

`door.blood`, a new file:

```blood
namespace game

impl api.Half for State {
    fn fresh(_seed: u64) -> State { State {} }
    fn hash(g: State) -> u64 { kit.hash(g) }
    fn rows(_g: State) -> u64 { 0 }
    fn systems(_g: State) -> Vec<str> { ["happens"] }
    fn after(_g: State) -> Vec<str> { [] }
    fn mend(mut _g: State) {}
}
fn table(mut t: api.Turn) needs { api.World } {
    kit.game_made<State>(mut t, { => laid(way()) }, LIGHT, PACE) { g => g.say.clone() }
    kit.feel<State>(mut t, HANDS) { g => view(g) }
    api.system<State>(mut t, "happens") { mut g => happens(mut g) }
}
@export("duniya_image")
pub fn door(what: u32, slot: u32, state: u64, arg: u64, hands: api.Hands) -> u64 {
    let t = api.Turn.open(what, slot, state, arg, hands)
    provide { std.Unsafe } { provide { api.Up, api.World.ViaHost(api.World_table(mut t)) } { table(mut t) } }
    t.close()
}
```

```sh
./duniya load --replace
./duniya step 300
./duniya look
```

What to change for what:

| It should | Change |
|---|---|
| be for somebody else: a kart, a horse, a chase on foot | `mover`: their pace, brakes, and the narrowest circle they hold. The maker says what is dull, hard or seen too late *for them* |
| be easier, or bolder | `likes.skill`, `likes.winds`; which stretches there are and how much each is loved |
| go over itself, or never | `rounds` (1 a ring, 0 an eight, 2 a snail) and `crosses` |
| have short cuts, tunnels, jumps | `cuts` and `least_cuts`; `tunnels`; a `Bend` with `jump` |
| be the best of many | `WISH.best(1, 1000)[0]`: all that come out of a thousand numbers, the best first. That takes seconds: do it once, beforehand |
| stop a kart | `r.solids(kit.Rails {}, kit.solid_things(things, THINGS))`, and each tick `.stops(was, now, round, tall)`: rails, trees and houses as they are seen |

If no number gives anything, `WISH.losses(1, 1000)` says by what they were lost.

## The same as a river

Only the wish is another: it is **open**, so it ends somewhere else than it began; the land tilts towards the sea; and `runs_down` makes it water, of which no metre lies higher than the one before. A side arm round an island is a second way.

`level.blood`, a new file:

```blood
namespace game

const RIVER: kit.Wish = kit.Wish {
    long: kit.span(700.0, 1100.0), apart: 22.0, crosses: 0, rounds: [kit.Loved { of: 0.0 }]
    kind: kit.WayKind { half: 9.0, rim: 1.2, closed: false, hills: 14.0, waves: 230.0, tilts: 0.04, runs_down: 0.006 }
    mover: kit.Mover { top: 17.0, gains: 5.0, brakes: 7.0, free: 34.0, skilled: 10.0 }
    cuts: [kit.ShortCut { name: "side arm", half: 4.2, round: 22.0, saves: kit.span(-1.5, 3.5) }]
    stretches: [
        kit.Stretch { name: "loop", bends: [bend(kit.span(10.0, 40.0), kit.span(120.0, 190.0), kit.span(32.0, 48.0))] }
        kit.Stretch { name: "pool", least: 1, most: 2, bends: [kit.Bend { wide: 2.0, ..bend(kit.span(40.0, 60.0), kit.span(30.0, 60.0), kit.span(60.0, 90.0)) }] }
        kit.Stretch { name: "narrows", bends: [kit.Bend { wide: 0.5, ..bend(kit.span(50.0, 90.0), kit.span(15.0, 50.0), kit.span(50.0, 80.0)) }] }
    ]
}
fn way() -> kit.Route { found(RIVER, 1) }
const TOP: kit.Stuff = plain(0.03, 0.13, 0.17)
/// Streaks along it, as the water draws them.
fn marks(r: kit.Route) -> Vec<kit.Mesh> { [r.lays(r.worn_places(kit.span(1.0, 5.0), kit.span(4.0, 14.0), kit.span(0.08, 0.22), 5), 0.03)] }
```

```sh
./duniya load --replace
./duniya step 300
./duniya look
```

Its colour and its marks are of the same file. `streams` in `examples/ways` goes further: a line along the banks, and foam where it falls fast. Nothing of it moves yet: a shader of your own (`surface_shader`) can. What a boat does on it is the game's: `examples/ways/game/src/boat.blood` is one in eighty lines, which asks the course how high the water lies, how fast it falls and where the bank is. For one with a body, on waves: `floats.blood`, and `DRIVES.md`.

## Is it whole, and to keep one

`route.wrongs(MOVER)` says what is wrong with **any** course, one drawn by hand too (`kit.route_through(points, kind)`): gaps, kinks, too steep, too near itself, too little room under a bridge, a bend seen too late, water that goes up; each with its place
and by how much. `route.in_ways(land, things, THINGS)` says what stands in it. A course that comes out of a `Wish` has been asked already.

A game that keeps its courses once and for all has them as text: `route.text("HARBOUR")` is a constant of its source, with the legs it came from, which a person can read and change (`route.with_leg`). In the engine's folder
`python3 pkg/kit/tools/routes.py` makes, draws, proves and bakes them; `routes.py check FILE.blood` says what is wrong with one and draws a ring at each place.

**What it does not do:** loops that stand on their heads, a net of roads with crossings, a course that is made while somebody drives on it. A course nobody drove is not yet a good one: `Likes` measures, and does not play.
