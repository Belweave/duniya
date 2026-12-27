# game

The sample game, as small as a game can be: the game of the test room. Its movers act on
the real bodies of the physics world through `api.World`. It is the seed of the gym, and the
image that `pkg/play/tools/try.sh` (on the real world) and `pkg/live/tools/try.sh` (on a
stand-in host) build, swap and break on purpose.

It is **not a member of the engine workspace** and has no `package.blood`. It is built only as
a hot-swap image: `pkg/live` copies `game/src` and `pkg/api/src` into a package of its own
outside the workspace and runs `blood build game.door --dev --emit dylib` there ([D-126](../docs/decisions.md)).
So `blood check game` does not work; the compiler sees these files only through that copy.
A compiler message about the copy is handed back with the paths of the files here.

## What is in it

| name | what it is | example |
|---|---|---|
| `game.PUSH` | the one constant to tune while the game runs: how hard a mover pulls its body | change `2.0` to `3.5`, save: live at the next tick boundary, state kept |
| `game.PACE` | how the walker walks: a number of the engine's that the game sets. It is handed over in every tick | change `speed: 5.0`, save: the walker goes at the new speed from the next tick on; going back to before brings the old one back |
| `game.Mover` | one row of the table, `@derive(std.SoA, std.Json, Copy)`: ten columns. `place` is which of the host's bodies it pulls; `body` is that body's number, asked for once | `g.movers.gain[i]` |
| `game.State` | the game's half of the state: `tick` (its own count of phases), `rng`, `lost` (how often a mover found its body gone), `knocks`, `met`, `landed`, `hardest_blow`, `hardest_landing` (what the second call saw), the table `movers`, the names of its `systems` and `systems_after` | `State { rng: seed, .. }` in `fresh` |
| `game.MOVERS` | 96 movers; they share however many bodies the host gives out, by turns (51 in the test room) | `place % api.World.bodies()` |
| `impl api.Half for State` | what a host needs to run it: `fresh`, `hash`, `rows`, `systems`, `after`, `mend` | `fn rows(g: State) -> u64 { g.movers.len() }` |
| `game.hand_over` | the first system: gives every walker `PACE` | `api.World.set_pace(i, PACE)` |
| `game.notice` | the system after physics: counts bodies that met and walkers that landed, and keeps the hardest of each | `api.World.event(i).kind == api.MET` |
| `game.drift` | THE system: every mover reads where its body is and how fast it goes, and pushes it towards its own point, lifting it when it is low; every 40 ticks the world's chance picks one body to knock and twist. A body that is gone is counted in `lost` and left out. It answers `api.GO` | `pub fn drift(mut g: State) -> u32 needs { api.World }` |
| `game.door` | the image's only export, `duniya_image`; behind it the registration table | `api.system_or_stop<State>(mut t, "drift") { mut g => drift(mut g) }` |
| entry `probe.world` | one push and one read with known numbers: does a call arrive as it was made? | the host calls it with a body's place and checks the answer against its own half |
| entry `bench.calls` | `n` reads of a position: what one call across the line costs | `standin ... bench=200000` |

## Rules a game follows (all shown here)

- `State` is data only: no function, no handle, no address. A body is the number the host
  gave out. Time is the world's (`api.World.tick()`), chance in a tick is the world's
  (`api.World.draw()`, so that it is on the tape); `rng` only makes a fresh state.
- A system that cannot go on answers its own stop code, 1 or more, and the host ends the
  tick with `sim.GameStopped` and that code. It never traps on purpose.
- The steady phase asks for no memory: `pkg/play` runs it under a budget of none.
- What is to be done goes in a system before physics (`systems`); what came of it is read in one
  after it (`systems_after`). Events are there in the second call only.
- A number of the engine's is set in every tick, in the first system. Set once, in `fresh`, it could
  not be changed by a swap that keeps the state.
- A system names the service it uses (`needs { api.World }`), never the host or a table.
- Every system is in the table under a name, and `State.systems` and `systems_after` list the names in order. A
  name the state lists and the table lacks refuses the swap.
- A field added to `State` needs a default; the old state is then carried over as text.
- A column added to a table needs a default **and** a line in `mend`
  (`api.fill<u8>(mut g.movers.mood, g.movers.id.len(), 0)`). Without it the table reads back
  with no rows, the row count catches it, and the swap is refused.
