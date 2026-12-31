# 12 — Simulation, tasks and scripts

## 1. The tick

- Fixed at 60 Hz. The display rate does not change it; presentation interpolates.
- Input is sampled once per tick and written to the **tape**. The simulation reads only the tape.
  As built the tape also holds what commands change (`move`, `push`): an edit is done to the
  world at once and written into the tape with the next tick, and a replay applies it at the
  start of that tick. A recording and its replay give the same hash.
- **A record has the game's own words** (D-182): a bit for each button and a number for each axis that the game named, where the seat looks, a letter, when a press came, and pointers with their rays. The simulation reads none of it: who is moved by it is the game's to say.
- **A tick knows a list of players** (D-163). A world is made with so many seats, 1 or 128; a record has an input for each, and the seats are
  steered in their order. People join and drop out by a record on the tape. A walker in no seat is moved by the game. A world
  in which nobody sits but in the first seat has the tape, the snapshot and the hashes it had when a tick knew one player.
- No clock, no random source, no file and no thread identity is visible inside the simulation.
  Time is the tick number. Chance is a seeded generator stored in the world.
- Work spread over several ticks is spread by **count per tick**, never by a time budget, or two
  machines diverge.
- Ties have a total order: lowest entity id, then lowest clip and frame index.
- Buffered inputs and cancel windows are counted in ticks.

### Players over a line (D-163)

**Built**: [`pkg/net`](../../pkg/net/README.md), a session for 2 to 8 players, with no transport under it.

- Only inputs travel, several ticks in each message, and again until the other says it has them. So a lost message does no harm.
- Each player steps their own world at once and **guesses** what has not come: the last input held. When the real one is another, the world goes back to
  that tick and plays again. The state after a tick for which every input has come is the same on every machine, whatever the line did.
- **Such a tick is final; what is after it is shown and not decided.** A sound that would be odd to take back, and a score, wait for it.
- The hashes of final ticks are compared, and the first that differs is named. That is how a fault in determinism is found in the field.
- **128 players want something else**: a server that decides, sends each player what is near, and lets a player's machine guess only their own walker. Guessing for
  everybody means playing everybody again on every machine. Not built. The seats, the tape, the snapshot and the message of inputs serve both.

### What determinism buys

| Use | How |
|---|---|
| A test | A pack, a tape, a named moment, an assertion. |
| A bug report | A tape. It reproduces on any supported machine. |
| Rewind | Snapshots every N ticks plus replay to the tick wanted. |
| A fair measurement | The same tape, old build and new build, interleaved. |
| A bot's claim | The tape it produced is the evidence. |
| Tuning | Change a definition, hot swap, replay the last ten seconds from the tape. |

### What it costs

Floating-point results must agree across Apple silicon and x86-64. One 10,000-tick tape with bbox3d, a
mover and our own maths was run on a Haswell, an M3 and an M4, on one thread and on the pool: all 100
hashes agree (December 2026). What that rests on, and the rules it leaves:

- **Blood does not fuse.** `a*b + c` is two roundings on both chips. Only `std.f32.fma` fuses, and
  it is one rounding everywhere. There is no compiler flag to get wrong.
- **`sqrt` is an instruction; `sin`, `cos` and `atan2` are Blood's own code** and gave the same
  bits on all three chips. Simulation code reaches them through one module, `core.maths`, and
  never through bbox3d's `cos_sin` or `atan2`, whose results differ from `std`'s.
- **A NaN never reaches hashed state.** Arithmetic makes `ffc00000` on x86-64 and `7fc00000` on
  arm64. `sim` checks every float it snapshots and refuses a NaN by the name of its field.
- **Thread count is not state.** One thread and the pool agree. bbox3d keeps a world with fewer
  than 256 awake bodies on the calling thread, where it is also faster (30 µs against 70 µs a
  tick on the M3), so physics is stepped on one thread (D-179). For long above that line the pool
  buys nothing: with 313 awake bodies four threads take as long as one (201 µs against 196 µs
  at the median), small worlds made to use the pool take four to eight times as long, and on
  the pool bbox3d's step allocates on every tick (an Apple M4 under load). At 60 ticks a second it begins to pay at about
  1,500 awake boxes: 1.1 ms on one thread, 0.8 on three (an Apple M4, December 2026).
