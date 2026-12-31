# sim: the fixed tick

The tick loop of the engine: phases, the tape, the snapshot and its hash, rewind ([chapter
12](../../docs/design/12-simulation-and-scripts.md), sections 1, 2 and 6).

- Nothing in `sim.World` or in a phase reads a clock, a random source, a file or a thread's
  identity. Time is `World.tick`, input is one `Record` of the tape, with an input for each player, chance is `World.chance`.
  Nothing is kept outside a world either, so any number of them run in one process, each on whatever thread is free.
  No function of the simulation has a `needs` row.
- `caps: [.Scheduler]`, passed on because bbox3d's package declares it. Not granted: clock,
  random, files, network, processes, arguments, the terminal. The program that reads a tape and
  prints hashes is a package of its own, [`headless`](../headless/package.blood), so a package
  that uses `sim` grants `.Scheduler` and nothing else.
- It depends on `core` and `phys`, and never names bbox3d.
- **It knows no game.** How a walker goes, what a depth of water is called and does, why water
  rises, what a blow means: a definition or a call of the game's. The defaults are a test room's.

```sh
BLOOD_NO_VERDICT_CACHE=1 blood test pkg/sim      # 68 tests; most of the time is a few of them
MANY_FULL=1 blood test --release pkg/sim -k "field of" --timeout 900 --show-output    # many players: all 10,000 ticks
python3 pkg/sim/tools/plant.py                   # 118 planted faults, each caught by the test named for it
pkg/sim/tools/same.sh                            # both rooms' tapes, against every other machine's hashes
```

## Two halves

The **host's half** is `sim.World`: the tick, the generator, the physics world, the walkers. The
**game's half** belongs to the game, lives in its hot-swapped image, and the host never names its
type. The host is given a `sim.Game`: four function pointers and one number.

```blood
@derive(Copy)
pub struct Game {
    pub state: u64                                   // names the game's state to the game: a std.hot box
    pub phase: fn(u64, mut World) -> u32             // a tick's first call, before physics; 0, or the game's code for "cannot go on"
    pub after: fn(u64, mut World) -> u32             // its second, after physics; sim.no_phase if there is nothing to do
    pub pack: fn(u64, mut std.bytes.Bytes) -> ()     // appends the game's half as bytes
    pub unpack: fn(u64, [u8]) -> bool                // makes the game's half what pack wrote; false and nothing changed if not its own
}
```

What a game supplies:

| | Must |
|---|---|
| `state` | Anything that lets its own functions find its state. The host hands it back as the first argument of every call and never looks at it. |
| `phase` | Say what is to be done. It runs after input and before physics, and finds no events. Change the host's half only through `World`'s public calls (`w.physics.push`, `w.draw()`, ...), and its own half as it likes. Read no clock, no random source but `w.draw()`, no file, no thread's identity. |
| `after` | See what came of it: `w.events()`, `w.event(i)`. The same rules. What it does to a body is carried out in the next tick. |
| `pack` | Append everything of its half that its future depends on. The same state gives the same bytes on every machine: no NaN, no pointer, no padding. |
| `unpack` | Take exactly what `pack` wrote. Answer `false`, having changed nothing, for anything else. |

`World` does not hold the `Game`; it is passed to every call that needs it, so after a hot swap
the daemon passes a new one made from the new image's names.

### The game's half as closures

A `Game` is function pointers, and a function pointer cannot hold anything: a caller whose game
half is a value it holds (a loaded image, a session) has nowhere to put it. Every call that takes
a `Game` therefore has a twin that takes the same three things as closures, which see whatever is
in scope where they are written. The `Game` forms are these twins with `game.phase(game.state,
..)`, `game.pack(game.state, ..)` and `game.unpack(game.state, ..)` passed in; both do the same
thing, in the same order, to the same bits, and a phase under `@budget(max_heap_allocs: 0)` stays
under it through either.

