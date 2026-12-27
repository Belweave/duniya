Filed on 27 December 2026 as https://github.com/Joseluk/bbox3d/issues/7, from "What happens" down.

A request, not a bug: `World.collide_mover` without an allocation when the mover touches a mesh.

### What happens

`World.collide_mover` asks the heap for memory on every call in which the mover touches a triangle mesh. On a box it asks for none, and so do `cast_mover` and `cast_ray_closest` on either.

The program below stands a capsule on a flat mesh of 128 triangles and on a box, calls each of the three queries a thousand times, and counts `std.perf.heap_allocs()` around them:

```
standing on a mesh of 128 triangles: 1000 calls each: collide_mover 1000 allocations (1 planes a call), cast_mover 0, cast_ray_closest 0
standing on a box: 1000 calls each: collide_mover 0 allocations (1 planes a call), cast_mover 0, cast_ray_closest 0
half a metre above the mesh: 1000 calls each: collide_mover 0 allocations (0 planes a call), cast_mover 0, cast_ray_closest 0
mesh=1000 box=0
```

As far as I read it: `World.collide_mover` (`dynamics/mover_queries.blood`) starts an empty list, `let many: Vec<PlaneResult> = []`, for shapes that are not convex, and `Mesh.collide_mover` (`geometry/mesh_query.blood:234`) pushes each plane it finds into it. An empty list allocates at its first push and again each time it grows, up to `MAX_MOVER_PLANES`. A height field and a compound go the same way through `Geometry.mover_planes`; I did not measure them.

In a larger run, a character walking a level that is one mesh of 5,678 triangles (steps and a slope) for 10,000 steps, with up to five `collide_mover` calls a step: 12,803 allocations in 7,082 of the steps, at most 4 in one. The same character on a floor that is a box: 0. The counts were the same on an Apple M3 and on a Haswell.

### Why it matters

A game that wants a tick with no allocation calls the mover every tick for every character, and its levels are meshes. With this, the tick allocates whenever a character stands on the ground.

### What would help

Any one of these, whichever fits bbox3d best:

- the list kept in the world's scratch and cleared for each call, like the lists of a step;
- a fixed array of `MAX_MOVER_PLANES` planes inside the call;
- a variant of `collide_mover` that takes the caller's list.

### How to see it

Blood 0.0.24, a package with `Dep { name: "bbox3d", source: .Git { url: "https://github.com/Joseluk/bbox3d.git", tag: "v0.2.2", path: "pkg/bbox3d" }, caps: [.Scheduler] }` and `caps: [.Scheduler, .Stdio]`, then `blood build --release probe.main -o probe && ./probe`:

```blood
/// Counts the heap allocations of the mover's three queries (`collide_mover`, `cast_mover`,
/// `cast_ray_closest`) when the ground is a triangle mesh and when it is a box.
namespace probe

/// What one kind of ground costs a mover that stands on it.
struct Cost { planes: u64, collide: u64, cast: u64, ray: u64 }

priv const CALLS: u64 = 1000

priv fn measure(mesh: bool, above: f32) -> Cost fails { bbox3d.WorldError } {
    let world = bbox3d.World.new(bbox3d.WorldDef {})?
    let ground = world.create_body(bbox3d.BodyDef {})?
    if mesh {
        // Eight by eight cells of one metre: 128 triangles, flat, at y = 0.
        let .Some(grid) = bbox3d.Mesh.from_grid(8, 8, 1.0, 1, true) else { fail .InvalidInput }
        let _ = world.create_mesh(ground, bbox3d.ShapeDef {}, grid, bbox3d.Vec3.ONE)?
    } else {
        let _ = world.create_hull(ground, bbox3d.ShapeDef {}, bbox3d.Hull.from_offset_box(4.0, 0.5, 4.0, bbox3d.Vec3.new(0.0, -0.5, 0.0)))?
    }
    world.step(1.0 / 60.0, 4)?
    // A capsule 1.8 m tall. Its lowest point is `above` over the ground: just inside it, or well clear of it.
    let mover = bbox3d.Capsule { center1: bbox3d.Vec3.new(0.0, -0.5, 0.0), center2: bbox3d.Vec3.new(0.0, 0.5, 0.0), radius: 0.4 }
    let origin = bbox3d.Pos.new(0.3, 0.9 + above, 0.2)
    let filter = bbox3d.QueryFilter {}
    let planes: u64 = 0
    // Once before counting, so that anything that grows once has grown.
    world.collide_mover(origin, mover, filter, { _shape, found => true })?

    let a0 = std.perf.heap_allocs()
    for _ in 0..CALLS {
        world.collide_mover(origin, mover, filter, { _shape, found =>
            planes += found.len
            true
        })?
    }
    let a1 = std.perf.heap_allocs()
    let moved: f32 = 0.0
    for _ in 0..CALLS { moved += world.cast_mover(origin, mover, bbox3d.Vec3.new(0.05, -0.02, 0.0), filter, { _shape => true })? }
    let a2 = std.perf.heap_allocs()
    let hits: u64 = 0
    for _ in 0..CALLS { if world.cast_ray_closest(origin, bbox3d.Vec3.new(0.0, -1.5, 0.0), filter)? is .Some(_) { hits += 1 } }
    let a3 = std.perf.heap_allocs()
    // The results are used, so that no call is dropped as dead.
    if moved < 0.0 || hits > CALLS { fail .InvalidInput }
    Cost { planes: planes / CALLS, collide: a1 - a0, cast: a2 - a1, ray: a3 - a2 }
}

priv fn say(what: str, c: Cost) needs { std.sys.Stdio } {
    std.sys.Stdio.eprintln("$what: $CALLS calls each: collide_mover ${c.collide} allocations (${c.planes} planes a call), cast_mover ${c.cast}, cast_ray_closest ${c.ray}")
}

pub fn main() needs { std.sys.Stdio } {
    try {
        let on_mesh = measure(true, -0.002)?
        let on_box = measure(false, -0.002)?
        let over_mesh = measure(true, 0.5)?
        say("standing on a mesh of 128 triangles", on_mesh)
        say("standing on a box", on_box)
        say("half a metre above the mesh", over_mesh)
        std.sys.Stdio.eprintln("mesh=${on_mesh.collide} box=${on_box.collide}")
    } catch { _ => std.sys.Stdio.eprintln("the world refused a call") }
}
```

Not tried: what Box3D does here; a height field; a compound.

### Versions

bbox3d v0.2.2 (768bfee), blood 0.0.24 (store vintage #e480e909), macOS arm64 on an Apple M4.
