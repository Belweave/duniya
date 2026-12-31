# 10 — Architecture

The whole engine on a few pages. Later chapters go deeper. A number such as D-104 is a row of
[the decisions](../decisions.md). Not everything here is built: where a part is not, its section says so,
and [the status page](../status.md) says what works today. The talks and papers that the design leans on
are listed in section 13.

## 1. The shape

```
 people ── director's console ─┐
 agents ── CLI ── MCP ─────────┤
                               ▼
                     ┌───────────────────┐
                     │   command port    │  one typed definition per command
                     └─────────┬─────────┘
            ┌──────────────────┼───────────────────┐
            ▼                  ▼                   ▼
      ┌──────────┐      ┌─────────────┐      ┌───────────┐
      │  senses  │      │ simulation  │      │  content  │
      │ look     │◀─────│ fixed tick  │◀─────│ world     │
      │ listen   │ snap │ tape in     │ packs│ cook      │
      │ feel     │ shot │ caps: []    │      │ bake      │
      └────┬─────┘      └──────┬──────┘      └─────┬─────┘
           │                   │ frame snapshot    │
           ▼                   ▼                   ▼
      ┌─────────────────────────────────┐   ┌─────────────┐
      │          presentation           │   │   family    │
      │ render · sound · IK · camera    │   │ ba          │
      └───────────────┬─────────────────┘   │ bloodshot   │
                      ▼                     │ blood       │
      ┌─────────────────────────────────┐   └─────────────┘
      │ platform: bgpu · Metal side door│
      │ window · input · sound device   │
      └─────────────────────────────────┘
```

Three things are true of every box.

- It is Blood.
- What it may touch is in its `needs` row, and a test can provide a stand-in for anything outside it.
- It is reached through commands, and it answers with receipts.

## 2. Simulation and presentation (D-101, D-102)

The **simulation** is everything that decides what happens: input, physics, motion selection and
root motion, AI, logical sound, scripts, aim-target choice. It steps at a fixed 60 Hz, takes its
input from a tape, holds no clock, and its packages have `caps: []`. Given the same pack and the
same tape it produces the same bits on Apple silicon and on x86-64.

As built the manifests are not empty: `phys`, `sim`, `world` and `daemon` carry `.Scheduler`,
which bbox3d's package declares and nothing uses. What holds the rule is each function's `needs`
row and a step of the gate that looks for a hidden clock: a planted read of a clock in the tick does not compile.

The **presentation** is everything that shows it: drawing, sound DSP, foot and hand IK, faces,
cloth and hair, camera smoothing, particles. It runs at the display's rate, may differ between
runs, and is never read by the simulation.

The line matters more than any feature on either side of it. It is what gives replay, rewind,
tests by named moment, and bug reports that reproduce.

## 3. A frame is a value (D-106)

Naughty Dog's 2015 engine made a frame a piece of data that moves through stages rather than a
span of time (Gyrling 2015). Duniya does the same with ownership doing the locking:

1. **Tick.** The simulation advances one or more ticks.
2. **Snapshot.** It writes a `FrameSnapshot`: camera state, visible instances, skinning matrices,
   lights, sound events. The value is *moved* to presentation, so nothing is shared.
3. **Present.** Presentation interpolates between the last two snapshots, runs its own work, and
   encodes GPU commands in parallel.
4. **Late latch.** Camera rotation is taken from the newest input just before encoding, so the
   view answers the hand in the same frame. Only the camera's position has weight.

There are two stages. A third, pipelined GPU stage would cost a frame of latency, and is worth it only
if the CPU's critical path is measured over budget. The hand-over is not built whole: the window draws
from the world's state today.

## 4. Entities, parts, systems, phases (D-104)

- An **entity** is a generational handle: an index and a generation. Nothing holds a pointer across a tick.
- A **part** is a Blood struct with `@derive(duniya.Part)`. The derive gives it a
  struct-of-arrays table, a schema for tools, packing for snapshots, and a text form for world files.