| With a `Game` | With closures | Example |
|---|---|---|
| `sim.step` of a game with nothing to do after physics | `sim.step_with(mut w, record, game)` | `sim.step_with(mut w, tape.at(w.tick)) { mut world => mine.tick(mut world) }?` |
| the same, both calls | `sim.step_in_two(mut w, record, game)`, `game` told `sim.When.Before` or `.After` | `sim.step_in_two(mut w, tape.at(w.tick)) { when, mut world => mine.tick(when, mut world) }?` |
| `sim.phase_game(mut w, game)`, `sim.phase_after(mut w, game)` | `sim.phase_game_with(mut w, game)` | `sim.phase_game_with(mut w) { mut world => 0 }?` |
| `w.snapshot(game, mut into)` | `w.snapshot_with(mut into, pack)` | `w.snapshot_with(mut s) { mut out => out.push_bytes(mine.bytes()) }?` |
| `w.restore(game, s)` | `w.restore_with(s, pack, unpack)` | `w.restore_with(s, { mut out => out.push_bytes(was) }) { data => mine.take(data) }?` |
| `rewind.note(mut w, game)` | `rewind.note_with(mut w, pack)` | `rewind.note_with(mut w) { mut out => out.push_bytes(mine.bytes()) }?` |
| `rewind.seek(mut w, game, tape, tick)` | `rewind.seek_with(mut w, tape, tick, game, pack, unpack)` | `rewind.seek_with(mut w, tape, 245, { when, mut world => mine.tick(when, mut world) }, { mut out => out.push_bytes(was) }) { data => mine.take(data) }?` |

The closure of a game call answers 0, or the game's code for "cannot go on" (`GameStopped`).
`pack` appends; `unpack` answers `false`, having changed nothing, for bytes that are not its own.
What Blood 0.0.24 asks of the closures: one cannot fail through the function it is written in, so
a game half whose packing can fail packs before the call and hands the bytes in (as
`play.Session` does); and two closures of one call cannot both change the same local. `sim.Game.none()` is no game half at
all: the phase does nothing and the snapshot's game section is empty. `sim.testworld.standin` is a
stand-in for tests: a few counters in a `std.hot` box and a gust every 30 ticks.

## One tick

```blood
let b = sim.testworld.build(true)?                  // test content: a world, a stand-in game, a player
let w = b.world
let tape = sim.Tape.parse(bytes)?
while w.tick < tape.len() { sim.step(mut w, b.game, tape.at(w.tick))? }
```

`sim.step(mut w, game, record)` runs the phases in the order of chapter 12 ([D-133 and D-145](../../docs/decisions.md)):

| Phase | Function | Does |
|---|---|---|
| input | `phase_input(mut w, record)` | the last tick's events are forgotten; the record's edits, then the player's input into its walker's wish |
| scripts, ai-decide, motion-select | `phase_game(mut w, game)` | the game's first call, where those three will sit |
| physics | `phase_physics(mut w)` | water moves and floats what is in it (`phase_water`), bbox3d steps, then every walker is carried by its ground as it is now, moves, and is put onto it (`move_walkers`) |
| animation-pose, attach, perception, logical-sound | not written | their place is marked in `step_in_two` |
| the game, after | `phase_after(mut w, game)` | the game's second call: it reads the events |
| end | `phase_end(mut w)` | shapes made in the tick get their numbers; then `phase_snapshot` writes the frame value `w.frame` for presentation |

`step` fails with `phys.Refusal`, `core.Stale` (an edit names a walker that is not there) or
`GameStopped { tick, code }`.

