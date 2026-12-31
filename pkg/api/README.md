# api

The contracts a game image may see ([D-126](../../docs/decisions.md)). A game image is `game/` plus this package and
nothing else: no access to files, clocks or processes (`caps: []`), no dependency on `sim` or
`phys`. A host (`pkg/live`) depends on it too, so both sides are generated from one text.

Three contracts live here:

1. **A service across the line** (`wire.blood`, `derive.blood`, `world.blood`): what a game
   may ask its host for. `world.blood` holds THE physics service, `api.World`.
2. **The door** (`door.blood`): the one export of an image, its registration table, and what a
   host checks before it takes an image in.
3. **The game's half** (`half.blood`, `hash.blood`): what a game writes for its state so that
   a host can run it, keep it, carry it and snapshot it without naming its type.

Check it: `BLOOD_NO_VERDICT_CACHE=1 blood test pkg/api` and `python3 pkg/api/tools/plant.py`
(42 faults planted one at a time; each must be caught by the test or the refusal it names).

## 1. A service across the line

One definition, written once:

```blood
@repr(C) @derive(Copy, api.Flat)
pub struct V3 { x: f32, y: f32, z: f32 }

@derive(Copy, api.Flat)
pub struct Reading { known: bool, v: V3 }       // `known` false: the number named no body

@derive(Copy, api.Flat)
pub struct Mass { known: bool, kg: f32 }

@derive(api.Port)
pub service World {
    fn bodies() -> u32                           // how many bodies the host lets a game name
    fn body(place: u32) -> u64                   // the number of the body at `place`; NO_BODY past the end
    fn position(body: u64) -> Reading
    fn velocity(body: u64) -> Reading
    fn turn(body: u64) -> Turned                 // Turned { known, turn, spin }: how it lies, and how it spins, radians a second
    fn speed_at(body: u64, place: V3) -> Reading // how fast that place of it goes, its spin counted
    fn mass(body: u64) -> Mass
    fn push(body: u64, impulse: V3) -> bool      // through the centre of mass, kg m/s
    fn push_at(body: u64, impulse: V3, place: V3) -> bool    // the same at a place of the world: it turns the body too
    fn twist(body: u64, impulse: V3) -> bool     // an impulse that only turns the body
    fn force(body: u64, force: V3, torque: V3) -> bool       // newtons through all of this tick: what holds a body up or drives it
    fn weight(body: u64) -> Weight               // Weight { known, kg, middle, heft }: how its weight lies
    fn set_weight(body: u64, weight: Weight) -> bool
    fn tick() -> u64                             // the tick being made
    fn draw() -> u64                             // the world's chance: the only chance a game may use

    // what happened: for the second call of a tick. The first call finds none.
    fn events() -> u32
    fn event(place: u32) -> Event                // kind: MET, MET_AGAIN, CAME_IN, WENT_OUT, LANDED, LEFT, CHANGED_DEPTH, IS_IN
    fn events_missed() -> u32
    fn tell(body: u64, on: bool) -> bool         // what meets this body from now on is told, or not

    // taking hold of a body
    fn set_kind(body: u64, kind: u32) -> bool    // FIXED, KINEMATIC, LOOSE
    fn set_target(body: u64, at: V3, turn: Q4) -> bool      // where a kinematic one is after this tick; every tick

    // walkers, by place
    fn walkers() -> u32
    fn walker(place: u32) -> Walker              // where, how fast, on what, how deep in water
    fn set_gait(walker: u32, gait: Gait) -> bool            // steps, slopes, sliding, weight, fall
    fn set_pace(walker: u32, pace: Pace) -> bool            // speeds, friction, jump
    fn set_depth(walker: u32, place: u32, depth: Depth) -> bool    // from, back, and what is left of its speed there
    fn forget_depths(walker: u32) -> bool

    // water, by place
    fn waters() -> u32
    fn water(place: u32) -> Water
    fn set_fluid(place: u32, fluid: Fluid) -> bool
    fn move_level(place: u32, to: f32, ticks: u64, smooth: bool) -> bool

    // the player, and questions
    fn controls() -> Controls                    // sticks, triggers, buttons, where the camera looks: as the tape has them. Seat 0's
    fn seats() -> u32                            // how many players there is room for
    fn seat(place: u32) -> Seat                  // Seat { taken, walker }: who sits there
    fn controls_of(seat: u32) -> Controls        // the same as `controls`, of any seat
    fn acts(seat: u32) -> Acts                   // what those hands do in the game's own words: a bit for each button it named, a number for each axis, a letter, when a press came
    fn point(seat: u32, n: u32) -> Point         // the pointer (0) or a finger: where on the picture, its buttons, and the ray into the world
    fn no_action(name: Name, kind: u32)          // the game asked for an action it never named: the host stops the tick and says so
    fn steer(walker: u32, wish: V3, part: f32, jump: bool) -> bool   // what a walker wants in this tick, in place of the input's
    fn face(walker: u32, facing: f32) -> bool
    fn ray(from: V3, along: V3, who: Asking) -> Hit                    // Hit.piece: which of the level's pieces it is, or NO_PIECE
    fn ball(from: V3, radius: f32, along: V3, who: Asking) -> Hit

    // bodies of the game's own
    fn make_box(half: V3, at: V3, turn: Q4, stuff: Stuff) -> Made      // Made { body, refused }: MADE, NO_ROOM, NOT_A_BODY
    fn make_ball(radius: f32, at: V3, stuff: Stuff) -> Made
    fn make_capsule(half_height: f32, radius: f32, at: V3, turn: Q4, stuff: Stuff) -> Made
    fn room() -> u32                             // how many more may be made
    fn remove(body: u64) -> bool                 // one the game made; never one of the level
    fn set_velocity(body: u64, velocity: V3, spin: V3) -> bool
    fn put_body(body: u64, at: V3, turn: Q4) -> bool                   // elsewhere at once, with the speed it has

    // joints: the words of `pkg/kit` for them are `kit.join`
    fn join(how: Join) -> u64                    // WELD, HINGE, BALL, SLIDE, WHEEL, as the two stand now; NO_JOINT if it cannot be
    fn rod(a: u64, b: u64, at_a: V3, at_b: V3, low: f32, high: f32, swings: f32, damps: f32) -> u64    // a rod, a rope, a spring
    fn unjoin(joint: u64) -> bool
    fn joint(joint: u64) -> Joint                // Joint { known, at, speed, force, torque }
    fn run_joint(joint: u64, speed: f32, most: f32) -> bool
    fn aim_joint(joint: u64, to: f32, swings: f32, damps: f32, most: f32) -> bool

    // the named points of the level's models, at rest: the words of `pkg/kit` for it are `kit.point_in`
    fn node(model: u32, name: u64) -> Node
    fn node_at(model: u32, place: u32) -> Node

    // those who walk by themselves: the words of `pkg/kit` for it are `kit.Folk`
    fn put_walker(walker: u32, feet: V3, facing: f32) -> bool          // elsewhere at once; false if there is no room
    fn fling(walker: u32, velocity: V3) -> bool  // off its ground and through the air, so fast: a spring, a second jump, a blow
    fn lend(part: u32, page: Page) -> bool       // what the next one who goes remembers of their way, page by page
    fn go(walker: u32, going: Going) -> Gone     // a tick of going somewhere: a wish for `steer`, and Goes, There, NoWay or Waits
    fn page(part: u32) -> Page                   // what it remembers now, to be kept in the state
    fn footing(walker: u32, place: V3, reach: f32, shut: u64) -> Footing    // the ground at a place, and whether they can walk there now
}
```

