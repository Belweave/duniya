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
| `Moment.of`, `is`, `search`, `plan`, `part`, `mark` | The mesh as it is now: told, asked, and a number that is another when anything of it is |
| `Mesh.under`, `beside`, `aside`, `still_leads` | The ground one stands on; how much room there is on each side; where one lets somebody by; whether a way still runs over ground |

**The mesh holds nothing that changes.** Any number of worlds and threads read one mesh. A door is a bit in a `Doors`, which belongs to a world's state.
**No question asks for memory**, and none has a `needs` row. The answer never depends on what a `Search` was used for before.

## What moves

A `Moment` is a mesh of its own that is told what there is now:

```blood
let lift = s.mover(2)                                     // it rests at two places; what is given behind `only_at` is there only while it does
s.only_at(lift, 0); s.box(..); s.only_at(lift, 1); s.box(..); s.stands_fixed()
let m = nav.Moment.of(s, nav.Bake { walker, lives: true })?
let search = m.search()
let _ = m.is([1], [nav.Standing { half, at, turn }])       // the lift is at its first place, and a crate stands there
let p = m.plan([1], me, on, goal, 0.5, nav.Filter {})      // .Walk, .Board, .Wait, .Ride or .Nowhere, and where to
m.mesh.path(mut search, me, p.to, nav.Filter {}, mut way)  // `m.mesh` is asked as any mesh is
```

- **What stands about is cut out.** Only the tiles it stands in are made anew, from the voxels they were baked of, as upright rectangles. A crate that shuts a doorway shuts it: the way goes by
  another door, or `Moment.part` says in no time that two places do not hang together. What trembles by less than 2 cm is not told anew.
- **What moves is ground where it rests.** A tile is baked for every way that the movers in it can rest (up to 81), so the same space is head-room under a lift that is up and floor on it when it is down.
  On its way it is something that stands about.
- **It depends on what it was last told and on nothing before**, so it is no state: whoever goes back in time tells it again. A test holds it to that, and to asking for no memory.
- `Filter.shun` keeps off places where one did not get on. `Bake.slack` lets the mesh come so much nearer to a wall than the walker's radius: without it a doorway that one just fits through
  is shut in one place and open in another, as the voxels fall. From a deep edge it keeps all the same.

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
- **`steer` does not prepare a jump**, it says when to press the button. `mind.Legs` takes the run for it.
- **A `Mesh` knows no crates**: a passage that they shut is walked up to, and `lost` never says so. A `Moment` does. At most 64 of its tiles can be cut at once; what stands in more is not known there.
- A mesh is not read back from its bytes yet, and there is no command to bake or to draw one.
- A broken wall is not known. Use a door for what opens and shuts, and a mover for what comes and goes.
- What stands about is known as a box, turned as it is turned. A person who stands is not cut out: `steer` goes round them.
- Balls and capsules that stand fixed have to be given as boxes or triangles.
- `phys` cannot list the shapes of its bodies, so a level tells `nav` its shapes a second time.
- Large levels: a search looks at every piece between. The search by groups of pieces that Bones has was left there.
