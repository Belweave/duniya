Filed on 27 December 2026 as https://github.com/Joseluk/bbox3d/issues/8, from "What happens" down.

A request, not a bug: a body with a hull made in a running world without an allocation, when the world has that hull already.

### What happens

`World.create_hull` asks the heap for memory each time, also when the caller keeps one `Hull` for all its boxes and another shape in the world has that very hull. A ball or a capsule costs nothing.

The program below makes a body with a box on it, lets it fly for five steps and removes it, 200 times, in four ways, and counts `std.perf.heap_allocs()`:

```
a box, its hull made each time: 24 allocations to make the hull, 14 to make the body and its shape, 0 to remove it
a box, one hull kept by the caller: 0 allocations to make the hull, 14 to make the body and its shape, 0 to remove it
a box, one hull kept, and another body in the world has it too: 0 allocations to make the hull, 10 to make the body and its shape, 0 to remove it
a ball: 0 allocations to make the hull, 0 to make the body and its shape, 0 to remove it
each=38 kept=14 shared=10 ball=0
```

Three costs, as far as I read them:

- **24** are `Hull.from_box`, and are the caller's to avoid by keeping the hull. Nothing to ask there.
- **14** when no shape in the world has the hull: `SharedTable.add` (`core/shared_table.blood`) copies it in. The last shape to go takes the copy along, so a game that throws a box, removes it and throws the next pays this every time.
- **10** when a shape in the world has it already: `SharedTable.add` asks `Hull.same` (`geometry/hull.blood:254`), which writes both hulls into two new `Bytes` and compares the bytes. `Mesh.same` does the same for meshes.

In a larger run, 200 bodies thrown into a scene over 10,000 steps and removed when they fell asleep, a third of them boxes with the hull made each time: 2,176 allocations in 71 of the last 9,400 steps, at most 38 in one. The counts were the same on an Apple M3 and on a Haswell.

### Why it matters

Things thrown, dropped or broken off are made while the game runs, most of them boxes or other hulls from a small set of kinds. A game that wants a tick with no allocation can have that today only if everything made mid-game is a ball or a capsule.

### What would help

- `Hull.same` comparing the two hulls in place, field by field and list by list, without writing them out. That alone brings the third line to 0.
- A way to keep a hull in the world while no shape has it: a use that the caller holds and gives back, or a handle from the world that `create_hull` can take. That brings the second line to 0 without a body that is only there to hold the hull.

What a caller can do today: keep the `Hull` (38 to 14), and keep one body with it somewhere in the world (14 to 10).

### How to see it

Blood 0.0.24, a package with `Dep { name: "bbox3d", source: .Git { url: "https://github.com/Joseluk/bbox3d.git", tag: "v0.2.2", path: "pkg/bbox3d" }, caps: [.Scheduler] }` and `caps: [.Scheduler, .Stdio]`, then `blood build --release probe.main -o probe && ./probe`:

```blood
/// What it costs to make a body with a box on it while a world runs, and to remove it again:
/// with the box's hull made for each body, with one hull kept by the caller, with one kept and
/// another body in the world that has the same hull, and with a ball for comparison.
namespace probe

priv const BODIES: u64 = 200

@derive(Copy, Eq)
enum How { HullEachTime, HullKept, HullKeptAndShared, Ball }

/// Allocations for each body made and for each removed, on average.
struct Cost { made: u64, hull: u64, removed: u64 }

priv fn measure(how: How) -> Cost fails { bbox3d.WorldError } {
    let world = bbox3d.World.new(bbox3d.WorldDef { capacity: bbox3d.Capacity { static_shape_count: 8, dynamic_shape_count: 64, static_body_count: 8, dynamic_body_count: 64, contact_count: 1024 } })?
    let ground = world.create_body(bbox3d.BodyDef { position: bbox3d.Pos.new(0.0, -1.0, 0.0) })?
    let _ = world.create_hull(ground, bbox3d.ShapeDef {}, bbox3d.Hull.from_box(30.0, 1.0, 30.0))?
    let kept = bbox3d.Hull.from_box(0.2, 0.12, 0.1)
    if how == How.HullKeptAndShared {
        // One body that stays, far away, with the same hull: the world then has that hull all the time.
        let stays = world.create_body(bbox3d.BodyDef { position: bbox3d.Pos.new(25.0, 1.0, 25.0) })?
        let _ = world.create_hull(stays, bbox3d.ShapeDef {}, kept)?
    }
    let def = bbox3d.ShapeDef { density: 600.0 }
    let made: u64 = 0
    let hull: u64 = 0
    let removed: u64 = 0
    // Ten are made and removed before counting, so that every list that grows once has grown.
    for i in 0..BODIES + 10 {
        let counted = i >= 10
        let a0 = std.perf.heap_allocs()
        let fresh = if how == How.HullEachTime { bbox3d.Hull.from_box(0.2, 0.12, 0.1) } else { bbox3d.Hull {} }
        let a1 = std.perf.heap_allocs()
        let b = world.create_body(bbox3d.BodyDef { body_type: .Dynamic, position: bbox3d.Pos.new(0.0, 2.0, 0.0), linear_velocity: bbox3d.Vec3.new(3.0, 2.0, 1.0) })?
        let _ = match how {
            .HullEachTime => world.create_hull(b, def, fresh)?,
            .HullKept | .HullKeptAndShared => world.create_hull(b, def, kept)?,
            .Ball => world.create_sphere(b, def, bbox3d.Sphere { radius: 0.15 })?,
        }
        let a2 = std.perf.heap_allocs()
        // It flies for a few steps and is removed before the next one is made.
        for _ in 0..5 { world.step(1.0 / 60.0, 4)? }
        let a3 = std.perf.heap_allocs()
        world.destroy_body(b)?
        let a4 = std.perf.heap_allocs()
        if counted {
            hull += a1 - a0
            made += a2 - a1
            removed += a4 - a3
        }
    }
    Cost { made: made / BODIES, hull: hull / BODIES, removed: removed / BODIES }
}

priv fn say(what: str, c: Cost) needs { std.sys.Stdio } {
    std.sys.Stdio.eprintln("$what: ${c.hull} allocations to make the hull, ${c.made} to make the body and its shape, ${c.removed} to remove it")
}

pub fn main() needs { std.sys.Stdio } {
    try {
        let each = measure(.HullEachTime)?
        let kept = measure(.HullKept)?
        let shared = measure(.HullKeptAndShared)?
        let ball = measure(.Ball)?
        say("a box, its hull made each time", each)
        say("a box, one hull kept by the caller", kept)
        say("a box, one hull kept, and another body in the world has it too", shared)
        say("a ball", ball)
        std.sys.Stdio.eprintln("each=${each.hull + each.made} kept=${kept.made} shared=${shared.made} ball=${ball.made}")
    } catch { _ => std.sys.Stdio.eprintln("the world refused a call") }
}
```

Not tried: what Box3D does here; `create_transformed_hull`, which makes a new hull by its nature; meshes and compounds made mid-run.

### Versions

bbox3d v0.2.2 (768bfee), blood 0.0.24 (store vintage #e480e909), macOS arm64 on an Apple M4.