- Every system in the simulation is written against the tape, not the world outside.

Shown on seven tapes of 10,000 ticks with the same hashes on a Haswell, an M3 and an M4: a triangle-mesh
level, a kinematic lift, bodies made, thrown, removed and turned dynamic mid-run, buoyancy, 313 to 509
awake bodies, and `load_state` across all of it (two rewinds a case). The gate holds `sim`'s own tapes, one
with a rewind and one with sensors, contact events, a mesh, water and thrown bodies
(`pkg/sim/tape/level.tape`), against the recorded hashes of both kinds of machine. A platform that turns
passes its test and is on no tape. Not shown: a height field, a compound. Each joins the tape when the
engine first uses it.

The fallback, if a later case breaks identity: identity per build and platform, with tapes
re-recorded per platform. Tests and rewind survive that; shared bug tapes do not.

## 2. Snapshots, rewind, saves (D-114)

A **snapshot** is the packed state of every part table, the physics world (bbox3d's own snapshot),
the script instances, the task graph, the generator state and the tick number. Parts pack through
`bind.Pack`, generated by the part derive.

- Rewind keeps a ring of snapshots in memory. One is 1.27 MB and takes 0.30 ms for a world with a mesh
  level and 350 awake bodies, so a ring of 32 is 40 MB (an Apple M4). bbox3d
  writes a mesh level's whole mesh again in every snapshot to find its number (262 KB; 66 µs
  against 7 µs without a mesh).
- As built in `play` the game's half of a snapshot is its row count and its
  state as JSON text, read back by field name as a carry-over is, not `bind.Pack` bytes. So a
  snapshot an older image packed is read by a newer one. Floats cross as text: the M3 and the
  Haswell write the same text over the tape's 10,000 ticks, which is a run and not a proof for
  every float.
- **Settings** are a part of the game's state that the game names (`kit.settings`), and are no part of a play (D-202). The host keeps them as text and brings them in the record of the first tick, as
  edits (kind 8: a byte that says what it is, and 20 bytes; as many as it takes). They are taken before the game's first system runs, by field name, and one that does not fit costs no other. A point,
  a start and a place leave them as they are. That a player puts the game away is an edit too (kind 9). A tape made before has neither and keeps its bytes and its hash.
- A **save** is durable and small: the current task, the declared persistent variables, and the
  player's inventory and position. The world is rebuilt by entering the task. This is what the public
  record suggests Naughty Dog does ("task = check point"; Gregory 2014). Not built.
- A full snapshot can also be written to disk, for bug reports and for `sim --from`.

## 3. Events

The design has two paths, both typed. As built there is one: what physics did in a tick (bodies that met,
walkers that landed) is there as events in the image's second call of the same tick (section 6).

- **Deferred** (the default): an event is queued and delivered at the script phase of the next
  tick. Senders may be on any thread. This is what let Santa Monica move trigger volumes off the
  main thread and reload scripts safely (Sternklar 2023).
- **Immediate**: delivered inside the same tick, in phase order. For animation-timed gameplay
  (a hit frame spawning a projectile), where a tick's delay is visible. Santa Monica's deferral
  hurt combat for exactly this reason. An immediate handler's reach is stated in its type.

**Noises** are said by the game in its second call of a tick (`api.World.noise`: where, how far it reaches, whose, and whether it is over at once) for whoever thinks after it in that
call. `pkg/kit` makes them of steps, splashes, landings and things that fall. They are no events and no state: what somebody heard is, and that is the mind's (D-170).

Subscriptions carry **filters** that the engine evaluates before calling gameplay code: "only when
the entity is the player", "only when the region is this one". The rule from Santa Monica: when a
query for some state is added, add an event for that state changing.

## 4. Tasks

Not built. The **task graph** is the master flow of the game. A task is a stretch of play with an objective.