| Name | What | Example |
|---|---|---|
| `World.new(physics, seed, walker_budget)` | a world at tick 0 around a physics world, for one player | `sim.World.new(move physics, 7, 4)` |
| `World.with_seats(physics, seed, walker_budget, seats)` | the same with room for so many players (below) | `sim.World.with_seats(move physics, 7, 160, 128)` |
| `Walker` | its `def`, a `phys.Mover`, `facing`, what it wants this tick, how deep in water it is, a body it watches and the angle to it | `sim.Walker { mover: phys.Mover { pos: start }, watch: head }` |
| `World.add_walker(walker)` | gives a `WalkerId`; fails `core.PoolFull` over the budget | `let id = w.add_walker(k)?` |
| `World.set_player(id)`, `World.player()` | the walker in seat 0, which is all a game for one needs | `w.set_player(id)?` |
| `Walker.want(way, part, jump)` | what a walker wants in this tick, whoever says it: a mind or a script. It holds until said otherwise | `w.walkers[i].want(way, 0.7, false)` |
| `World.walker(id)` | a copy of a walker | `w.walker(id)?.mover.pos` |
| `World.draw()` | the next number of the chance generator: the only chance in a tick | `let r = w.draw()` |
| `World.apply_edit(e)` | what one edit says; a command layer can try it on a world before it writes the edit to the tape | `w.apply_edit(e)?` |
| `w.frame` | the frame value: `tick`, `pushes`, `jumps`, a pose for each walker and each body | `w.frame.bodies[i].position` |
| `sim.DT`, `sim.SUB_STEPS`, `sim.TURN_STEP` | seconds a tick, bbox3d's sub-steps, radians a unit of turn | |

## Many players: seats (`seats.blood`)

A world has as many **seats** as it was made with; no number is built in, and 128 is tried. A seat is empty or holds a walker, and a
walker sits in one at most. One tick's record has one input for each seat, and they are steered in their order. Walkers
in no seat are the game's to move.

| Name | What | Example |
|---|---|---|
| `World.take_seat(seat, walker)` | sits it down, in place of who sat there. It has left any other seat | `w.take_seat(3, id)?` |
| `World.leave_seat(seat)` | empties it; its walker stands still where it is | `w.leave_seat(3)?` |
| `Edit.TakeSeat { seat, walker }`, `Edit.LeaveSeat { seat }` | the same, on the tape: how people join and drop out of a world that runs | `tape.push_all(inputs, [.LeaveSeat { seat: 3 }])?` |
| `World.walker_in(seat)`, `World.seat_of(walker)` | who sits there; where one sits | `w.walker_in(3)` is `.Some(id)` |
| `World.input_of(seat)` | a seat's input in the tick being made | `w.input_of(3).buttons` |

A seat or a walker that is not there fails with `core.Stale`, and so does a record with more inputs than there are seats. Who
sits where is state. As long as nobody sits but in seat 0 the snapshot has the bytes it always had, however many seats there are.

What it costs, on an Apple M4 with other work beside it (Blood 0.0.25, a release build): 10,000 ticks of a field with 128 players and 24
crates, and the same again going back 8 ticks at every one of them, are 100,000 ticks, 30,000 snapshots and 10,000 restores in all. They took 25 s on one thread.

## Bodies made while the world runs (`made.blood`)

| Name | What | Example |
|---|---|---|
| `World.make(form, kind, at, turn, stuff, by) -> u64` | a body at rest, from this tick on; its number. Fails with `NoRoom` or `NoBody`, and then nothing has changed | `w.make(.Ball { radius: 0.2 }, .Dynamic, at, phys.Quat {}, phys.Material {}, "throw")?` |
| `World.unmake(number) -> bool` | takes away one that was made; false for any other body | `w.unmake(n)` |
| `World.body_named(number)`, `World.number_of_body(body)` | from a number to the body it names now (`Body.none()` when it is gone), and back. A level's body's number is its handle | `w.body_named(n)` |
| `w.made` | `rows` by age, each with `serial`, `body`, `form`, `tick`, `maker()`; `last`, the serial of the newest there ever was; `most`, the ceiling (`MADE_MOST`, 128), which a host sets when it builds its level | `w.made.rows.len()` |

Why the number is not bbox3d's handle: that one comes round after 65,536 bodies at one place. The table is in the snapshot
(`DUNSNAP4`) from the first body made; a world that never made one is written as before (`DUNSNAP3`), so its hash is what it was.