- A **system** owns the table of one part kind and updates it in one **phase**.
- Phases run in a fixed order. Inside a phase, a system gets `mut` access to its own table and
  read-only views of what earlier phases published. This is Naughty Dog's bucket rule ("read only
  earlier buckets"), and the borrow checker enforces it rather than a convention.

The phase order:

```
input → scripts → ai-decide → motion-select → physics → animation-pose →
attach → perception → logical-sound → snapshot
```

Inside a phase, work is a parallel loop over table chunks on Blood's task pool. Decima's finding
applies: gameplay code should read as if single-threaded, with dependencies declared, not locked
(Rouwé 2014).

This is deliberately not a general entity-component system with queries and archetypes. A linear
game has a dozen characters and a few thousand props; what it needs is a strict update order and
cheap snapshots.

## 5. Placement is data, definition is Blood (D-105)

Two kinds of content, as at Naughty Dog (Charter's spawners on one side, DC on the other):

| | Placement | Definition |
|---|---|---|
| Says | What stands where, with which values | What a kind of thing is and does |
| Form | Text files under `world/`, one thing per file | Blood source in the game's hot-swap image |
| Written by | Commands (`set`, `add`, `apply`) | Agents and people, as code |
| Examples | A spawner, a light, a region, a cover edge, a chunk boundary | An archetype, a weapon table, a post selector, a script, a Motion Model |
| Checked by | The part's schema, at load and in `check` | The compiler |
| Changes arrive | As a numbered revision, live | As a hot swap: one blocking `swap` between two ticks, in about half a second (section 9) |

Both are text in Git. Both have exactly one definition.

Placement as text is not built. A level is a Blood function in `pkg/world` for now.

## 6. Scripts (D-103)

Chapter [12](12-simulation-and-scripts.md) has the detail. In one paragraph: a script has states;
a state has event blocks; a block has parallel tracks; a track is a list of steps; a step runs to
completion and either finishes or returns a typed wait. Waits are answered by events. A running
script is a small record of plain data, so it can be saved, rewound, model-checked and kept alive
across a hot swap. Native Blood has no coroutines, and this design does not want them. Built as
the package `script`, which no game used and which was removed on 30 December 2026; the form was chosen by a trial, which chapter 12 reports.

## 7. Memory (D-107)

- **By lifetime.** Frame memory, chunk memory and session memory are arenas. A view into an arena
  cannot outlive it; the compiler checks that. Nothing is freed one pointer at a time.
- **By budget.** Every pool declares its size. `probe` prints them, `lint` fails when a pack would
  exceed its chunk's budget. (As built neither does: `probe` reports the step's speed, a
  snapshot's size and the bodies awake, and `lint` holds the program's own surfaces.)
- **By handle.** Cross-tick references are generational handles. Nothing relocates.
- **Mapped.** Packs are memory-mapped and addressed by offset. Memory that is read and released can stay
  with the program; mapped files do not. Packs are not built.

Hot paths carry `@budget(max_heap_allocs: 0)` in their tests.

## 8. Concurrency

Blood's pool with structured scopes replaces Naughty Dog's fibers and wait counters: a scope that
forks children and joins them is `RunJobs` plus `WaitForCounter`. A parent waiting on its children
helps run them. I/O threads only read and post work.

Real-time threads (the sound callback) take no locks and allocate nothing.

Measured so far, the pool does not pay at this scale. bbox3d's step on four threads is no faster
than on one with 313 awake bodies, and four to eight times slower on small worlds (an Apple M4,
December 2026). It begins to pay at about 1,500, eight times what a game can have (D-179). Eight characters' motion matching costs 0.2 ms a tick on one thread (a trial on a
MacBook Air M3). The simulation's phases run on the calling thread today (chapter 12, section 1).

## 9. Hot swap

Three things are to change while the game runs, each with one rule. The first is built; placement and
assets are not.