- Entering a task spawns what it needs and starts its script.
- A task boundary is a checkpoint and a moment.
- Tasks, with regions, edit the streamer's wanted set (chapter 14).
- The graph is a definition in Blood. `check` proves every task is reachable and every task can end.

## 5. Scripts (D-103)

### Shape

Taken from Naughty Dog's state scripts (Gregory 2009):

- A **script** has typed variables and **states**.
- A state has **blocks**: `on_enter`, `on_update`, `on_event(E)`, `on_exit`.
- A block has one or more **tracks** that run side by side.
- A track is a sequence of **steps**.
- Tracks coordinate with **signals**. `go(state)` ends the state's running blocks and enters another.
- A script attaches to an entity, a region or a task, or stands alone as a director.

### Runtime

Taken from Santa Monica's rules (Sternklar 2023), and forced by Blood having no native coroutines:

- A **step runs to completion**. It returns `Done`, `Go(state)`, or a **wait**.
- A wait is a value: `Ticks(n)`, `Signal(s)`, `Event(E, filter)`, `AnimDone(h)`, `Arrived(e, place)`,
  `All([..])`, `Any([..])`.
- The engine owns waits. A track sleeps until the events that answer its wait arrive.
- A **script instance is plain data**: script id, state, per-track step index, pending wait, and
  the variables. It packs like any part.
- Memory is static: all variables are allocated when the instance spawns.

So the bus crash from Gregory's talk becomes one track per actor, each
`[move_to(mark), play(anim), signal(done)]`, and one track
`[wait All([done_bus, done_player, done_npc]), go("aftermath")]`.

### What being data buys

| Property | Because |
|---|---|
| Survives hot swap | The world holds no function: each image registers one function per script by name. An edited script follows the reload rule below and the receipt says what it did. |
| Saves and rewinds mid-scene | The instance is in the snapshot like everything else. |
| Can be inspected | `show` prints each track's step and what it waits for. |
| Can be model-checked | States, signals and waits are finite. `check` finds a `wait Signal(s)` that nothing sends, a state with no exit, a task that cannot end. |
| Cannot crash the game by a stale handle | Steps receive handles; a dead handle is a typed failure, logged and shown. |

Naughty Dog's listed pains were events arriving early or late, targets not yet spawned, and
designers able to stop progression. Santa Monica found that fixing crashes left logic errors
untouched. The model checker and the task-graph proof are aimed at exactly those.

### How a script is written

**A declared table, typed by the script's own enums, with one action function per script.** The
author writes four enums (states, signals, variables, actions), one value that is the script, and
one function that matches on the action. Waits, `go`, signals and branches are data in the table;
Blood code appears only in actions, which cannot wait, raise or go.

```blood
.{ name: .Locked, on: [
    .Enter([[.Wait(.Signal(.Unlock)), .Do(.Click), .Go(.Closed)]]),
    .Event(.Use, .Owner, [[.Do(.Rattle), .If(.Tries, .Ge, 3, .Jammed)]]),
] },
// and in the script's one function:   .Click => c.cmd(.Sound, 1),
```

Why this one (three forms were tried side by side, December 2026):

- **Every wait and every exit is visible.** The static pass and the reload rule read them from
  the table. In the builder form they sat inside function bodies: the pass could not find a
  planted hang, and an edited wait went unnoticed on reload.
- **Blood checks the names.** A misspelt state, signal, variable or action is a compile error at
  that line, and an action with no arm in the function is refused.
- **A derive over a function body cannot be written in Blood 0.0.24.** A derive on a function is
  given the signature and the doc comment, never the body. If Blood ever passes the body, the
  straight-line form can be added on top of the same table.
- **An agent new to it could write one.** Given one guide page and nothing else, with no tools, an agent
  wrote a five-state script with a timeout and three tests; it compiled unchanged and all three passed,
  with the ticks it had worked out from the page.