## What a game sets

All of it is state: in the snapshot, in the hash, and brought back by going back. A run with another
number differs from the tick it was set. Through a hot image the same things are
`api.World.set_pace`, `set_gait`, `set_depth`, `set_fluid`, `move_level`, called in every tick.

| What | Where | Example |
|---|---|---|
| how a walker walks | `WalkerDef { speed, ground_accel, air_accel, friction, stop_speed, jump_speed }`, `w.walkers[i].def` | `sim.Walker { def: sim.WalkerDef { speed: 3.0 } }` |
| how it goes over the world | `WalkerDef.gait`, a `phys.Gait`: steps, slopes, sliding, fall, weight, whether it keeps its ground's velocity | `sim.WalkerDef { gait: phys.Gait { step_up: 0.5 } }` |
| depths of water | `WalkerDef.depths`: up to six `Depth { name, from, back, speed, accel, jump }`. `from` metres of water over its feet it comes in, `back` less it goes out again | `d.add(sim.Depth { name: sim.Name.of("one"), from: 0.3, back: 0.05, speed: 0.7 })` |
| water | `WaterVolume { low, high, fluid, layers, level }`, a box | `let pool = w.add_water(sim.WaterVolume { low, high, level: -1.0 })?` |
| where its surface goes | `move_level(id, to, ticks, .Even or .Smooth)`, or `set_level(id, y)` in every tick for a rule of the game's own | `w.move_level(pool, 0.5, 500, .Smooth)?` |

A depth's `name` is kept and never read by the engine. `Walker.depth_state` is 0 for none, 1 for the
first. The numbers of a depth act on the walker from the tick after it came into it.

## To begin again, and other places

| Word | What it does |
|---|---|
| `w.begins_here()?` | the level as it stands is its start: said once by whoever built it |
| `w.marks(name)?`, `w.again(name)?`, `w.unmarks(name)` | asked for in a tick by the game: a point is taken at the end of that tick, or everything goes back to one. `Name.of(START)` is the level's start |
| `w.takes_points(pack)?`, `w.goes_back(pack, unpack)?`, `w.sets_out()?`, `w.has_begun_again()?` | done behind the tick by the host, with the game's half: `play` does it |
| `w.is_place(name, ways)`, `w.has_also(other)` | this world is a place with a name; another lies beside it. The one that `w` is changes, the rest lie in it |
| `w.readies(name)?`, `w.ready_of(name)`, `w.goes_to(name, as_left)?`, `w.comes_in(..)?`, `w.lets_place_go(name)` | asked for in a tick. `Edit.Readies` on the tape says how far the host is, in sixteenths; from 16 on one goes |
| `w.point_bytes()`, `w.learn_point(bytes)?`, `w.save_shapes(mut out)`, `w.load_shapes(data)?` | all that a snapshot names and has not in it, for another world of the same levels: give it these, then `restore` |

A point and a place that was left are each a whole snapshot, named by its hash in the world's own state. `POINTS_MOST` is 16 and `POINTS_BYTES` 32 MB for both together; one more is refused. What was let go stays for `LET_GO`
ticks (2400), so that whoever goes back in time finds it. A world where nobody asks for any of it has the bytes and the hash it would have without.

## What happened: events

```blood
for i in 0..w.events() {
    let .Some(e) = w.event(i) else { break }
    match e.what { .Met => .., .Landed => .., .ChangedDepth => .., _ => {} }
}
```

| `What` | Says |
|---|---|
| `.Met`, `.MetAgain` | `body` and `other` touched, or hit again faster than `phys.WorldDef.hit_speed`; `point`, `normal`, `speed`, `impulse`. Only of shapes that tell (`phys.Material.tells`) |
| `.CameIn`, `.WentOut` | `other` and the sensor on `body` |
| `.Landed`, `.Left` | `walker` came down on `body` at `speed`; has no ground any more |
| `.ChangedDepth` | `walker` went from depth `was` to `now`, with `speed` metres of water over its feet |
| `.IsIn` | `walker` is in the sensor on `body`: told in every tick it is |