**A game can make bodies.** It keeps the number it is given: `bodies` and `body` list the level's only.

```blood
let got = api.World.make_ball(0.2, from, api.Stuff { density: api.density_of(5.0, api.ball_volume(0.2)) })    // 5 kg
if got.refused == api.MADE {
    g.mine.push(got.body)
    let _ = api.World.set_velocity(got.body, along, api.V3 { x: 0.0, y: 0.0, z: 0.0 })
}
```

`Stuff` is the kind, density, friction, restitution and layers. A body made is in the world's state, so a rewind takes it away or
brings it back and a swap keeps it. Its number is given to no other body, also when it is gone. Make boxes in a few sizes:
the world keeps every size it has seen.

**The engine has the mechanism; the numbers and the names are the game's.** `Gait`, `Pace`, `Depth`
and `Fluid` have plain defaults for a test room. They lie in the world's state, so they are in its
hash, and going back brings back the ones of then. A game hands them over in its first system in
every tick (`game.hand_over`), so a changed one holds from the first tick of a swapped image:

```blood
pub fn hand_over(mut _g: State) needs { api.World } {
    for i in 0..api.World.walkers() {
        let _ = api.World.set_pace(i, PACE)
        let _ = api.World.set_depth(i, 0, api.Depth { name: api.name_of("paddling"), from: 0.2, back: 0.05, speed: 0.8 })
    }
}
```

