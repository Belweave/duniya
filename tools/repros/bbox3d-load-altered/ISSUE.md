Filed on 27 December 2026 as https://github.com/Joseluk/bbox3d/issues/9, from "What happens" down.

A request more than a bug, and possibly as meant: `load_state` could refuse a number that is not finite.

### What happens

`World.load_state` takes a saved state in which one float was overwritten with a NaN. For most float fields of a body nothing is wrong to see in the body's position, rotation or velocities after the load, and one step later the positions and velocities of the bodies are not finite.

The program below makes a floor and three boxes, steps 30 times, saves, and then for each of 24 fields: copies the saved bytes, writes `0x7FC00000` over that one field, loads the copy into a new world, reads every box, steps once and reads every box again. The fields are those of the world's settings and of the first awake body's `BodySim` and `BodyState`, at the places `recording/image_structs.blood` gives them.

```
a world of one floor and three boxes after 30 steps: 6145 bytes; the first awake body's sim is at byte 481, its state at byte 1241
nothing altered (byte 0): taken; after the load: all finite; one step later: all finite
world gravity.y (byte 20): taken; after the load: all finite; one step later: not finite: position linear_velocity angular_velocity of 3 of 3 boxes
world contact_hertz (byte 52): taken; after the load: all finite; one step later: all finite
sim transform.p.x (byte 481): taken; after the load: not finite: position of 1 of 3 boxes; one step later: all finite
sim transform.q.x (byte 493): taken; after the load: not finite: rotation of 1 of 3 boxes; one step later: all finite
sim center.x (byte 509): taken; after the load: all finite; one step later: not finite: position of 1 of 3 boxes
sim min_extent (byte 525): taken; after the load: all finite; one step later: all finite
sim max_extent.x (byte 529): taken; after the load: all finite; one step later: all finite
sim rotation0.x (byte 541): taken; after the load: all finite; one step later: all finite
sim center0.x (byte 557): taken; after the load: all finite; one step later: all finite
sim local_center.x (byte 569): taken; after the load: all finite; one step later: not finite: position of 1 of 3 boxes
sim force.x (byte 581): taken; after the load: all finite; one step later: not finite: position linear_velocity angular_velocity of 3 of 3 boxes
sim torque.x (byte 593): taken; after the load: all finite; one step later: not finite: position linear_velocity angular_velocity of 3 of 3 boxes
sim inv_mass (byte 605): taken; after the load: all finite; one step later: not finite: position linear_velocity angular_velocity of 3 of 3 boxes
sim inertia.cx.x (byte 609): taken; after the load: all finite; one step later: all finite
sim inv_inertia_local.cx.x (byte 645): taken; after the load: all finite; one step later: all finite
sim inv_inertia_world.cx.x (byte 681): taken; after the load: all finite; one step later: not finite: position linear_velocity angular_velocity of 3 of 3 boxes
sim linear_damping (byte 717): taken; after the load: all finite; one step later: not finite: position linear_velocity angular_velocity of 3 of 3 boxes
sim angular_damping (byte 721): taken; after the load: all finite; one step later: not finite: position linear_velocity angular_velocity of 3 of 3 boxes
sim gravity_scale (byte 725): taken; after the load: all finite; one step later: not finite: position linear_velocity angular_velocity of 3 of 3 boxes
sim body (an index) (byte 729): refused
state linear_velocity.x (byte 1241): taken; after the load: not finite: linear_velocity of 1 of 3 boxes; one step later: not finite: position linear_velocity angular_velocity of 3 of 3 boxes
state angular_velocity.x (byte 1257): taken; after the load: not finite: angular_velocity of 1 of 3 boxes; one step later: not finite: position linear_velocity angular_velocity of 3 of 3 boxes
state delta_position.x (byte 1273): taken; after the load: all finite; one step later: not finite: position of 1 of 3 boxes
state delta_rotation.x (byte 1289): taken; after the load: all finite; one step later: all finite
hidden=11
```

So:

- Every altered float was taken. The one index in the list (`sim body`) was refused, as it should be.
- Eleven fields show nothing in position, rotation or velocity after the load and give numbers that are not finite one step later: the world's `gravity`, and the sim's `center`, `local_center`, `force`, `torque`, `inv_mass`, `inv_inertia_world`, `linear_damping`, `angular_damping`, `gravity_scale`, and the state's `delta_position`.
- Eight of those can be read back by a caller who knows to ask (`World.gravity`, `body_world_center`, `body_local_center`, `body_inverse_mass`, `body_world_inverse_inertia`, `body_linear_damping`, `body_angular_damping`, `body_gravity_scale`). For `force`, `torque` and `delta_position` I found no call that reads them.
- From one box it reaches all three within the step, because they touch.
- Nothing crashed or hung: with five values (a NaN, both infinities, the largest float, `0xFFFFFFFF`) in each field and 300 steps after each load, every step returned and `find_fault` found nothing.