**Built once and removed** on 30 December 2026, for no game used it: the package `script` is whole at the tag `before-the-clean-2026-12-30`.
A game's scripts are one constant, `BOOK`, and a table with a fault in it does not compile: a wait for a signal nobody raises or an event the
script does not say it hears, a state with no way out, a track that never ends. A script has a `limit` in ticks and is stopped at it, for an event
can still fail to come. The compiler names the constant only (`assertion_failed`); `script.faults` in a test says which state, track and step.

Not built: typed variables (all are `i64`), typed handles and the dead-handle failure, events
with a payload a handler can read, and anything that checks an `Enter` block is safe to run twice.

### Who has control, and a scene with no cut (D-124)

**Built** (D-156): [`pkg/scene`](../../pkg/scene/README.md) and the hand-over in [`pkg/camera`](../../pkg/camera/README.md); scenes are
`kit.Scene` in a game's own code. It is a package of its own because a script that opens a door knows nothing of cameras.

- **Two numbers from 0 to 1**: who has the picture, and who has the figure. A script takes each over so many ticks and gives each back. They and the
  scene's camera are plain data in the simulation, in the snapshot and in the hash.
- **The figure is moved by the walker's own law.** A scene gives a wish, as a stick does, and the number mixes it with the player's. So the body
  cannot jump, it is stopped by what stops the player, and a stick held over counts as far as the number says.
- **The picture is made by the host**, between the player's camera and the scene's, and nothing of it goes back into the simulation. Both ends are
  exact. The eye goes round what is looked at, the way round is chosen once for each hand-over, and the look stick counts less as the picture goes.
- **Skipping is time that nobody sees.** The button marks a wish; the ticks that are left are made at once and not shown, until the figure is given
  back; then the picture is the player's own. That is the one cut, and it was asked for. The world after it is that of whoever watches, hash for
  hash, because the same ticks made it. A second list of "what the scene leaves behind" would be a second truth, and it would drift.
- **A shot with a body to it is more of the same** (D-175): the state says which shot has the picture and for how many ticks, and the host works out where its camera
  is ([`pkg/stage`](../../pkg/stage/README.md), `shots.blood`). The camera's place is in no hash, for nothing is decided by it.
- **A script that ends or is stopped gives back what it took**, so no fault in a scene can keep the controls.

What it costs: the ticks of a skip fall into one picture. 569 of them took 82 to 132 ms on a MacBook Air M3 and 611 to 755 ms on a Core i7 laptop
of 2013, both busy with other work (December 2026). A scene of many minutes cannot be skipped so: a long scene needs points to skip to, each with a state that is checked.

### What an edit does to a running script

A swap happens between ticks, so a track always stands between two steps. Steps are compared by
their text with names.

| The edit | What happens to an instance |
|---|---|
| None, or inside an action's body | Carries on untouched. This is the common case. |
| Ahead of where a track stands | Picked up when the track gets there. |
| At the wait a track sleeps on | The track takes that step afresh, if the old step was a plain wait that had not yet consumed an event. Only the time waited is lost. |
| Among steps a track has already run | The instance's current state restarts at the next tick, variables kept. |
| A handler that has run out | Never forces a restart. |
| Variables | Matched by name: kept, added at their first value, or dropped. |
| The state is gone | The script starts over. |
| The script is gone | The instance stops. |

The receipt names every instance that did anything but carry on, with the reason. The rule is a
pure function; in the trial it had 14 tests, 8 planted faults, and five cases across a real swap on Linux.

### What a script may command (D-141)

*Not built, and nothing here has run.*