One list in one order on every machine: contacts by their bodies, sensors, then walkers. It is no
state. It is there from the end of physics to the end of the tick; the next input phase forgets it,
so that a tick after going back sees what the same tick saw the first time. `w.events_missed()`
says how many had no room. A walker is no body: a crate on its head is no contact.

## The tape

A record is one tick: an `Input` for each player (small integers) and any number of `Edit`s, which are
what a command from outside did. A command never changes the world directly: it is written to the
next tick's record and applied at the start of that tick's input phase, so a session an agent
drove replays to the same bits.

```blood
let tape = sim.Tape.new()
tape.push(sim.Input { move_y: 127, turn: 3 }, [sim.Edit.PushBody { body: crate, impulse: phys.Vec3.new(0.0, 80.0, 0.0) }])?
sim.step(mut w, game, tape.at(w.tick))?             // live play reads the tape too
let file = std.bytes.Bytes.new()
tape.encode(mut file)
```

| Name | What |
|---|---|
| `Input` | `move_x`, `move_y` (-127 to 127; y is forwards), `buttons` (`BUTTON_JUMP`), `turn` (steps of `TURN_STEP`), `hands` |
| `Input.hands`, `Hands` | a gamepad's worth, if the host has one: `look_x`, `look_y`, the triggers `left`, `right`, `buttons` (16 bits, the game's to name), and where the camera looks, `yaw` and `pitch` in units of `LOOK_STEP`. With it the move is counted from the camera, right is its right, and input turns no walker. `yaw_units(radians)`, `pitch_units(radians)`, `yaw_radians()`, `pitch_radians()` |
| `Input.acts`, `Acts` | **what a game of today has instead of all that**: its own actions. `down` and `pressed` (64 buttons, one bit each in the order the game named them), `axes` (16), where the seat looks, `said` (one letter), `when` (how long before the end of the tick the first four presses came, in 64ths), `points` (4 pointers or fingers: a share of the picture, buttons, wheel, and the ray that the host's camera made), `away` (nobody sits here, and the pointer speaks all the same). `.None` is a seat with nobody at it |
| `Input.rest()` | what a hand does that goes on as it is: what is held, and nothing that happens once. A tape writes the difference to this, and `pkg/net` guesses it |
| `Edit.SetBodyPosition { body, position }` | puts a body somewhere; rotation and velocity stay. A sleeping body stays asleep where it is put, in the air too |
| `Edit.SetBodyPosition { body, position, wake: true }` | the same, and the body wakes: put in the air, it falls. What a hand that moves a thing wants |
| `Edit.PushBody { body, impulse }` | an impulse through its centre of mass |
| `Edit.PlaceWalker { walker, position, facing }` | puts a walker somewhere, facing some way, standing still |
| `Tape.new()`, `Tape.with_capacity(ticks)` | an empty tape for one player |
| `Tape.with_seats(ticks, seats)`, `Tape.seats()` | the same for so many |
| `Tape.push(input, edits)` | the record of the next tick; refuses a float that is not finite and an unknown button. The input is seat 0's |
| `Tape.push_all(inputs, edits)` | the same with an input for each seat; those it has none for are at rest |
| `Tape.speaks(from, text)`, `Tape.words_at(tick)` | what the game calls its actions from a tick on, so that a tape finds them again by name when the game has put them in another order. The simulation does not read it |
| `Tape.at(tick)` | the `Record` (`inputs`, `edits`) that `step` reads when `World.tick` is `tick`. `record.input(seat)` is one of them |
| `put_change(mut out, was, now)`, `take_change(data, mut at, was)` | an input as what changed since another, 1 to 15 bytes: how a tape of many is written, and what `pkg/net` sends |
| `Tape.len()`, `Tape.edit_count()` | |
| `Tape.truncate(ticks)` | forgets every record from tick `ticks` on, with its edits: the tape that was recorded only that far. Nothing happens if the tape is no longer than that |
| `Tape.encode(mut out)`, `Tape.parse(data)` | the file, and back; `parse` fails with `BadTape` |
| `Tape.hash()` | `xxh64` of the file |
| `Tape.made_for(shapes)`, `Tape.shapes()`, `Tape.fits(mut w)` | says which world the tape is of (`w.physics.shapes()` at its beginning); which it said; whether a world's shapes begin with those. `Rewind.seek` refuses one that does not fit (`BadSnapshot.OtherShapes`) |

The file, little-endian: `DUNTAPE1`, u32 ticks, u32 edits, or `DUNTAPE2` with 12 bytes of shapes after them for a tape that says its world (`DUNTAPE3` and `4` are the same two for a tape with `hands`, 15 bytes a tick); then 4 bytes a tick, 29 bytes an
edit (tick, kind, handle, four floats as bits). A tape for more than one player is `DUNTAPE5`, or `6` if it says its world: it has u32 seats
more, and of each tick only the seats whose input is another than in the tick before. A tape for one is the bytes it always was. `DUNTAPE7` and `8` are the same two for a tape with `Acts`, for one seat or many: a byte for each tick in which nothing changed, and after a seat's number one byte
that says what did (`src/acts.blood`). A tape has exactly one encoding; anything else is
refused. The layout is at the top of `src/tape.blood`. An edit that wakes is kind 4, added after
the first tapes were recorded, and the two for seats are 5 and 6: a tape without one is the bytes it always was.

A minute of tape, with players who change what they do about once a second and of whom half turn a camera for half of the time:

| Players | File, `Hands` | File, `Acts` | In memory |
|---|---|---|---|
| 1 | 16 KB | 4 KB | 19 KB |
| 8 | 52 KB | 41 KB | 4.6 MB |
| 128 | 753 KB | 612 KB | 77 MB |

A tick in which nobody changed anything is one byte, and none in memory. In a tick in which somebody did, every seat's input is there in full, 168 bytes each, most of them the four points; a match of hours for many would be
written away in pieces, which is not built.

## Snapshot and hash

```blood
let s = sim.Snapshot.new()
w.snapshot(game, mut s)?                             // between ticks; both halves
let h = s.hash()                                     // xxh64 of all its bytes
w.restore(game, s)?                                  // both halves back, or neither
```

| Name | What |
|---|---|
| `World.snapshot(game, mut into)` | packs the tick, the generator, the walkers with their definitions, the waters, the physics world's bytes and the game's bytes. Fails with `Nan { field, index }` |
| `Snapshot.hash()`, `tick()`, `bytes()`, `is_empty()`, `clear()` | |
| `Snapshot.game()` | the game's half of it, as `Game.pack` wrote it |
| `Snapshot.from_bytes(data)` | a snapshot from another process or machine |
| `World.restore(game, s)` | fails with `BadSnapshot` (`.Empty`, `.NotASnapshot`, `.OtherVersion`, `.Broken`, `.GameRefused`, `.OtherShapes`), and then nothing has changed in either half |

**A NaN is refused, never hashed.** Arithmetic makes `ffc00000` on x86-64 and `7fc00000` on arm64.
Every float of ours goes into a snapshot through one function that refuses a NaN by the name of
its field (`walker.mover.vel.y` of walker 1). Of bbox3d's state the snapshot checks thirteen floats
a body (`body.linear_velocity.x` of body 16). Not checked: what bbox3d keeps beyond those
(contacts, joints), and the game's bytes, which `Game.pack` promises are clean.

## Rewind

```blood
let rewind = sim.Rewind.new(60, 32)                  // a snapshot every 60 ticks, the last 32 kept
rewind.note(mut w, game)?                            // once before the first tick
while w.tick < n {
    sim.step(mut w, game, tape.at(w.tick))?
    rewind.note(mut w, game)?                        // after every tick
}
rewind.seek(mut w, game, tape, 245)?                 // both halves as they were after tick 245
```

`seek` goes back to the last snapshot at or before the tick and replays the tape. A tick ahead of
the world is reached by replaying on. A tick older than the oldest snapshot, or past the tape's
end, fails with `OutOfRange { tick }`. Going back forgets the snapshots of later ticks.

What a rewind holds, for a caller that must say it or decide by it:

| Name | What | Example |
|---|---|---|
| `Rewind.every()` | the ticks between two snapshots | `rewind.every()` is `60` |
| `Rewind.ticks()` | the ticks whose snapshots are kept, oldest first. Makes a `Vec`: for a command, not for a tick | `rewind.ticks()` is `[120, 180, 240]` |
| `Rewind.bytes()` | how many bytes all of them take: they lie in blocks of 4 kB, and one that is the same in several is there once (`blocks.blood`) | `rewind.bytes()` |
| `Rewind.has(tick)`, `Rewind.oldest()` | whether a tick's snapshot is kept; the oldest kept, or `None` | `rewind.has(180)` |
| `Rewind.from(tick)` | the tick of the snapshot a seek back to `tick` starts from: the newest kept at or before it, or `None` if that is out of range | `rewind.from(245)` is `Some(240)` |
| `Rewind.hash_of(tick)` | the hash of the snapshot kept for exactly that tick, or `None` | `rewind.hash_of(240)` |

### What it costs to remember

```sh
blood build --release sim.costs.main -o /tmp/costs && /tmp/costs        # or with a word: /tmp/costs ground
```

prints, for seven kinds of world (many still bodies, many triangles in one, many that move, a large half of the game's), what a snapshot costs by its parts, what a game pays that keeps
nothing, and the middle and the longest tick with a snapshot every 60. The hash behind each stands still when something is only made faster. On x86-64 Linux, 30 December 2026: a room 12 µs, a
ground of 320,000 triangles 4 µs, 8,000 still boxes 1.4 ms and 5.5 MB, and no more than that for all that a rewind keeps of them, 1,000 boxes that move 0.45 ms, nothing kept 0 to 0.4 µs (17 with a thousand awake). What a game packs of its own comes on top and is
often the most of it: numbers by the thousand belong into its text as `std.enc.base64_str`, not one by one.

## The headless program and `same.sh`

The program is the package [`headless`](../headless) (`pkg/headless`), apart from `sim` so that
`.Env` and `.Stdio` are its own and not `sim`'s. `headless.main` runs a tape through one of two test
rooms (`--room world`, the default, or `--room level`) and prints `tick hash` every 100 ticks and `final hash`. It takes the tape on standard
input.

```sh
blood build headless.main --release -o pkg/sim/build/headless
pkg/sim/build/headless < pkg/sim/tape/world.tape
pkg/sim/build/headless --room level < pkg/sim/tape/level.tape
pkg/sim/build/headless --help            # anything it does not know prints the usage
```

`pkg/sim/tools/same.sh` builds it, writes `pkg/sim/out/hashes-<host>.txt` and `level-<host>.txt`, checks the machine
against itself (a second run; a run that goes back 650 ticks and replays; the generator's tape;
the budgets of memory; a planted fault that must be caught) and compares with every other
machine's file in `pkg/sim/out`. Its last line is `GREEN: <host>` or `RED: ...`. Commit your file
so the next machine has it. The name is the kind of machine, as `tools/host.sh` says it; `SIM_HOST=name` sets another.

### If two machines differ

`same.sh` names the tick `W` of the first differing hash. On each machine, in `pkg/sim` (for the
second room add `--room level` and take `tape/level.tape`):

```sh
build/headless --every 1 --ticks W < tape/world.tape > build/fine-$(../../tools/host.sh).txt
```

Bring the two files together; `tools/compare.sh A B` names the first tick `T`. Then on each:

```sh
build/headless --dump T < tape/world.tape > build/dump-$(../../tools/host.sh).txt
build/headless --dump-state T < tape/world.tape > build/state-$(../../tools/host.sh).bin
```

`tools/compare.sh` on the two dumps prints the lines that differ: the walker or the body, and the
value as bits. If only the `physics bytes` line differs, the bodies agree and bbox3d's inner state
does not: `cmp -l` on the two `.bin` files gives the byte. If `game bytes` differs, it is the game's
half. If `walker` differs first, it is our own maths. Tried here with the planted fault: tick
4242, `body 16`, x `bfaaee13` against `bfaaee14`.

## `sim.testworld`

Test content, not engine. `build(sleep)` gives the room of `phys.testworld`, one walker that the
tape drives and that watches the ragdoll's head, and the stand-in game. `tape(moving, player,
seed, ticks)` makes the tape that is committed as `tape/world.tape`: 10,000 ticks of held sticks and
jumps, and 20 edits. `steady_with_sleep` and `steady_whole_ticks` run ticks under budgets of
memory; the ceilings are in their `@budget` attributes and nowhere else. `close(game)` gives the
stand-in's state back.

## `sim.testmany`

Test content: a field for up to 132 players, with walls, blocks, a slope and 24 crates; what each player's hands do, made from a seed; and a game half that is a plain
value, so that a match runs on any thread. Its hashes are written in `src/seats_tests.blood`, for 8 and for 128 players, and are the same after going
back 8 ticks at every tick, and among sixteen matches at once on many threads. A machine that computes another world goes red there.

## `sim.testlevel`

Test content too: a second room, with what the first has none of, in one world. A mesh for ground
with a slope to walk, one too steep and a basin; steps; a lift with a walker of other numbers on it;
a beam turned loose on a tick and put back; things thrown in and removed; a box of a new size from
tick 3,000; water that rises and falls in the basin; three depths; two sensors; a walker's speed
changed every 1,500 ticks; a ball cast and a ray in every tick. `tape/level.tape` is its tape: 6,000
ticks, 12 edits, and it says its world.

## Memory in a tick

Counted by `@budget(max_heap_allocs: N)` on each phase, in the two rooms' `steady` functions.

| Phase | `sim.testworld`, sleeping on, ticks 601 to 10,000 | `sim.testlevel` |
|---|---|---|
| input, water, the game's second call, the frame value | 0 | 0 |
| the game's first call | 0 of its own; a push that wakes sleepers asks inside bbox3d | at most 38 in a tick: it makes and removes bodies |
| bbox3d's step | at most 10 in a step | at most 4 |
| the walkers | 0 | 0, on a mesh too since bbox3d 0.2.3 |
| numbers for new shapes (`list_shapes`) | 0 | at most 51, in the tick a new kind of shape is made; 0 in others |

With 128 players (`sim.testmany`) all that is ours asks for none either; bbox3d's step does, whenever more crates touch than ever did.
The first room's whole run asks at most 218 times. With sleeping off its whole tick asks for none
from tick 4,801. A snapshot asks about 30 times, inside bbox3d, between ticks. Why is in
[`phys`](../phys/README.md#memory-in-a-step).

## What it does not do

- A walker in deep water walks on the bottom, slower; it does not swim up. A walker makes no contact event, and nothing
  tells that a lift squeezes one.
- A walker whose `ground_accel` is less than its `friction` never gets to its full speed: the two balance below it.
- Walkers and waters are added and never removed.
- A tape of a host that does not call `Tape.made_for` says no world, and replays in any.
- A refused edit stops the tick part-way: the edits before it in the record have been applied. Try an edit with
  `World.apply_edit` before you write it to a tape.
- `sim` cannot look for a NaN in the game's bytes. It trusts `Game.pack`.
- A `Snapshot` is for one process: on disk it would need the table of shapes beside it (`phys.World.save_whole`).
