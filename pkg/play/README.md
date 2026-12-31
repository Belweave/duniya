# play

The real game half joined to the real world. A session's game half is the hot image of
`game/`; its systems run as the game phase of `sim`'s tick and act on the real physics world
inside `sim.World` through the service `api.World`; both halves are snapshotted, restored
and rewound together; and an edit to the game's sources is live at a tick boundary after
**one blocking call**, `Session.swap`, which is what `duniya swap` calls between two `step`
commands.

It depends on `sim`, `phys`, `api` and `live`. Every public name is below with one example.

## Prove it

```sh
BLOOD_NO_VERDICT_CACHE=1 blood test pkg/api pkg/live pkg/play   # read the counts line
pkg/play/tools/try.sh                # every case end to end, the times, then GREEN or RED
pkg/play/tools/try.sh --plant NAME   # one fault in; exactly the case named for it must be RED
python3 pkg/play/tools/plant.py      # every fault, each caught by its test and its case
```

`try.sh` runs on macOS and Linux, takes under a minute, and prints one
`key: claim: yes` or `: NO   <-- what was found` line per case:

| key | what it holds | its plant |
|---|---|---|
| `plain` | the committed tape run twice (the image built twice, in two folders) gives the same 100 hashes; they are written to `out/hashes-<host>.txt` | `leak` |
| `cross` | this run equals every other machine's committed `out/hashes-*.txt`, line for line | `chance` |
| `constant` | `PUSH` changed, swapped so that tick 2,501 is the first on it: every hash before is the plain run's, every hash from there on differs; rows and the game's own tick kept; the receipt says kept | `carry-always` |
| `definition` | the walker's speed, a number the game hands to the engine, changed by a swap: the host's half is the plain run's before and never from there on; going back to before it brings the old number back, and going back to after it keeps the new one | `pace-dropped` |
| `field` | a field added: carried as text, 96 rows, the host's half the plain run's at every tick | `touched` |
| `trap` | new code that traps only in the world as it stands at tick 2,500 is refused by its rehearsal; the host runs on. The same of code that traps in the second call | `fresh-world`, `rehearsed-half` |
| `stale` | a body gone is answered by a value that says so; a stop code ends the step with `GameStopped` and that code | `gone-as-origin` |
| `rewind` | what holds when going back across a swap (see "Rewind") | `half-back` |
| `kept` | an image opened again by its id gives the same hashes as when it was built | `kept-elsewhere` |
| `budget` | 1,000 steady ticks of the game phase under a budget of no memory | `names-copied` |
| `time` | five edits, from the call to the receipt: median and worst, load average beside it; under 1,000 ms on the M3 | `clock-early` |
| `quiet` | nothing left running; the scratch outside the checkout and removed | `scratch-left` |

The hash file's lines are `tick whole host game`: the hash of the snapshot of both halves
(`sim`'s own hash of its bytes, the game's half among them), of the host's half alone, and
the image's own hash of its state. The header names the tape and the id of the first image.

## What a host writes

```blood
// main: provide { std.Unsafe } { provide { std.sys.Host, live.Loader, api.Ask, play.Line } { ... } }
let built = sim.testworld.build(true)?            // or the world the daemon holds
let w = built.world
if live.asked(args) is .Some(a) { return play.rehearse(a, move w, built.moving) }   // see "The rehearsal"

let s = play.start(play.Setup {
    sources: live.Sources { api: "pkg/api/src", game: "game/src", scratch, toolchain: "0.0.28", kept },
    rehearser: [std.sys.Process.self_path()?],
    bodies: built.moving.clone(),                 // what the game may name, in this order
}) { => std.sys.Clock.now() }?

// `step` command
s.step(mut w, tape.at(w.tick))?                   // input, the image's systems, physics, its systems after it, the frame

// `swap` command, between two steps
let r = s.swap(mut w) { => std.sys.Clock.now() }
say(r.line())                                     // how=kept | carried rows=N | refused stage=... why=...
record(w.tick + 1, s.id())                        // the tape: this image runs from the next tick
```

## Why the tick is `Session.step`, not `sim.step` with a `sim.Game`

The plain way would be a `sim.Game` whose `phase` runs the image. Blood 0.0.24 does not allow
one, three times over:

1. A `sim.Game` holds stored functions (`fn(u64, mut World) -> u32`). A stored function has
   no `needs` row, and a call across the line needs `std.Unsafe`, which a plain function
   may not open: *"cannot provide `std.Unsafe` outside `std` and the compiler without
   holding `needs { std.Unsafe }` ... only the program's `main`, a test, or an `@export` or
   `@c_fn` function without `needs` can open `std.Unsafe` on its own"*.
2. An exported function may open it, but cannot be the phase: *"parameter 2 (mut) does not
   cross to C: a record crosses only when flat"* (a `mut World`), and *"a `@c_fn` or
   `@export` function ... can't be a `fn(...)` value"*.
3. A function value cannot wait in a box for the phase to find: *"rejected type_argument:
   field `phase`: a closure"*.

So `play` gives `sim` the image's phase, pack and restore as closures, through the forms
`sim` has for that: `sim.step_in_two`, `World.snapshot_with`, `World.restore_with`,
`Rewind.note_with`, `Rewind.seek_with`. `Session.step` is one call to `sim.step_in_two`, and
`sim` stays the one place that knows the order of a tick (a test holds a session's ticks
equal to `sim.step`'s, hash for hash). A closure cannot fail through the function it is
written in, so the session packs the game's half before a call that needs it and hands the
bytes in. No `sim.Game` is made anywhere in `play`.

For the same reason the world reaches the image by a number, not an address: for the length
of each of the game's two calls the real `sim.World` is swapped into a `std.hot` box (the stage) that the
C function of `api.World` opens, and swapped back before the phase returns. Between phases
the box holds a spare, empty world, where no body of the game's is known. Opening the box
costs 11 ns a call (it is leased with a key made once; with `std.hot.try_with_box`, which
makes the key every time, it was 141 ns),
and a whole call from the game 67 ns on the M3.

## Those who walk by themselves

`minds.blood` serves `api.World.go`, `lend`, `page` and `footing`: the legs of everybody in a level but the player. What they see, hear and want is the game's own code ([`kit`](../kit/README.md)). The stage holds
a mesh of the level's ground (`Setup.ground`, baked in `start_on`: with the rest of the start 31 ms for a yard of 20 by 20 m on a busy Apple M4), the doors in it, and room to go in; it holds nothing that a tick
leaves behind. What somebody remembers of their way is lent by the game, six pages of fourteen words, gone with, and taken back.

- **What there is, is looked at once in each call of a tick**: where every crate, gate and lift stands, what the game has made, and who is there. The mesh is told (`nav.Moment.is`), and cuts anew what changed.
- **A door is shut while its leaf stands in the doorway**: that is asked of the leaf's body, not of the game. An open leaf stands somewhere too, and is gone round.
- **What moves is ground where it rests** (`Ground.carriers`), when it is there to 5 cm and 2 degrees; what floats to 20 cm and 8.
- A memory of another form (`mind.LEGS_FORM`) is one who begins anew where they stand.
- A rehearsal has the same ground: `rehearse_on`.

## Names

### Starting and ending (`session.blood`)

| name | what it is | example |
|---|---|---|
| `Setup { sources, rehearser, rehearse_ticks = 30, seed = 1, bodies = [], ground, files = "" }` | what a game half is made from. `ground` is for a level where somebody walks by themselves; `files` is the folder of the game's own files, which `play` never reads. `sources.kept` must name a folder. `rehearse_ticks: 0` switches the rehearsal off | above |
| `start(setup, clock) -> Session` fails `live.Failed` | builds the image (or finds it kept) and starts a fresh game on it; waits for the compiler | `play.start(setup) { => std.sys.Clock.now() }?` |
| `start_kept(setup, id) -> Session` fails `live.Failed` | the same on the kept image `id`; nothing is built, no sources needed | `play.start_kept(setup, "92f6f840903a5e70")?` |
| `start_on(setup, move image) -> Session` fails `live.Failed` | on an image already open (`live.open(path)`, or a test's door) | `play.start_on(setup, live.open(path)?)?` |
| `Session { live, plan }` | `live` is `live.Live` (image, state box, generation, `hash()`, `rows()`, `text()`); `plan.sources.game` and `.api` may be pointed at other folders before a swap | `s.plan.sources.game = edited` |
| `Session.id() -> str` | the id of the image that runs now: 16 hex digits, a hash of the sources it was assembled from, the same on every machine. `""` for an image that is no kept file | `tape_note(w.tick + 1, s.id())` |
| `Session.close()` | gives the game's state and the session's boxes back | `s.close()` |

### The tick

| name | what it is | example |
|---|---|---|
| `Session.step(mut w, record)` fails `phys.Refusal`, `core.Stale`, `sim.GameStopped` | one tick of both halves. A game that answers a stop code ends it with `sim.GameStopped { tick, code }` | `s.step(mut w, tape.at(w.tick))?` |
| `tick(mut w, record, game: (sim.When, mut sim.World) -> u32)` | `sim.step` with the game's two calls as a closure | `play.tick(mut w, rec) { when, mut world => s.phase(when, mut world) }?` |
| `Session.phase(when, mut w) -> u32` | one of the two calls alone: `api.GO` or the code that stopped it | `let code = s.phase(.Before, mut w)` |
| `steady(s, mut w, tape, to)` | ticks up to `to` with each of the game's calls under `@budget(max_heap_allocs: 0)`; an allocation ends the program there (exit 101) | `play.steady(s, mut w, tape, 3600)?` |
| `Session.ask(mut w, name, arg) -> Option<u64>` | calls an entry of the image by name with the world on the stage; `.None` if the image has none | `s.ask(mut w, "bench.calls", 1000)` |
| `Session.served_alone(mut w, n)`, `Session.box_alone(n)` | for a host that measures: `n` reads of a position served on the host's side with no line crossed, and `n` openings of the stage's box alone | `room bench=200000` times them |
| `STOP_NO_STAGE` | the host's own stop code beside `api.STOP_NOT_RUN` and `api.STOP_BAD_CODE`; a game's codes are 1 to `api.STOP_HOST - 1` | `if code == play.STOP_NO_STAGE { ... }` |

### Again, and elsewhere (`again.blood`, `places.blood`)

What a game asks for by `api.World.keep` and `api.World.place` is done with both halves at the end of the tick that asked, inside `Session.step`. The image is asked `api.GAME_AGAIN` what it brings along, and told `api.GAME_ARRIVES`
when it has come to another place.

| name | what it is | example |
|---|---|---|
| `Setup.place`, `Setup.places` | the name of the world's own place, and of the others with the bodies the game may name there | `play.Setup { place: "harbour", places: [play.PlaceOf { name: "island", bodies }] }` |
| `Session.missed() -> Option<(str, u32)>` | what could not be done in the last tick, by its name and an `api` number: no such point, no room, no such way in | `s.missed()` |
| `host_half(mut w)`, `take_half(mut w, data)` | the host's half for a rehearsal, with the shapes of every place, the points, and what was left | `play.take_half(mut w, half)?` |

### What the game did (`tally.blood`)

| name | what it is | example |
|---|---|---|
| `Session.forget()` | counts from nothing again; between two ticks | `s.forget()` |
| `Session.told() -> Told` | since then: every system by name, its total, and a row for each thing it did something to, in the order they were first touched | `s.told().rows[0].did(.Push)` |
| `Tallied.did(act)`, `.count()`, `.impulse`, `.net` | how often one act was done, how often any; the lengths of the pushes added up, and the pushes as one | `t.net[1]` |

`Tallied.sort` is `Body`, `Walker` or `Water`, or for a body the game made its shape, so that it can be named when it is gone.
`Tallied.refused`, in a total, is how many bodies the system asked for and was refused.

A report and no state: in no snapshot and no hash. Only what was done counts: not a question, not a refused
call, not a push on a body that does not give way, and not what `Session.ask` caused between two ticks. There are 1,024
rows; past them the totals still hold and `rowless` counts what has no row. No memory is asked for in a tick.

`Session.step` carries no budget on purpose: bbox3d asks for memory when a push wakes a
sleeping island ([`phys`](../phys/README.md#memory-in-a-step)), and that must not end a host.

### The swap (`swap.blood`)

| name | what it is | example |
|---|---|---|
| `Session.swap(mut w, clock) -> live.Receipt` | THE call. Between two ticks: assembles the sources, builds them (unless these very sources were built before), rehearses the new image in a second process on a copy of both halves as they are now, and takes it. Returns when all of that is done. Never fails: a refusal is a receipt, and nothing changed | `let r = s.swap(mut w) { => std.sys.Clock.now() }` |
| `Session.take_kept(id, clock) -> live.Receipt` | takes the kept image `id` at this tick boundary, with no build and no rehearsal: for repeating a session whose tape says which image ran from which tick | `s.take_kept("7f7bfcb2b7f44d7e") { => now() }` |
| `rehearse(a, move w, bodies) -> u8` | the second process of a swap: makes `w` the copy of the host's half it was sent, starts the new image on the copy of the game's half, runs `a.ticks` whole ticks, answers the exit code | `if live.asked(args) is .Some(a) { return play.rehearse(a, move w, bodies) }` |

The receipt (`live.Receipt`): `outcome` is `.Kept` (the state stayed in its box),
`.Carried { rows }` (its type changed; carried as text, every row counted) or
`.Refused { stage, why }` (the old image and both halves are as they were).
`times.build`, `times.rehearsal`, `times.carry` as `live` measures them; `times.stall` is
the load and the take alone; `times.edit_to_live` is the whole call. `line()` gives one line
of `key=value` words. Time comes in as the caller's clock, a closure that answers
nanoseconds; nothing in `play` reads another.

Hard to misuse: it takes the world it must copy, so it cannot rehearse on a stale one; it
is one call, so there is no state between "built" and "taken" for a caller to forget; and a
swap with unchanged sources is harmless (the kept image is taken again, `how=kept`, the
generation goes up by one).

The non-blocking path for a paced loop is `live.Reload` as before (`edited`, `poll`,
`ready`, `swap`), with `play.host_half(mut w)` as the host's half for `poll` and
`Session.live` as its `Live`. It is not proved here.

### Both halves together

| name | what it is | example |
|---|---|---|
| `Session.snapshot(mut w, mut into)` | both halves between two ticks into a `sim.Snapshot`; `into.hash()` is the hash of the tick | `s.snapshot(mut w, mut snap)?` |
| `Session.restore(mut w, snap)` fails `sim.BadSnapshot` | makes both halves the snapshot's, or fails with neither changed | `s.restore(mut w, snap)?` |
| `host_half(mut w) -> Vec<u8>` | the host's half alone as a snapshot's bytes (what a rehearsal is sent) | `let bytes = play.host_half(mut w)?` |
| `host_hash(mut w) -> u64` | its hash: equal before and after a swap that left the host's half alone | `play.host_hash(mut w)?` |
| `Rewind.new(every, keep)` | `sim.Rewind` for a session: a snapshot of both halves every `every` ticks, the last `keep` kept | `let rw = play.Rewind.new(60, 32)` |
| `Rewind.note(s, mut w)` | call once before the first tick and after every tick | `rw.note(s, mut w)?` |
| `Rewind.seek(s, mut w, tape, tick)` | both halves as they were after `tick`: the last snapshot at or before it, then the tape replayed from there by the image that runs now | `rw.seek(s, mut w, tape, 400)?` |
| `Rewind.from(tick) -> Option<u64>` | the tick of the snapshot a seek to `tick` starts from | `rw.from(430) == .Some(400)` |
| `Rewind.has(tick)`, `Rewind.oldest()` | as `sim.Rewind`'s | `rw.has(400)` |

### The service's host side (`stage.blood`)

| name | what it is | example |
|---|---|---|
| `number_of(body) -> u64` | the number a game holds for a `phys.Body`: index and generation in one word; 0 names none | `play.number_of(built.moving[0])` |
| `body_of(number) -> phys.Body` | the other way; the body may be stale | `w.physics.position(play.body_of(n))` |
| `offer() -> api.Offer` | what a host of `play` offers every image: `api.World` | `live.start(image, seed, play.offer(), hands)` |
| `Line` | the extern service a `main` provides so that `play` can hand out its C function's address | `provide { ..., play.Line } { ... }` |
| `world_served(ctx, op, mut words) -> u32` | that C function (`play_world`): `api.World` served from the stage whose box is `ctx`. Not for calling | |

What a game gets is all of `api.World` (`pkg/api/README.md` lists it): bodies to read, push, take hold
of, carry and let go; events of the tick, in the second call; how each walker walks and what water
does to it; the water's fluid and level. A number that names no body, walker or water, a body that is
gone, a float that is not finite: the answer says so (`known: false`, or `false`), nothing is
changed, and nothing traps. What a game sets lies in the world's state, so a snapshot has it.

### The test host (`room.blood`)

`play.room.main` is the program `try.sh` runs, and the program its own rehearsals run. Its
words are listed at the top of the file (`api= game= scratch= kept= toolchain= tape= ticks=
every= image= swap=K:GAME take=K:ID remove=K:PLACE rewind=AT:TO[:ID] budget=FROM rehearse=N
bench=N seed=N`). "At tick K" always means: so that tick K is the first one changed.

## Rewind, precisely

- **One image**: back to a tick and forward again gives the same hashes.
- **Across a swap**, `seek` replays with the image that runs *now*: going back from 900 to
  400 after a swap at 601 gives the run of the new image from tick 401, not the run that
  was. More exactly it is the new image from the tick after the snapshot `Rewind.from(400)`
  names, so seek to a tick that has a snapshot when this matters.
- **To repeat what was**, take the older image by its id before the seek
  (`s.take_kept(older)`), seek, and take the newer one again at its tick. Then the hashes
  are the ones of the first time. That is what the id on the tape is for.
- **A snapshot packed by an older image is read by the newer one** as a carry-over is: by
  field name, mended (`api.Half.mend`), every row counted. After a field was added, the
  older snapshot is read, with 96 rows and the same world. It is refused, with neither half
  changed, only if the rows do not come out (`sim.BadSnapshot.GameRefused`).

## Kept images

Every image is built into the folder `Sources.kept` as `<id>.dylib` or `<id>.so`, where the
id is a hash of everything the image is assembled from: the manifest (which pins the
compiler), the entry, and every source file by name and bytes. The same sources in another
folder, or on another machine, have the same id; the *file* is the machine's own. Sources
that were built before are not built again. An image that was refused stays kept: it is the
image of those sources.

## What it may reach, and why

`caps: [.Scheduler, .Fs, .Process, .Clock, .Stdio, .Env]`, `ffi` symbols `@indirect`,
`play_*`; `api` and `live` with `allow_ffi: true`.

| | reason |
|---|---|
| `.Fs`, `.Process` | `live`'s: assemble and build an image, write the copy of the state, run the rehearsal |
| `.Clock` | only `play.room.main` reads the clock. The library takes the caller's clock as a closure |
| `.Stdio`, `.Env` | the room host prints its run and reads its words; a rehearsal says its verdict |
| `.Scheduler` | `phys` and `sim` ask for it |
| `@indirect`, `play_*` | the door called by its address; the C function `play_world` and the tests' door |

## What is weak

- **A rehearsal is 30 ticks.** New code that traps later, or on a state those ticks never reach, ends the host.
- **`Rewind.seek` replays with the image that runs now.** Nothing in `Rewind` knows which image ran when: that is the tape's
  to say, and `pkg/daemon` does it.
- **An id names sources, not a file.** The kept file is this machine's. To repeat a session on another machine the images
  must be built there from the same sources; the ids then match. The id covers the manifest's compiler pin, not the
  compiler's own build.
- **Floats as text.** The game's half is hashed as JSON text. An M3 and a Haswell write the same text for the 10,000 ticks
  of the tape. That is a run, not a proof for every float.
- **An image is never unloaded**: every swap leaves the one before mapped.
- **A match of many players** ([`net`](../net/README.md)) with an image as the game half was tried for two players and 120 ticks, going back all the while
  (`src/net_tests.blood` shows the closure). An image packs itself as text at every tick there; what that costs is not measured.
- **A session stays on the thread that made it.** Its state and its stage lie in `std.hot` boxes, which belong to one thread. Many sessions can run
  in one process, each on a thread of its own; that was not tried with images. A `sim.World` alone may go to any thread.
- Not tried: a snapshot packed by a *newer* image and read by an *older* one; `live.Reload`, the paced path, with `play`.

## What it costs

Blood 0.0.25, from `try.sh`, medians; neither machine was quiet.

| | MacBook Air M3 | Haswell i7-4700MQ, Linux |
|---|---|---|
| from the call of `swap` to its receipt | 494 ms (worst 606) | 727 ms (worst 864) |
| a tick of 96 movers on 51 bodies, both halves | 68 µs | 139 µs |
| one read of a body's position from the game | 66 ns | 189 ns |

The compiler is 80 to 90 % of a swap. Counting what each system did (`told`) costs about 13 ns a push.
A ball or a capsule made by the game asks for no memory once the lists have grown; a box asks ten times
([bbox3d#8](https://github.com/Joseluk/bbox3d/issues/8)), and every new size of box stays in the shape table until the next `load`.
