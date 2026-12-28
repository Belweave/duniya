# nav: where a walker can stand, and the way there

A mesh of the ground, baked once from a level's collision shapes, then only read. It says where to go; it moves nobody: the walker in the
simulation owns its place. Taken from Bones and mended ([COPIED.md](COPIED.md)).

```blood
let s = nav.Shapes.new()
s.box(half, at, turn, nav.WALK)                          // or s.body_box(physics, body, half, nav.BLOCKED), s.mesh(..)
let door = s.door(middle, half, yaw)
let mesh = nav.bake(s, nav.Bake { walker: nav.Walker.of(mover, gait) })?      // needs std.tasks.Tasks: a loader's work

let search = nav.Search.on(mesh)                         // all its room, once
let way = nav.Way {}                                     // plain data: keep it in the state
mesh.path(mut search, me.pos, goal, nav.Filter {}, mut way)

// each tick
let wish = mesh.steer(mut way, me, near, nav.Filter {})  // a direction, how hard, `leave` for a jump, `there`, `lost`
```

`wish` is what a stick says: a unit direction on the map and a push from 0 to 1. For a walker of `sim` that is `wish`, `wish_speed` and
`wants_jump`. When it is `lost`, ask for a way again.

| Name | What |
|---|---|
| `Shapes` | What stands fixed: `box`, `body_box`, `mesh` (one-sided ground as `phys` takes it, or a closed solid), `zone`, `door`, `link`, `finer` |
| `Walker`, `Walker.of`, `.leaping` | Whose size the mesh is for. It stays on the ground unless it is told how it leaps and how deep it lets itself fall |
| `bake(shapes, how)`, `bake_alone(shapes, how)` | The mesh, or `NotBaked` with the reason. The second needs no threads and gives the same bytes |
| `Mesh.path`, `path_between` | The way, written into a `Way`: up to 16 corners, `partial` if the goal cannot be reached, `cut` if it has more |
| `Mesh.ray`, `nearest`, `height` | A straight line along the ground; the ground nearest to a place; how high it is there |
| `Mesh.steer` | One tick along a way, going round walkers and crates |
| `Filter` | What ground costs, what is forbidden, whether links count, and which `Doors` are shut |
| `Mesh.bytes`, `hash`, `report`, `each_piece`, `each_leap` | For comparing and for drawing |
| `Way.pack`, `unpack` | For a snapshot |

**The mesh holds nothing that changes.** Any number of worlds and threads read one mesh. A door is a bit in a `Doors`, which belongs to a world's state.
**No question asks for memory**, and none has a `needs` row. The answer never depends on what a `Search` was used for before.

## What was measured

By the tests, on an Apple M4 with Blood 0.0.25; `blood test pkg/nav --show-output` prints it.

| | |
|---|---|
| The gym's mesh | 27 pieces, 167 m², 188 KB; the same bytes twice, on one thread and on many. Its hash is in `src/gym_tests.blood`, so another kind of machine says by itself whether it agrees |
| Ways in the gym against the best on a 10 cm grid that physics fills | 23,256 between places on the mesh: mean 1.0003, worst 1.059 |
| The same, with an end on the ramp's side edge, where the mesh lets nobody stand | 5,136: **188 are over 1.1**, the worst 1.76 |
| There against back, in the gym | 14,196 pairs, at most 0.02% apart |
| There against back, on Bones' ten rough lands | 19,838 short ways: none more than a tenth and 0.3 m apart. Bones' search as it came: 86 |
| The mesh against physics | where the mesh says yes, the body fits, or fits within 7 cm |

```
blood test pkg/nav
WAYS_FULL=1 blood test --release pkg/nav -k "rough land" --show-output    # the ten lands
python3 pkg/nav/tools/plant.py                                            # planted faults
```

## What it does not do

- A walker keeps its whole radius from a deep edge. A place nearer to one is taken for the nearest ground on the mesh, and a short way from there is longer than
  the best: the 188 above.
- **A jump is not prepared.** `steer` says when to press the button. If the way comes at the gap from the side or slowly, the walker may fall short.
- Ways round crates are found on the way, not beforehand: a passage that is shut by crates is walked up to, and `lost` never says so. Whoever uses it notices that it does not get on.
- A mesh is not read back from its bytes yet, and there is no command to bake or to draw one.
- A broken wall or a fallen bridge is not known: the mesh does not change. Use a door for what opens and shuts.
- Balls and capsules that stand fixed have to be given as boxes or triangles.
- `phys` cannot list the shapes of its bodies, so a level tells `nav` its shapes a second time.
- Large levels: a search looks at every piece between. The search by groups of pieces that Bones has was left there.