- **What a script may command** is written once, as services in `api` (D-126): `Camera` (push or
  pop a rig, set authority per channel), `Shake`, `Water` (a volume's level), `Light` (a level, a
  region's wetness), `Music` (enter a state over n ticks), `Sound` (a line, a logical sound),
  `Sequence` (play, skip), `Spawn`, `Body` (turn dynamic, push). An action reaches the world
  through these and nothing else, so whatever a script can command a test can command.
- **`SoundDone`** joins the event kinds beside `AnimDone` and `Arrived`: a spoken line has ended.
  Its length in ticks is cooked from the file, so it is on the tape and the same with sound off.
- **Tunables.** A number in a script's table may be a named placement value instead of a literal:
  `.Wait(.Ticks(.Tune(.SurgeLead)))`. The value lives under `world/` and changes by `set`, as a
  revision, with no build. The reload rule treats a changed value as an edit at that step. Timing
  is then tuned without the compiler; a swap stays for changes of shape.
- **Checking between scripts.** The trial's `check` had four rules within one script. For a task whose scripts
  wait on each other's signals it also walks their joint states: every `Wait(.Signal)` has a
  sender that can be reached; no reachable joint state has every track waiting on a signal; the
  task can end. An event from the world (`Arrived`, `AnimDone`, a region entered) is taken as
  "may come". The states are finite, so this is a search, bounded to one task's scripts. Blood's
  `verify` package ("property tests, model checking and simulation", 0.0.24) may carry it. Untried.

The sources: Gregory, "State-Based Scripting in Uncharted 2: Among Thieves", GDC 2009, and "Dogged
Determination", 2014; Sternklar, "'God of War Ragnarök's' Visual Scripting Solution", GDC 2023.

## 6. The phase order, with reasons

| Phase | Does | Why here |
|---|---|---|
| input | Reads the tape; quantises aim | Everything after sees one input |
| scripts | Delivers events, advances tracks | Scripts command; later phases carry out |
| ai-decide | Skills choose behaviours; selectors score posts | Reads last tick's perception |
| motion-select | Motion Models advance; matching picks clips; root motion is proposed | Before physics, so the mover has a target |
| physics | bbox3d steps; movers, rays and casts resolve | |
| animation-pose | Simulation-relevant joints only (weapon, hands for attachment) | Needs final positions |
| attach | Things carried or parented follow | Naughty Dog's parents-before-children rule |
| perception | Vision, hearing, knowledge sharing | Sees where things ended up |
| logical-sound | Sound events for AI and for presentation | |
| snapshot | Writes the frame value | |

Ray and path queries asked in one phase are answered at a fixed later phase regardless of thread
timing.

**As built in `sim`.** In order: input; the game image's
first call, where scripts, ai-decide and motion-select have their place; physics, which is water, then bbox3d, then the walkers;
the image's second call, which finds what happened as events in one fixed order (D-145); the frame value. What the second
call does to a body is carried out in the next tick.

- bbox3d steps before the walkers move (D-133).
- The four phases after physics are not written. They are gameplay, and go into
  the second call.

### What moving water, throws and sound add to the phases

*The physics row is built (section 8). The others are not, and are unmeasured.*

Every ray below is cast by count per tick, round-robin, never by time (section 1).

| Phase | Added |
|---|---|
| scripts | Sets water levels, light levels, music states; raises shake events; turns bodies dynamic |
| motion-select | Reads each walker's depth state; a scrubbed action pack reads its input channel |
| physics | Kinematic bodies move along their paths first; a mover is carried by its ground, then advanced; buoyancy is applied to bodies in a volume; each walker's depth is taken |
| perception | One ray per unshadowed spot for its reach; the rays of a throw's arc |
| logical-sound | Occlusion rays for audible voices, two a voice |
| snapshot | Water boxes and levels, light reaches, occlusion factors, gaze targets, shake and splash events |

## 7. Bots and tests

- A **bot** is a policy written in Blood that reads the snapshot and writes input. It reports what
  it did in the simulation's terms ("reached cover 3 at tick 412"), because a bot that only says
  it tried cannot be believed.
- A **test** is a pack, a tape or a bot, a list of moments, and assertions on the snapshot at
  each. Each assertion is first run against a planted fault.
- A test never sleeps for seconds. It waits for a moment and fails if the moment does not come
  within a tick limit.
- New mechanics are driven through the real game before they are called done. Rules that pass on an
  invented walk can fire thousands of times on a real one.

## 8. Water, the surge and things that move by rule (D-128, D-132, D-133)

*Built in `phys`, `sim` and `api`, but for what "Not there" lists: the same hashes on an M3 and a Haswell
over 6,000 ticks of a level made for it. How it is drawn is in chapter 13, section 13. "The trial" is a run of 10,000-tick
tapes on a Haswell, an M3 and an M4 that was made before the engine's own code (December 2026).*

Everything here is simulation: it decides motion, what AI hears, or what is on the tape. How it is
drawn is chapter 13, sections 13 and 15.

- **`WaterVolume`** is a part: a box and a level. Placement gives the box. A script sets the
  level, one number a tick, so a rise is on the tape and rewinds. Nothing simulates a fluid.
- **Depth** is the level less a walker's feet, taken in physics, so that the image's
  second call hears of a change in the same tick
  (chapter 15, section 6).
- **Buoyancy.** A dynamic body inside a volume is given bbox3d's `apply_buoyancy` against the
  level each tick. A body only partly over a box of water floats as if all of it were in. In the trial floaters rode
  a level that rose 2 m and fell, with the same bits on three chips and no allocation in
  191,880 calls.
- **A fall on a tick.** What will fall is placed as a fixed body. A script step turns it dynamic
  at a named tick and may push it. Debris comes from a pool whose size is a chunk's budget.
  **Fewer than 256 bodies are awake at once**, so bbox3d stays on the calling thread (section 1);
  `probe` shows the count; nothing else holds it. In the trial 150 fixed bodies turned
  dynamic on one tick agree on three chips. The line at 256 is not needed for the bits (313 and
  509 awake agree, on one thread and on the pool) and costs no speed; it is kept because the
  pool allocates on every tick and is no faster.
- **Kinematic bodies** (a lift, a boat, a door) are where their path says for this tick. The path
  is a clip or a curve; the place along it is a script variable. No force moves them. The
  body is given its target each tick, and `phys.World.set_target` keeps it awake while it has somewhere to go.
- **A level is a triangle mesh.** A walker walks one and boxes rest on it, the same on
  three chips. A mesh has one side: a wall met from both sides needs both. On a mesh bbox3d's
  mover allocates on every call (12,803 allocations in 7,082 ticks where a hull floor gives
  none), so a tick with no allocation is out of reach on a mesh level as bbox3d v0.2.2 is.
- **A body that leaves the level falls for ever.** In the trial one was 2 km below the floor when the tape
  ended, and the hashes still agreed. The engine has no floor under the world.
- **A mover's ground** is in chapter 15, section 6.

Two costs to design round: on a mesh the mover allocates on every call, and a snapshot of a mesh level
writes the mesh again.

**Not there.** A walker in deep water walks on the bottom. Its weight does not press on a loose body, and a body that
lands on it makes no event. Nothing says that a lift squeezes a walker. A walker wedged between two slopes too steep to
stand on counts as in the air and cannot jump.

**Bodies a game makes** (`pkg/sim/src/made.blood`). Through `api.World` a game makes a box, a ball or a
capsule with its place, turn, density, friction, restitution, layers and kind, gives it a velocity, and takes it away again. What
was decided, and why:

- *A number is never given to two bodies.* bbox3d's own handle comes round after 65,536 bodies at one place (a test shows
  it), so the number is made from a count of all bodies ever made in the world. The count goes back only when the world does. A
  number whose body is gone is answered `known: false`, as it always was.
- *It is state.* The table of them is in the snapshot and the hash as soon as one was ever made. A world in which none was has
  the bytes it had before, so no recorded hash changed.
- *There is a ceiling*, 128 at once unless the host sets another. Past it the answer is `NO_ROOM`, which the game can read,
  and `room()` says how many more there may be.
- *The bodies of the level are not the game's to take away.* A level that lost one would be another level to its tape and to every tool that
  knows its things by name. A game can make one kinematic and send it off.
- *Tools call them `made/ball-17`*: shape and count. The name needs no table, cannot be a level's, and is never used twice.

Making a ball or a capsule asks for no memory once the world's lists have grown. A box asks some ten times, inside bbox3d
([bbox3d#8](https://github.com/Joseluk/bbox3d/issues/8)), so a tick that makes one is outside the budget of no allocation. A box of a size never seen before stays in the world's table of shapes until the level is loaded
again: make things in a few sizes. The window does not draw them; `look` does.