| What | How | Rule |
|---|---|---|
| Definitions and gameplay code | `blood build --emit dylib`, optimised for the first of a session and quick for a swap, swapped at the tick boundary by one blocking call, the command `swap` | The world holds only data. Stored functions are named in a registration table and re-resolved after a swap. |
| Placement | A revision applied to the live world and the file together | A stale revision is refused. |
| Assets | Re-cooked, pack patched in place | The content hash changes, dependants reload. |

If a build fails, the old image keeps running and the failure is shown on screen and returned to the caller.

**How fast.** From the call of `swap` to its receipt: 415 to 506 ms at the median of five edits in each of
five runs, at processor loads of 2.9 to 6.4, and 697 ms for the worst single edit; 765 ms at the median at
a load of 9 (MacBook Air M3, Blood 0.0.24, December 2026). 80 to 90 per cent of the call is the compiler.
On a Haswell the same call takes 0.92 to 1.09 s at the median. The line held is a second on the M3
(D-126), and the aim is half of one. The image is small, since `game/` has few systems: nobody has
measured a game image of real size. A number that must change faster than that is a tunable in placement,
changed with no build (chapter 12, section 5; not built).

What a first trial settled, before the engine was written (MacBook Air M3, Blood 0.0.24; decision D-126):

- **The image is built from a small package of its own**, assembled from the game's sources and
  the few engine packages an image may see. Built as a member of the engine's workspace the same
  one-line edit took 1.9 s; from its own folder, 0.34 s. Edit to first tick on new code: 0.42 to
  0.87 s for a small image. With an image ten times larger the compiler alone takes 1.4 to 1.7 s,
  so the image-facing surface of the engine is kept small on purpose and its size is a budget.
- **The host never names the world's type.** It holds one `std.hot` box and a table of names.
  Every name is looked up again after each swap; a name the new image lacks refuses the swap.