### How to see it

Blood 0.0.24, a package with `Dep { name: "bbox3d", source: .Git { url: "https://github.com/Joseluk/bbox3d.git", tag: "v0.2.2", path: "pkg/bbox3d" }, caps: [.Scheduler] }` and `caps: [.Scheduler, .Stdio]`, then `blood build --release probe.main -o probe && ./probe`:

```blood
namespace probe

/// One float of a saved state: what it is called and where it lies.
struct Field { name: str, at: u64 }

priv fn make() -> (bbox3d.World, Vec<bbox3d.BodyId>) fails { bbox3d.WorldError } {
    let world = bbox3d.World.new(bbox3d.WorldDef { enable_sleep: false })?
    let ground = world.create_body(bbox3d.BodyDef { position: bbox3d.Pos.new(0.0, -1.0, 0.0) })?
    let _ = world.create_hull(ground, bbox3d.ShapeDef {}, bbox3d.Hull.from_box(30.0, 1.0, 30.0))?
    let boxes: Vec<bbox3d.BodyId> = []
    for k in 0..3i32 {
        let b = world.create_body(bbox3d.BodyDef { body_type: .Dynamic, position: bbox3d.Pos.new(0.3 * k.to_f32(), 0.5 + 1.1 * k.to_f32(), 0.0) })?
        let _ = world.create_hull(b, bbox3d.ShapeDef { density: 1.0 }, bbox3d.Hull.from_cube(0.5))?
        boxes.push(b)
    }
    for _i in 0..30 { world.step(1.0 / 60.0, 4)? }
    (world, boxes)
}

/// Which numbers of the boxes are not finite, as the public calls give them, and of how many boxes.
priv fn not_finite(world: bbox3d.World, boxes: [bbox3d.BodyId]) -> str fails { bbox3d.WorldError } {
    let (position, rotation, linear, angular, count) = (false, false, false, false, 0u64)
    for b in boxes {
        let p = world.body_position(b)?
        let q = world.body_rotation(b)?
        let v = world.body_linear_velocity(b)?
        let a = world.body_angular_velocity(b)?
        let bad = [
            !(p.x.is_finite() && p.y.is_finite() && p.z.is_finite()), !(q.v.x.is_finite() && q.v.y.is_finite() && q.v.z.is_finite() && q.s.is_finite()),
            !(v.x.is_finite() && v.y.is_finite() && v.z.is_finite()), !(a.x.is_finite() && a.y.is_finite() && a.z.is_finite()),
        ]
        position = position || bad[0]
        rotation = rotation || bad[1]
        linear = linear || bad[2]
        angular = angular || bad[3]
        if bad[0] || bad[1] || bad[2] || bad[3] { count += 1 }
    }
    if count == 0 { return "all finite" }
    let out = "not finite:"
    if position { out.push(" position") }
    if rotation { out.push(" rotation") }
    if linear { out.push(" linear_velocity") }
    if angular { out.push(" angular_velocity") }
    out.push(" of $count of ${boxes.len} boxes")
    out
}

/// Where the sims and the states of the awake set (set 2) begin in an image.
priv fn awake_set(b: [u8]) -> (u64, u64) {
    let at: u64 = 16 + 97
    for _pool in 0..6 { at += 8 + 4 * std.bytes.load_u32_le(b, at + 4).to_u64() }
    let sets = std.bytes.load_u32_le(b, at).to_u64()
    at += 4
    let (sims_at, states_at) = (0u64, 0u64)
    for k in 0..sets {
        let sims = std.bytes.load_u32_le(b, at + 4).to_u64()
        if k == 2 { sims_at = at + 8 }
        at += 8 + 252 * sims
        let states = std.bytes.load_u32_le(b, at).to_u64()
        if k == 2 { states_at = at + 4 }
        at += 4 + 64 * states
        at += 4 + 460 * std.bytes.load_u32_le(b, at).to_u64()
        at += 4 + 4 * std.bytes.load_u32_le(b, at).to_u64()
        at += 4 + 4 * std.bytes.load_u32_le(b, at).to_u64()
    }
    (sims_at, states_at)
}

priv fn run() -> u64 needs { std.sys.Stdio } fails { bbox3d.WorldError } {
    let (world, boxes) = make()?
    let shapes = bbox3d.GeometryTable.new()
    let good = std.bytes.Bytes.new()
    world.save_state(mut shapes, mut good)
    let (sim, state) = awake_set(good.view_of())
    std.sys.Stdio.eprintln("a world of one floor and three boxes after 30 steps: ${good.len()} bytes; the first awake body's sim is at byte $sim, its state at byte $state")
    let fields: Vec<Field> = [
        Field { name: "nothing altered", at: 0 },
        Field { name: "world gravity.y", at: 16 + 4 },
        Field { name: "world contact_hertz", at: 16 + 36 },
        Field { name: "sim transform.p.x", at: sim },
        Field { name: "sim transform.q.x", at: sim + 12 },
        Field { name: "sim center.x", at: sim + 28 },
        Field { name: "sim min_extent", at: sim + 44 },
        Field { name: "sim max_extent.x", at: sim + 48 },
        Field { name: "sim rotation0.x", at: sim + 60 },
        Field { name: "sim center0.x", at: sim + 76 },
        Field { name: "sim local_center.x", at: sim + 88 },
        Field { name: "sim force.x", at: sim + 100 },
        Field { name: "sim torque.x", at: sim + 112 },
        Field { name: "sim inv_mass", at: sim + 124 },
        Field { name: "sim inertia.cx.x", at: sim + 128 },
        Field { name: "sim inv_inertia_local.cx.x", at: sim + 164 },
        Field { name: "sim inv_inertia_world.cx.x", at: sim + 200 },
        Field { name: "sim linear_damping", at: sim + 236 },
        Field { name: "sim angular_damping", at: sim + 240 },
        Field { name: "sim gravity_scale", at: sim + 244 },
        Field { name: "sim body (an index)", at: sim + 248 },
        Field { name: "state linear_velocity.x", at: state },
        Field { name: "state angular_velocity.x", at: state + 16 },
        Field { name: "state delta_position.x", at: state + 32 },
        Field { name: "state delta_rotation.x", at: state + 48 },
    ]
    let hidden: u64 = 0
    for f in fields {
        let bad = good.clone()
        if f.at > 0 { bad.put_u32_le(f.at, 0x7FC00000) }
        let other = bbox3d.World.new(bbox3d.WorldDef { enable_sleep: false })?
        if (try { other.load_state(mut shapes, bad.view_of())? }).is_err() {
            std.sys.Stdio.eprintln("${f.name} (byte ${f.at}): refused")
            continue
        }
        let at_once = not_finite(other, boxes)?
        other.step(1.0 / 60.0, 4)?
        let later = not_finite(other, boxes)?
        if at_once == "all finite" && later != "all finite" { hidden += 1 }
        std.sys.Stdio.eprintln("${f.name} (byte ${f.at}): taken; after the load: $at_once; one step later: $later")
    }
    hidden
}

pub fn main() needs { std.sys.Stdio } {
    try {
        let hidden = run()?
        std.sys.Stdio.eprintln("hidden=$hidden")
    } catch { _ => std.sys.Stdio.eprintln("the world refused a call") }
}
```

### What was expected

One of the two:

1. `load_state` fails with `RecordingError.Broken` when a float of the settings, a sim, a state (and, I would guess, a contact or a joint) is not finite. The reader already walks every one of these structs, and `Broken` is described as bytes that "say something that cannot be".
2. Or the doc of `load_state` says that it checks what a world is made of and not its numbers, so that a caller who takes states from a file or from the network knows to add a check of its own.

Why this may be as meant: the test "a snapshot that was spoiled is refused, or is a world that can be used" writes `0x7FC00000` at random places and asks only that the world that was taken can be stepped, and by that measure every world above can be used. Why I report it all the same: every other public call that takes a number refuses one that is not finite (`BodyDef.is_valid`, `set_gravity`, `apply_force`, ...), so `load_state` is the one way such a number gets into a world, and it then shows a step later in other bodies than the one that was altered.

What I do here meanwhile: a checksum of my own in front of the saved bytes.

Not tried: what Box3D does with the same bytes; contacts, joints and the trees of the broad phase; a body that sleeps.

### Versions

bbox3d v0.2.2 (768bfee), blood 0.0.24 (store vintage #e480e909), Linux x86_64.