**A game for many** asks for each seat, every tick, for people come and go; a game for one asks `controls()` and need not know the word:

```blood
for i in 0..api.World.seats() {
    let s = api.World.seat(i)
    if s.taken { act(mut g, s.walker, api.World.controls_of(i)) }
}
```

`Acts` and `Point` are numbers with no names on purpose: [`kit`](../kit/README.md) has the names (`kit.hand(HANDS, 0).pressed("jump")`), and a game made with it asks for neither.

There are no joints and no meshes in it: a game makes boxes, balls and capsules, one shape a body. **No operation fails.** A
body is a number the host gave out; a number that names no body (never given out, or the body
is gone) and an impulse that is not a number are answered by a value that says so:
`known: false`, or `false` for a push that was not made. `api.NO_BODY` (0) names none.
`pkg/play` serves it from the real `sim.World`; `pkg/live`'s stand-in host from a list of
points.

A second service, `api.Bodies`, is **test content** in `fixture_tests.blood` (namespace `api`): the
tests of the wire, the door and the swap want one small enough to read at a glance. It has three
operations. No image can see it, since an image is assembled without `_tests` files.

`@derive(api.Port)` writes everything that is per operation, for both sides:

| generated | who uses it | example |
|---|---|---|
| `layer World.ViaHost(t: api.Table)` | an image's door provides it; every operation puts its arguments into words, crosses, takes the result | `provide { api.Up, api.World.ViaHost(api.World_table(mut t)) } { table(mut t) }` |
| `fn World_serve(op: u32, mut w: api.Words) -> u32 needs { World }` | the host's C function calls it under the host's own layer | `provide { api.World.Standin(ctx) } { api.World_serve(op, mut w) }` |
| `fn World_shape() -> api.Shape` | the definition as text and its hash: what both sides were generated from | `live.offer([api.World_shape()])` |
| `fn World_table(mut turn: api.Turn) -> api.Table` | in an image's door: asks the host for the service and lists the need on the card | see the door below |
| `fn World_offer(fp: u64, ctx: u64) -> api.Table` | in a host: offers the service, with its C function's address and the word it wants back | `hands.add(api.World_offer(world_at(), half))` |

A system names the service and nothing else: `pub fn drift(mut g: State) needs { api.World }`.
The same system runs in a test on any layer of `World`, with no host at all.

**What Blood 0.0.24 cannot generate, and what stands in for it.** A deriver can emit a layer
and plain functions but no function with an attribute, so `@c_fn`, `@c_symbol`, `@indirect`
and `@export` cannot be generated. Instead of one C function per operation there is **one C
shape for every service**, written once here as `api.Up.call`:

```blood
@c_fn("live_standin_world")                                  // in a host, once per service
pub fn host_world(ctx: u64, op: u32, mut w: api.Words) -> u32 {
    provide { api.World.Standin(ctx) } { api.World_serve(op, mut w) }
}
extern service Down {
    @c_symbol("live_standin_world") fn world() -> std.ffi.CFn<fn(u64, u32, mut api.Words) -> u32>
}
```