- **An image is never unloaded.** Text longer than 23 bytes written by an image lives inside that
  image; unloading it crashed the next tick. So every swap leaves the image before it mapped
  ([blood#8481](https://github.com/anomalyco/blood/issues/8481) asks Blood for the way out).
- **A changed state type is refused by Blood and carried over by us**, as text by field name, in
  this order: load, probe, old image writes, new image reads, count rows, look names up, drop the
  old world. Any failure leaves the old image and the old world running. A column added to a
  table reads back as zero rows without an error, so the part derive must generate a row-count
  check and a mending step that fills new columns.
- **A swap is rehearsed in a second process first.** The rehearsal loads the new image and runs 30 whole
  ticks forward on a copy of both halves as they stand at the swap. That does two things at once. A trap in
  new code, which would kill the host (exit 101), refuses the swap instead: in `play`'s case `trap` the same
  edit is taken at tick 101 and refused at tick 2,501. And the first load of a new library, 59 ms
  on the M3 with no rehearsal before it, is paid outside the loop: 0.4 ms once a rehearsal has
  loaded the file. A rehearsal costs 60 to 100 ms on the M3 and about 20 ms on the Haswell.
  **What it does not catch:** code that traps after those 30 ticks, or on a state they never
  reach, still ends the host.

What a second trial settled, with bbox3d in the simulation (the same machine):

- **Physics and `sim` live in the host; the image holds gameplay and its own state.** The host is
  built once with optimisation and holds the tick, the hash of both halves, snapshots, rewind,
  `phys` with bbox3d, and everything that reaches outside. The image is `game/` plus one small
  package of contracts, `pkg/api`: ids, units, table types, and the services a system may ask for.
- **Everything in one image fails one way or the other.** Built without optimisation its physics
  step is 33 times slower; built with it every edit takes 1.2 to 1.4 s.
- **The surface between them is one table of C functions per service.** A system names the
  service, never the table, so a test gives it a test layer. In `pkg/api` both sides are generated from one definition by `@derive(api.Port)`, and
  the definition travels as text and a hash (`World_shape`). Blood 0.0.24 cannot generate a
  function with an attribute, so there is one C function per service, which takes the
  operation's number, not one per operation. One read of a body's position from the game costs
  67 ns on the M3 and 188 ns on the Haswell; a game phase of about 290 calls costs 24 µs on the
  M3 (`play`, loads of 4 to 5).
- **Two halves of state, each in its own box.** The host's half never changes type on a swap; the
  game's half is carried over as text when its type changes. A snapshot, a rewind and the hash
  cover both; restoring one half alone was planted and is caught.
- **Build the image without `--state-type`.** With it Blood checks every definition again on
  every build (1.2 s with bbox3d in reach); without it the check is incremental and the box
  still refuses a changed type.
- **A box moves its whole value on every use.** Big state sits behind a heap value inside the box (400 ns a call against 45 ns). The other cost is the type's key:
  `std.hot.try_with_box` makes it on every call (141 ns on the M3), while a lease with a key
  made once costs 7 to 11 ns there and about 60 ns on the Haswell. `play` leases; its tick went
  from 105 to 63 µs with the same hashes.

What `play` settled, joining the image to the real world ([README](../../pkg/play/README.md),
the M3 and x86-64 Linux give the same hashes):

- **The tick is `play.Session.step`, not `sim.step` with a `sim.Game` of stored functions.**
  Blood 0.0.24 refuses the stored form three ways: a stored function has no `needs` row and
  cannot open `std.Unsafe`; an exported function may not take a `mut World` nor be a value; a
  function value cannot wait in a box. `play` hands `sim` the image's two calls as closures,
  and a test holds the two ways equal hash for hash.
- **The world reaches the image by a number.** For the length of the game phase the real world
  sits in a `std.hot` box that the service's C function opens; between phases the box holds an
  empty one.
- **An image is kept by a hash of its sources**: the manifest (which pins the compiler), the
  entry and every source file. The same sources have the same id on every machine; the file is
  the machine's own. Sources built before are not built again.
- **Rewind across a swap replays with the image that runs now.** To repeat what was, the older
  image is taken again by its id before the seek. A snapshot packed by an older image is read by a newer
  one as a carry-over is, by field name; the other way round is untried.
- **A failure crosses as a value.** A body that is gone answers `known: false`; a system may stop
  the tick with a code. Nothing traps on a stale number.
- **`Session.step` carries no allocation budget**, because bbox3d asks for memory when a push
  wakes an island. `play.steady` holds the game phase alone under `@budget(max_heap_allocs: 0)`
  for 1,000 ticks.

Decima's lesson is taken from the start: images export one registration table, not thousands of
symbols (Keiren 2025).

## 10. Packages

`caps: []` unless stated. What the second table holds is designed and not there; the names are proposals.

| Package | Holds | Outside access |
|---|---|---|
| `core` | Handles, arenas, ids, units as refinement types, maths glue | none |
| `cmd` | The command derive, receipts, errors, schema | none |
| `sim` | Tick loop, phases, tape, snapshot, rewind, the hook a game half plugs into | `Scheduler`, passed on to bbox3d and never used: the world steps on the calling thread |
| `world` | A table of levels and one level, `gym`, as a Blood function, standing in for placement text (section 5) | `Scheduler`, passed on |
| `phys` | The bbox3d adapter | `Scheduler`: bbox3d's package declares it and Blood refuses the dependency without the grant |
| `api` | What a game image may see: service definitions with their generated shapes, the door, the game-half contract (D-126) | none |
| `live` | The host's side of hot swap: assemble and build an image, load, rehearse, swap, keep or carry state | `Fs`, `Process`, the loader through FFI |
| `anim` | Clips, motion matching, feet held to the ground | none |
| `camera` | The camera behind a walker, and the way round walls | none |
| `nav` | Where a walker can stand, ways over it, and a wish to follow one (chapter 15, section 2) | threads, for the bake alone |
| `mind` | Sight, hearing, suspicion, memory, behaviour trees, and one hunter | none |
| `gfx` | The simple picture for `look`, and the deferred frame: passes, lights, shadows, fog, MetalFX | the GPU, through bgpu and Metal |
| `host` | Window and input, the gamepad too | OS through FFI |
| `text` | Subtitles, prompt and pause menu as plain items, the letters' atlas, and the judge of what can be read | none; its tests draw with bgpu |
| `sense` | What a look reports: what is seen, what is hidden and behind what | the GPU |
| `play` | A session: the game image joined to the real world, swap, rewind | the loader, `Fs`, `Process` |
| `walk` | The grey test room with a window, and the figure in it | window |
| `ship` | A finished game as a macOS app | `Fs` |
| `headless` | The world with no window, for measuring | `Stdio` |
| `daemon` | Sessions, the command port, the commands that need a session. It asks for its services by `needs` and provides none: `caps: []` | none; `cli` provides the socket, the files and the clock |
| `mcp` (package name `mcpd`, because Blood's own package is `mcp`) | The MCP server, over Blood's `mcp`, `mcp.stdio` and `jsonrpc` | `Stdio` |
| `cli` (package name `duniya`) | The program's front, the registry of commands, `lint` | `Fs`, `Net`, `Clock`, `Env`, `Process`, `Stdio`: everything, wired here |
| `game/` | The sample game of the gym | none |
| `kit` | What a game of one's own is said with: level, light, words, sounds, people, scenes | none |
| `stage` | A place as it is played in, drawn and heard: the loop of the window, camera, figure, frame, steps | window, loudspeaker, the loader |
| `script`, `scene` | States, tracks, waits, signals; who has the picture and the figure | none |
| `sound` | The mixer, and the judge of a sound | none |
| `glb`, `props`, `lookat` | A GLB file as plain data and its judge; the model as a thing in a level; a look at one file | `glb` none; the others the GPU |
| `scenery`, `looks` | Shapes, surfaces and effects by rule; a small court on which the look is tried | the GPU |
| `grip`, `cut` | A camera that somebody holds; a scene filmed for a film studio, and its cut back | none |
| `net` | One player's side of a match, over a pretend line | `Scheduler`, passed on |
| `page` | A game in a browser | the page's own services |

| Designed, not there | To hold |
|---|---|
| more of `script` | Tasks |
| more of `mind` | Skills, posts, the coordinator. Perception, behaviours and navigation are built |
| `cine` | Sequences with acted clips. A scene that moves the picture and the figures and says lines is built (`scene`) |
| more of `sound` | Barks, states of music, streams. The mixer is built |
| `bake` | Path-traced lightmaps and probes |
| `asset`, `stream` | Cook, packs; the wanted-set streamer. Reading glTF is built (`glb`) |
| `judge`, `family` | Checks on content; services for Baku, Bloodshot and the Blood compiler |
| `console` | The director's console |

## 11. What we took, and what we refused

| From | Took | Refused |
|---|---|---|
| Naughty Dog | Frame as data; bucketed updates; lifetime-tagged memory; handles; state scripts' shape; task graph and wanted-set streaming; command-line builders over text files | Fibers; a relocating heap; string-keyed untyped script commands; one shader per material |
| Santa Monica | Wads with declared budgets; run-to-completion scripts driven by events; tools as RPC to the running game; one schema for tool and runtime | Lua; Maya as the editor; a visual-script editor |
| Decima | Graphs (for us: Blood) compiled to a hot-swap library; registration tables; a trace the debugger can scrub; declared dependencies | 15 Hz entity updates |
| Sucker Punch | Memory-ready packs; a boot manifest holding the low mips of everything; budgets enforced by the build | Terrain quadtrees |
| Rockstar, Insomniac | Script-loaded overlay zones for story state | Everything position-keyed; a bytecode VM with a thousand natives; whole-body active ragdoll on everyone |
| GOAL | The compiler as a server that knows the running game | A language one person maintains |

## 12. Budgets for the tick and for memory (D-142)

*Not built. Every number here is an estimate, except where a line names the machine it was measured on.*

Budgets are held from the first day, since one added at the end is one that is already broken. The GPU's are
in chapter 13, section 2. These are the other two.

**One tick, eight characters, wall time on the M3's four performance cores.**

| Phase | ms (estimate) | Rests on |
|---|---|---|
| input | 0.05 | |
| scripts | 0.2 | |
| ai-decide | 0.6 | counts per tick (chapter 15, section 2) |
| motion-select | 0.8 | Measured: a search 146 µs at the median; all eight characters' searches, poses and foot locks together 201 µs a tick at the median and 645 µs at the 99th percentile (MacBook Air M3, one thread, load 4 to 9). Searches run every 6 ticks, spread over ticks |
| physics | 0.5 | Measured: 363 µs at the median for a mesh level, a lift, throws, buoyancy and 350 awake bodies at once (MacBook Air M3, one thread; 645 µs on a Haswell). The M3's 99th percentile, 4.3 ms, was taken with other builds running and is not to be leaned on. A mover and 51 bodies: 30 µs (same machine) |
| animation-pose | 0.6 | Inside the 201 µs above, for a figure of 24 joints, unskinned |
| attach | 0.05 | |
| perception | 0.4 | rays by count, with depth probes and light reaches |
| logical-sound | 0.2 | occlusion rays by count |
| snapshot | 0.3 | 23 µs to snapshot and hash a room of 51 bodies (MacBook Air M3) |
| **One tick** | **3.7** | |
| Room for a late or a slow tick | 2.3 | |
| **Simulation, a frame** | **6.0** | |

Presentation's 3 ms is in chapter 13, section 17. Streaming, the sound callback and compiling
keep to the efficiency cores. `measure` reports each phase; over its line is a failed check.
(As built `measure` times the whole step, not each phase: chapter 11, section 4.)

**Memory, in all.** The target is 8 GB, so that a 16 GB Mac also runs it. The MacBook Air it is measured on has 24 GB (chapter 16, section 7).

| Pool | Lives as long as | GB (estimate) |
|---|---|---|
| Streamed textures | the chunks in memory | 3.0 |
| Geometry | the chunks in memory | 0.8 |
| Lightmaps, probes, reflection probes | the chunks in memory | 0.5 |
| Animation | characters; the session | 0.4 |
| Sound | the session; streams | 0.3 |
| The renderer's fixed pools (chapter 13, section 17) | the session | 0.65 |
| Engine heaps, gameplay, pipelines | the session | 1.0 |
| Slack while one chunk arrives and one leaves | a valve | 1.0 |
| **Total** | | **about 7.7** |

**Per chunk.** The first three lines, 4.3 GB, are shared by the chunks the string rule keeps
together: N−1, N and N+1 (chapter 14, section 5). So a chunk's declared budget defaults to
1.4 GB: 1.0 of textures, 0.27 of geometry, 0.17 of lighting. A chunk may declare less and its
neighbour more; `lint` adds up every run of three and fails one that passes 4.3 GB. Nothing here
has been tested against a real pack.

Measured, and not in the table: a rewind ring. 32 snapshots of a world with a mesh level and 350 awake
bodies are 40 MB. And one line that is: a motion set of 15 minutes on one skeleton is
21.3 MB of poses and 5.8 MB of features, unpacked, against the 0.4 GB given to animation.

## 13. Sources

The ideas credited in this chapter come from these public talks. Read them; they are better than a summary.

- Christian Gyrling, "Parallelizing the Naughty Dog Engine Using Fibers", GDC 2015.
- Jason Gregory, "State-Based Scripting in Uncharted 2: Among Thieves", GDC 2009, and "Dogged Determination: Technology and Process at Naughty Dog, Inc.", 2014.
- Dan Liebgold, "Adventures in Data Compilation", GDC 2008.
- Jorrit Rouwé, "Killzone Shadow Fall: Threading the Entity Update on PS4", GDC 2014.
- Bryan Keiren, "Nodes and Native Code: DECIMA's Visual Programming for Every Discipline", GDC 2025.
- Sam Sternklar, "'God of War Ragnarök's' Visual Scripting Solution", GDC 2023.
- McAuley and Pettineo, "Maya as Editor: The game development approach of Santa Monica Studio", REAC 2024.
- Adrian Bentley, "Zen of Streaming: Building and Loading 'Ghost of Tsushima'", GDC 2021.
