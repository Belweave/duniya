A request, not a bug: a way to make a world whose `step` asks for no memory once the scene exists.

### What happens

`World.step` allocates when an island falls asleep, wakes, joins another or splits, and it goes on doing so long after a scene has settled. `WorldDef.capacity` cannot prevent it.

The program below makes twelve boxes in three stacks on a floor, with `Capacity` given room to spare, and knocks one box every 240 steps so that its stack wakes and falls asleep again. It counts `std.perf.heap_allocs()` around each `step`, from step 600 on:

```
enable_sleep=true: 32 allocations in 10 of 5400 steps after step 600, the last in step 5282
enable_sleep=false: 11 allocations in 1 of 5400 steps after step 600, the last in step 5761
```

In a larger scene of ours (51 moving bodies, a ragdoll, pushes through 10,000 steps) it is 203 allocations in 92 of 9,400 steps, at most 8 in one step, the last 82 steps before the end.

```blood
namespace probe

priv fn run(sleep: bool) -> (u64, u64, u64) fails { bbox3d.WorldError } {
    let world = bbox3d.World.new(bbox3d.WorldDef {
        enable_sleep: sleep,
        capacity: bbox3d.Capacity { static_shape_count: 8, dynamic_shape_count: 64, static_body_count: 8, dynamic_body_count: 64, contact_count: 1024 },
    })?
    let ground = world.create_body(bbox3d.BodyDef { position: bbox3d.Pos.new(0.0, -1.0, 0.0) })?
    let _ = world.create_hull(ground, bbox3d.ShapeDef {}, bbox3d.Hull.from_box(30.0, 1.0, 30.0))?
    let tops: Vec<bbox3d.BodyId> = []
    for s in 0..3i32 {
        for k in 0..4i32 {
            let b = world.create_body(bbox3d.BodyDef { body_type: .Dynamic, position: bbox3d.Pos.new(4.0 * s.to_f32() - 4.0, 0.5 + 1.0 * k.to_f32(), 0.0) })?
            let _ = world.create_hull(b, bbox3d.ShapeDef { density: 1.0 }, bbox3d.Hull.from_cube(0.5))?
            if k == 3 { tops.push(b) }
        }
    }
    let asked: u64 = 0
    let steps_that_asked: u64 = 0
    let last: u64 = 0
    for tick in 0..6000u64 {
        if tick % 240 == 0 {
            let which = (tick / 240) % 3
            world.apply_linear_impulse_to_center(tops[which], bbox3d.Vec3.new(1.5, 0.0, 0.7), true)?
        }
        let before = std.perf.heap_allocs()
        world.step(1.0 / 60.0, 4)?
        let n = std.perf.heap_allocs() - before
        if tick >= 600 && n > 0 {
            asked += n
            steps_that_asked += 1
            last = tick
        }
    }
    (asked, steps_that_asked, last)
}

pub fn main() needs { std.sys.Stdio } {
    for sleep in [true, false] {
        try {
            let (asked, steps, last) = run(sleep)?
            std.sys.Stdio.eprintln("enable_sleep=$sleep: $asked allocations in $steps of 5400 steps after step 600, the last in step $last")
        } catch { _ => std.sys.Stdio.eprintln("enable_sleep=$sleep: the world refused") }
    }
}
```

Built with `blood build --release probe.main`, bbox3d added as the README says.

### Why, as far as I can read it

- `World.new` reserves from `Capacity` for the static and the awake set and for the body, shape and contact tables (`dynamics/world_life.blood`). There is no count for islands or for sleeping sets.
- Each island keeps its own lists (bodies, contacts, joints) and each sleeping set its own (sims, contacts, joints, islands). `try_sleep_island` reserves a new set's `sims` and `contacts` to the island's size (`dynamics/set_moves.blood`). A slot that is given back keeps its lists, but the room belongs to the slot, so the first larger island that lands in a slot grows it. While islands come and go, some slot keeps meeting its largest tenant so far.
- Every field of `World` is private, so a caller cannot reserve any of it.
- `load_state` builds the world again from the image, so whatever had grown is small again after a restore.

An allocation profile of the larger scene puts the allocations in `put_joint`, `try_sleep_island`, `link_contact`, `add_joint_link`, `merge_islands`, `split_island`, `lay_out_colors`, `add_contact_to_graph` and `move_contact`.

### What would help

A game with a fixed step wants to say "no allocation in a steady step" and have the compiler hold it (`@budget(max_heap_allocs: 0)` around the step). Either of these would allow it:

1. `Capacity` counts for islands and sleeping sets, with each slot's lists reserved to `dynamic_body_count` and `contact_count` when the world is made, or one shared arena for those lists.
2. The same room kept across `load_state`.

### What does Box3D do?

Not tried. Box3D uses its own arena and block allocators for these, so the comparison would be of its allocator's calls to the system, which I did not count.

### Versions

bbox3d v0.2.2 (768bfee), blood 0.0.24, macOS arm64 (M3).