Those lines are the same for every service and name no operation, so there is nothing in
them that can drift when a service changes. The hand-written shapes that remain are two,
each spelled on both sides: `api.Up.call` against a host's `@c_fn`, and `api.Ask.door`
against an image's `@export`. The tests call through real C functions of both, so a side
that drifts fails them (`plant.py`: "a door takes its state and its argument in the other
order"). What can still disagree is two builds of the
definition, and that is checked twice: the host refuses an image whose card names another
shape (`api.accept`), and the image finds its table by name **and** shape (`Hands.find`), so a
table of another shape is no table. A test with known numbers (`port_tests.blood`, and the
`wire` case of `pkg/live/tools/try.sh`) fails when the generated sides disagree.

What may cross: `bool`, `u8`, `u16`, `u32`, `u64`, `i32`, `i64`, `f32`, `f64`, and
`@derive(api.Flat)` structs of them, up to 16 words a call. The deriver refuses, by name, an
operation that `fails`, a `mut` or `move` argument, text, arrays, and a call over 16 words.

| name | what it is | example |
|---|---|---|
| `api.Words` | the 16 words of one call; a word past the last is dropped and reads as zero | `let w = api.Words.new(); w.push(7); w.rewind(); w.pull()` |
| `api.WORDS`, `api.SERVICES` | 16 words a call, 8 services a host | |
| `api.Flat` | a value that crosses as whole words; `@derive(api.Flat)` on a struct | `api.Flat.put<V3>(v, mut w)`, `api.Flat.take<V3>(mut w)` |
| `api.Port` | the trait to derive on a service | `@derive(api.Port) pub service World { .. }` |
| `api.Table` | one service as a host hands it over: name hash, shape hash, address, the host's word | `api.Table.none()` calls nothing and reads as zeros |
| `api.Hands` | every table of a host; passed to the door with every call | `let h = api.Hands.none(); h.add(t); h.find(name, shape)` |
| `api.Shape` | a definition as text with its hash | `api.World_shape().text` starts `"api.World{bodies()->u32;body(u32)->u64;..` |
| `api.name_hash` | the hash of a service's full name or of a shape's text (FNV-1a) | `api.name_hash("api.World")` |
| `api.Up` | the call by address; provided by an image's door, used by generated layers only | `provide { std.Unsafe } { provide { api.Up, .. } { .. } }` |
| `api.cross` | one call across the line; called by generated layers only | |
| `api.SERVED`, `api.NO_SUCH_OPERATION` | what a host's C function answers | an unknown operation reads as zeros in the image |
| `api.World`, `api.V3`, `api.Reading`, `api.Mass`, `api.NO_BODY` | THE physics service and its values, above. The others are `api.Q4`, `api.Event`, `api.Walker`, `api.Gait`, `api.Pace`, `api.Name`, `api.Depth`, `api.Water`, `api.Fluid` | `if api.World.position(b).known { let _ = api.World.push(b, api.V3 { x: 0.0, y: 9.0, z: 0.0 }) }` |

## 2. The door

An image exports one C function, `duniya_image` (`api.SYMBOL`), of the shape `api.Ask.door`:

```blood
fn table(mut t: api.Turn) needs { api.World } {
    api.half<State>(mut t)                                          // the eleven game.* entries
    api.system<State>(mut t, "drift") { mut g => drift(mut g) }     // a system, by name
    api.entry(mut t, "probe.bodies") { _state, arg => probe(arg) }  // anything else, by name
}

@export("duniya_image")
pub fn door(what: u32, slot: u32, state: u64, arg: u64, hands: api.Hands) -> u64 {
    let t = api.Turn.open(what, slot, state, arg, hands)
    provide { std.Unsafe } { provide { api.Up, api.World.ViaHost(api.World_table(mut t)) } { table(mut t) } }
    t.close()
}
```

The table is a function that is run on every call, because a stored function cannot carry a
`needs` row in Blood 0.0.24. The same run answers all three questions a host asks:

| `what` | the door answers |
|---|---|
| `api.VERSION` | `api.DOOR` (1). A host asks this first and touches nothing else unless it is right. |
| `api.CARD` | a `std.hot` box of `api.Card`: every entry's name in slot order, and every service the door wired, with the shape it was built against |
| `api.CALL` | runs the entry in `slot` on the box `state` with `arg`; `api.NONE` when it could not |

| name | what it is | example |
|---|---|---|
| `api.Ask` | the door, called by address; a host provides it | `api.Ask.door(door, api.CALL, slot, state, arg, hands)` |
| `api.Card`, `api.Need` | what an image says of itself | `card.slot("game.hash")?` looks a name up; a slot means nothing in another image |
| `api.Offer` | what a host offers (`services`) and asks of every image (`entries`) | `api.Offer { services: [api.World_shape()], entries: api.game_entries() }` |
| `api.accept` | THE check before an image is taken: door version, every entry the host calls, every service the image asks for under the host's shape | `api.accept(card, offer)?` |
| `api.Refused` | why not, in words for a person | `"the image was built against another definition of api.World; the host's is .."` |
| `api.Turn` | one call at the door, as the table sees it | `Turn.open`, `t.entry(name)`, `t.state()`, `t.arg()`, `t.answer(v)`, `t.close()` |
| `api.NONE` | "no value": all bits set | an entry that could not do its work answers it |

An entry runs only when every service the door asked for was found; an image handed a host
without its services answers `api.NONE` to every call rather than calling address 0.

## 3. The game's half

The state is two halves, each in its own `std.hot` box. The host's half never changes type.
The game's half is any struct that derives `std.Json` and implements `api.Half`:

```blood
@derive(std.Json)
pub struct State { tick: u64 = 0, rng: u64 = 0, movers: Mover.SoA = Mover.SoA.new(), systems: Vec<str> = [] }

impl api.Half for State {
    fn fresh(seed: u64) -> State { .. }
    fn hash(g: State) -> u64 { .. }
    fn rows(g: State) -> u64 { g.movers.len() }
    fn systems(g: State) -> Vec<str> { g.systems.clone() }         // before physics
    fn after(g: State) -> Vec<str> { g.systems_after.clone() }     // after it; leave it out if there are none
    fn mend(mut g: State) {}                 // one api.fill line per column ever added
}
```

`api.half<State>(mut t)` turns that into the eleven entries a host calls by name. They are plain:
a box number in, a number or a box of text or bytes out.

| entry | const | what it does |
|---|---|---|
| `game.new` | `api.GAME_NEW` | `arg` = seed; answers the box of a fresh state |
| `game.fits` | `api.GAME_FITS` | 1 when the box in `state` holds this image's state type: keep it in place |
| `game.hash` | `api.GAME_HASH` | the hash of the state |
| `game.rows` | `api.GAME_ROWS` | the rows of all its tables |
| `game.systems` | `api.GAME_SYSTEMS` | a box of `Vec<str>`: the systems of a tick's first call, before physics, in order |
| `game.after` | `api.GAME_AFTER` | the same of its second call, after physics; it may be empty |
| `game.write` | `api.GAME_WRITE` | a box of `str`: the state as text, fields by name |
| `game.read` | `api.GAME_READ` | `arg` = a box of that text; answers the box of a new state, mended; `NONE` if it does not read |
| `game.pack` | `api.GAME_PACK` | a box of `Vec<u8>`: the state for a snapshot. 8 bytes of row count, then the text of `game.write` |
| `game.restore` | `api.GAME_RESTORE` | `arg` = a box of those bytes; the state in `state` becomes that one, read as `game.read` reads (by field name, mended, the rows counted), so bytes an older image packed are read too; unchanged on failure |
| `game.drop` | `api.GAME_DROP` | gives the box up |

| name | what it is | example |
|---|---|---|
| `api.Half` | the trait above | `impl api.Half for State { .. }` |
| `api.half` | the eleven entries for a state type | `api.half<State>(mut t)` |
| `api.system` | one system under a name, that cannot stop the tick | `api.system<State>(mut t, "clock") { mut g => g.tick += 1 }` |
| `api.system_or_stop` | one system that answers `api.GO` or its own stop code, 1 to `api.STOP_HOST - 1`: why the tick cannot go on | `api.system_or_stop<State>(mut t, "drift") { mut g => drift(mut g) }` |
| `api.GO`, `api.STOP_HOST`, `api.STOP_NOT_RUN`, `api.STOP_BAD_CODE` | no stop; the first code that is the host's; a system that could not be run; a game that answered a host's code | `if code == api.STOP_NOT_RUN { .. }` |
| `api.stop_code` | a system's answer as a host reads it | `api.stop_code(answer)` |
| `api.entry` | any other entry: `(state, arg) -> u64` | `api.entry(mut t, "bench.calls") { _state, arg => bench(arg) }` |
| `api.fill` | the mending step for a column a table gained | `api.fill<u8>(mut g.movers.mood, g.movers.id.len(), 0)` |
| `api.game_entries` | the eleven names, in slot order | `live.offer` asks them of every image |
| `api.mix`, `api.mix_text`, `api.mix_bytes`, `api.HASH_START` | the hash a state half is built on | `h = api.mix(h, g.tick)` |
| `api.whole` | the hash of a tick: both halves | `api.whole(game, host)` |
| `api.draw`, `api.draw_unit` | chance from a seed held in the state (SplitMix64) | `api.draw_unit(mut g.rng) * 6.0` |

## What is weak

- Packed bytes are the same text as `game.write`, as bytes, behind a row count: `bind.Pack` cannot be derived for
  a struct that holds an `X.SoA` table in 0.0.24. Correct, not small: 5.8 KB for 96 rows.
- A table that gained a column and was not mended reads back with **no** rows (a table is as
  long as its shortest column). Only the row count stands between that and a silent loss.
- An operation cannot fail (a failure is a value in the answer: ruled so), take text or take
  a slice yet. The deriver says so by name.
- The JSON text of the state holds floats; two machines must write the same digits for the
  snapshot hashes to agree. They do on an M3 and a Haswell for 10,000 ticks of the room
  (`pkg/play/out/hashes-*.txt`); nothing proves it for every float.
- Entries and services are found by exact name; nothing checks an entry's meaning.
