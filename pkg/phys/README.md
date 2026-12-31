# phys: the bbox3d adapter

A physics world behind handles. The rest of the engine names bodies by `phys.Body` (a
`core.Handle` in a wrapper) and holds positions as `phys.Vec3`; it never imports bbox3d.

- A world steps **on the calling thread only**, by decision (D-179). bbox3d's `step_threads` gives the same bits through `phys`, but
  begins to pay at about 1,500 awake bodies, and a game can have 188 loose ones.
- **It knows no game.** How high a step is, how steep is too steep, what a layer means, what a hit
  does: fields of a definition with a plain default for a test room, set by whoever makes the thing.
- `caps: [.Scheduler]`, and only because bbox3d's own package declares it: Blood refuses the
  dependency without the grant, on the `Dep` and on this package. So every package above `phys` passes it on.
  Nothing here names `std.tasks`.
- `phys` keeps no state of its own beside bbox3d's. A handle *is* bbox3d's id, so going back to a
  saved state brings back every handle exactly as bbox3d brings back its ids.

Run its checks from the repository root:

```sh
BLOOD_NO_VERDICT_CACHE=1 blood test pkg/phys     # 52 tests
python3 pkg/phys/tools/plant.py                  # 74 planted faults, each caught by the test named for it
```

## A world, bodies, shapes

```blood
let w = phys.World.new(phys.WorldDef {})?                       // gravity (0, -10, 0), sleeping on

let floor = w.add_body(phys.BodyDef { position: phys.Vec3.new(0.0, -0.5, 0.0), name: "floor" })?
let _ = w.add_box(floor, phys.Vec3.new(12.0, 0.5, 12.0), phys.Material {})?     // half-widths

let crate = w.add_body(phys.BodyDef { kind: .Dynamic, position: phys.Vec3.new(0.0, 2.0, 0.0), name: "crate" })?
let _ = w.add_box(crate, phys.Vec3.new(0.3, 0.3, 0.3), phys.Material { density: 300.0 })?

for _ in 0..90 { w.step(1.0 / 60.0, 4)? }                       // seconds, and bbox3d's sub-steps
let at = w.position(crate)?                                     // a phys.Vec3
```

| Name | What it is | Example |
|---|---|---|
| `WorldDef` | gravity, `sleep`, `number`, room to make at the start, `events` (the most told of one step), `hit_speed` (from how fast a contact that goes on is told again) | `phys.WorldDef { sleep: false }` |
| `World.new(def)` | an empty world | above |
| `BodyDef` | `kind` (`.Fixed`, `.Kinematic`, `.Dynamic`), position, rotation, two velocities, two dampings, `name` | above |
| `World.add_body(def)` | a body without shapes; gives its `Body`. Between any two steps: `linear_velocity` in the definition makes it a thing thrown | above |
| `World.remove_body(b)` | removes it with its shapes and joints; its handle is stale from then on | `w.remove_body(crate)?` |
| `Material` | `density` (kg/m³), `friction`, `restitution`, `layers` it is in, `hits` (the layers it collides with), `sensor`, `tells` (its contacts are told) | `phys.Material { density: 400.0, tells: true }` |
| `World.add_box(b, half, m)` | a box around the body's origin | above |
| `World.add_box_at(b, half, middle, turned, m)` | a box beside the origin, turned: several make one body of many parts | `w.add_box_at(stairs, half, at, phys.Quat {}, m)?` |
| `World.add_mesh(b, points, triangles, m)` | the ground of a level: three places in `points` a triangle, the front to whoever sees them turn left. Only on a body that is not loose (`.NotStatic`). It stops what comes from its front only | `w.add_mesh(ground, points.view_of(), triangles.view_of(), phys.Material {})?` |
| `World.add_hull(b, points, m)` | the solid that a skin drawn tight over the points would hold, on any body: the shape of a thing that somebody brought. It has no hollows and at most `HULL_CORNERS` corners (44); those that matter least are left out. `.Invalid` if it is nowhere as thick as 5 mm, or as a thousandth of its length. It asks for memory | `w.add_hull(rock, points.view_of(), phys.Material { density: 2600.0 })?` |
| `World.add_sphere(b, radius, m)` | a ball around the origin | `w.add_sphere(ball, 0.25, phys.Material {})?` |
| `World.add_capsule(b, from, to, radius, m)` | a capsule between two points counted from the origin | `w.add_capsule(arm, phys.Vec3.new(-0.3, 0.0, 0.0), phys.Vec3.new(0.3, 0.0, 0.0), 0.05, m)?` |
| `BallJoint`, `World.join_ball(j)` | two bodies turn about a point; a cone and a twist limit | `w.join_ball(phys.BallJoint { a: torso, b: head, frame_a: fa, frame_b: fb, limit_cone: true, cone: 0.6 })?` |
| `HingeJoint`, `World.join_hinge(j)` | two bodies turn about the z axis of the joint's frames | `w.join_hinge(phys.HingeJoint { a: thigh, b: shin, frame_a: fa, frame_b: fb, limit: true, lower: -0.1, upper: 2.2 })?` |
| `Frame` | where a joint sits on a body, from its origin, and how it is turned | `phys.Frame { at: phys.Vec3.new(0.0, 0.2, 0.0) }` |
| `Vec3`, `Quat` | plain data; `Vec3.new`, `add`, `sub`, `scale`, `dot`, `length_squared` | `a.sub(b).scale(0.5)` |
| `Quat.about(axis, radians)` | a turn about a unit axis, with `core.maths`' sine and cosine | `phys.Quat.about(phys.Vec3.new(0.0, 0.0, 1.0), 0.3)` |

## Reading and changing

| Name | Gives or does | Example |
|---|---|---|
| `World.bodies()` | every body, by bbox3d's index, lowest first | `for b in w.bodies() { .. }` |
| `World.holds(b)` | whether the handle names a body of this world | `if w.holds(target) { .. }` |
| `position`, `rotation`, `linear_velocity`, `angular_velocity` | of a body | `w.linear_velocity(crate)?` |
| `mass`, `kind`, `is_awake`, `name` | of a body. `name` copies text: for tools, not for a tick | `w.mass(crate)?` |
| `World.body_of_shape(s)` | the body a shape belongs to | `w.body_of_shape(hit.shape)?` |
| `awake_bodies()`, `awake_contacts()` | how busy the world is | `w.awake_bodies()` |
| `World.set_pose(b, position, rotation)` | puts a body somewhere; its velocity stays. **A sleeping body stays asleep**, in the air too, until something touches it: bbox3d's rule, and what the committed tapes replay through | `w.set_pose(crate, there, w.rotation(crate)?)?` |
| `World.move_to(b, position, rotation)` | `set_pose`, and the body is awake after it: a body put in the air falls | `w.move_to(crate, there, w.rotation(crate)?)?` |
| `World.wake(b)` | wakes a sleeping body and the island it sleeps in; nothing changes if it is awake, or is not dynamic | `w.wake(crate)?` |
| `World.set_linear_velocity(b, v)` | | `w.set_linear_velocity(crate, phys.Vec3 {})?` |
| `World.set_angular_velocity(b, v)` | radians a second, about each axis | `w.set_angular_velocity(crate, phys.Vec3 {})?` |
| `World.set_target(b, position, rotation, dt)` | gives a kinematic body the velocities that take it there in the next step. Call it before every step; `.NotKinematic` for another kind | `w.set_target(lift, next, phys.Quat {}, 1.0 / 60.0)?` |
| `World.set_kind(b, kind)` | fixed, kinematic or loose from the next step on; made loose it is awake and falls | `w.set_kind(beam, .Dynamic)?` |
| `World.set_tells(b, on)` | whether what meets the body from now on is told (`Material.tells` of every shape it has) | `w.set_tells(crate, true)?` |
| `World.push(b, impulse)` | an impulse through the centre of mass; wakes the body | `w.push(crate, phys.Vec3.new(0.0, 80.0, 0.0))?` |
| `World.push_at(b, impulse, point)` | an impulse at a point of the world, which also turns it | `w.push_at(crate, j, hit.point)?` |
| `World.join(j)`, `Join`, `.unjoin`, `.joint_now`, `.run_joint`, `.aim_joint` | a joint that comes and goes while a world runs: a weld, a hinge, a ball, a slide, a rod or a rope, a wheel; its motor; where it is to be. It lies in the state | `w.join(phys.Join { kind: .Rod, a: hook, b: load, limited: true, high: 4.0, rest: 4.0 })?` |
| `World.weight(b)`, `.set_weight(b, m)` | kilograms, where their middle is, how hard it is to turn | `w.set_weight(lorry, phys.Weight { kg: 18000.0, middle: low, heft })?` |
| `World.force(b, force, torque)` | newtons that act through the whole of the next step | `w.force(kart, up, phys.Vec3 {})?` |
| `World.twist(b, impulse)` | an impulse that only turns the body | `w.twist(crate, phys.Vec3.new(0.0, 2.0, 0.0))?` |

Every call that can be refused fails with `phys.Refusal`: `.Stale` (the handle names nothing: never
issued, removed, or of a world with another number), `.Invalid` (a number is not finite, a rotation
is not a unit quaternion), `.TooManyShapes`, `.NotStatic`, `.WrongJoint`, `.NotKinematic`. bbox3d refuses a number
that is not finite at every call that takes one.

## Questions

They change nothing, ask for no memory, and never find a sensor.

```blood
let who = phys.Asking { layers: SIGHT, but: me, loose: false }          // SIGHT is the game's own bit
let hit = w.ray_to(eye, phys.Vec3.new(0.0, 0.0, 20.0), who)?             // Option<phys.RayHit>
let room = w.cast_sphere(head, 0.2, arm, who)?                           // how far back a camera can go: hit.fraction
```

| Name | Gives |
|---|---|
| `Asking { layers, but, loose }` | which shapes a question is about: in one of these layers, not those of body `but`, not those of loose bodies if `loose: false` |
| `World.ray(from, along)`, `ray_to(from, along, who)` | the first thing a ray hits, but for what it begins in: `Option<RayHit>` with `shape`, `point`, `normal`, `fraction` |
| `World.cast_sphere(from, radius, along, who)` | the first thing a moving ball meets. One that begins in something has met it at `fraction` 0 |
| `World.touched_by(mover, layers, sensors, f)` | tells `f` of every shape the mover's capsule is in, or of every sensor |

## What happened in a step

```blood
w.step(dt, 4)?
for c in w.contacts() { if c.speed > 3.0 { .. } }       // a, b, shape_a, shape_b, point, normal, impulse, speed, began
for x in w.crossings() { if x.entered { .. } }          // sensor, sensor_body, visitor, body, entered
```

- A contact is told if one of its two shapes `tells`: once when they meet (`began`), and again
  whenever they hit faster than `WorldDef.hit_speed`. The body with the lower index is `a`.
- They are ordered by the bodies, then by the shapes; crossings by the sensor, then the visitor,
  going out first. The order says nothing of how bbox3d did the step.
- At most `WorldDef.events` of each; `World.events_missed()` counts the rest.
- They are no state. `load_state` leaves none, and so does `World.clear_events()`.
- A mover is no body: it makes no contact and no sensor of bbox3d sees it. `touched_by` is for that.

## Water, or anything like it

`World.float_in(low, high, fluid, layers)` lets every loose body in the box float in the next step,
with the surface at `high.y`; call it before each. `phys.Fluid` has `density`, `flow`, `linear_drag`
and `angular_drag`. `World.wake_in(low, high, layers)` wakes what sleeps in a box, for a surface
that moved. Where the box is and why it moves is `sim`'s and the game's.

## Handles

`Body`, `Shape` and `Joint` each wrap a `core.Handle`. Its `index` is bbox3d's index; its
`generation` is the world's number and bbox3d's generation in one word, plus one, so 0 stays
"none". `phys.Body.none()` names nothing and every call refuses it. A world's number is at most
`phys.MAX_WORLD_NUMBER`.

## Save and load

```blood
let saved = std.bytes.Bytes.new()
w.save_state(mut saved)                 // between two steps
for _ in 0..150 { w.step(dt, 4)? }
w.load_state(saved.view_of())?          // the world that was saved, to the byte, with its handles
```

| Name | What | Fails with |
|---|---|---|
| `World.save_state(mut out)` | appends `DUNPHYS2`, a length, an `xxh64` of bbox3d's snapshot, how many hulls and meshes the world's shapes are made of and a hash of those, then the snapshot | |
| `World.load_state(data)` | makes the world the one that was saved, whatever is in it now. If it fails nothing has changed | `BadState.NotAState`, `.OtherVersion`, `.Broken`, `.OtherShapes` |
| `World.shapes()`, `World.has_shapes(s)` | `phys.Shapes { count, hash }`: what the shapes are made of; whether they begin with these | |
| `World.know_shapes_of(mut other)` | lets a world load `other`'s states whatever `other` has made since both were built. Load one right after | |
| `World.save_shapes(mut out)`, `World.load_shapes(data)` | the same for a copy in another process: the bytes there, taken in here | `copy.load_shapes(bytes)?` |
| `World.list_shapes()` | gives new shapes their numbers now. `step` and `remove_body` do it; call it at the end of a tick that may have made shapes after its step | |
| `World.save_whole(mut out)` | the state and what the shapes are made of: for another process or another day | |
| `World.from_whole(data)` | the world `save_whole` wrote | `BadState` |
| `World.find_nan()` | the first float that is not a number among the positions, rotations and velocities of the bodies that can move: `Option<NanAt>` with `body`, `index`, `field` such as `linear_velocity.y` | `Refusal` |

**Bytes that were changed are refused by the hash in the header**, before bbox3d reads one. bbox3d checks the shape of what it
reads and not its numbers: a snapshot with a hundred bytes overwritten by `FF` was taken, looked sound through every call,
and a step later a body's angular velocity was not a number. Between ticks a `save_state` asks for memory about 30 times.

**What a shape is made of is written out once**, when it is new, and not for every state: `World` keeps the number of each hull and mesh (`vendor/patches/bbox3d.patch`), so a ground of
320,000 triangles costs a state 4 µs and not 9.7 ms. A fixed body still costs one its 690 bytes and about 0.15 µs each time (x86-64 Linux, `sim.costs.main`).

**A state is refused by a world whose shapes are made of other things.** bbox3d's snapshot names a
hull or a mesh by its number in a table and does not hold it. The header says what the table was,
so a state is loaded by the same world, one built by the same calls, or one that was told; every
other says `.OtherShapes`. A hull made of points is told from another by all its corners. Balls and capsules are in the state itself.

Shapes get their numbers at fixed moments of a tick, not when somebody saves, so a world that was
saved more often has the same bytes. A shape made between two ticks, beside the simulation, gets
its number at the next save or step, whichever is first: make shapes in a tick.

## The mover

A character that is not a body of bbox3d: an upright capsule that asks the world what it meets.
`Mover` is where it is (`half_height`, `radius`, `pos`, `vel`, `on_ground`, `ground`, ..); `Gait` is
how it goes, and is the game's. Both are plain data. A tick of a mover comes **after** the step,
which has just moved its ground:

```blood
w.step(dt, 4)?
let yaw = m.carry(w, gait.stops_at)?            // with its ground: along, and round its axis
m.vel = phys.Vec3.new(5.0, 0.0, 0.0)            // on the ground it is counted from the ground, and level
if !m.on_ground { m.vel.y = m.vel.y - gait.gravity * dt }
let went = m.travel(mut w, dt, gait)?           // moves, steps, slides, pushes, and is put onto its ground
```

| `Gait` | Default (a test room's) | What |
|---|---|---|
| `step_up`, `step_down` | 0.35 m, 0.35 m | the highest edge it walks up onto; how far down the ground may be for it to walk down and not fall |
| `slope` | 0.785 rad | the steepest ground it stands on; on steeper it slides |
| `perch` | 0.6 of its radius | how far from its middle an edge still holds it with nothing under it |
| `slide_friction` | 0.2 | what holds it back as it slides, as a part of its weight on the ground. More than the tangent of a steep slope: it creeps |
| `gravity` | 10 m/s² | its own fall |
| `mass` | 80 kg | the most it weighs against what it pushes |
| `steps_on_loose` | no | whether it steps up onto loose bodies, or pushes them |
| `keeps_ground_velocity` | yes | whether it takes its ground's velocity with it when it leaves |
| `stops_at` | all | the layers that stop it and hold it |

| Name | Does |
|---|---|
| `Mover.carry(w, stops_at)` | moves it as its ground has moved since it was put onto it; a wall in the way holds it. Gives how far the ground turned it, in radians |
| `Mover.travel(mut w, dt, gait)` | one tick of moving. Gives `Travelled { pushes, landed, landing_speed, left }`. Asks for no memory on hulls, balls and capsules; on a mesh bbox3d does ([bbox3d#7](https://github.com/Joseluk/bbox3d/issues/7)) |
| `Mover.leave_ground(w, keep)` | it is in the air from now on, with its ground's velocity if `keep`: for a jump |
| `Mover.ground_velocity(w)`, `world_velocity(w)` | of the point of ground under it; its own in the world |

**Fixed things win**: when a loose body and a fixed one leave the mover no place between them, the
loose one gives way, so a crate on a walker's head does not press it into the floor.

## Memory in a step

bbox3d's step asks for memory when islands fall asleep, wake, join or split, and `phys` cannot
reserve for it. With `WorldDef { sleep: false }` it asks for none once its lists have grown. The
first step after a hull or mesh of something new also writes it into the world's table, which costs
what a `save_state` does; making a box asks 10 times ([bbox3d#8](https://github.com/Joseluk/bbox3d/issues/8)), and `set_kind` a few.

**Why it never stops with sleeping on.** bbox3d keeps lists for every island and every sleeping set. A slot that is given back
keeps its lists, but the room belongs to the slot, so the first larger island that lands in it grows them; while islands come
and go, some slot is always meeting its largest tenant yet. In 9,400 ticks of the test room that was some 200 requests in 92
ticks, at most 8 in one, and two more inside a push: **`push` wakes the island its body sleeps in, and waking asks for
memory.** `WorldDef` can reserve bodies, shapes and contacts and has nothing for islands. `load_state` builds the world anew, so what had
grown is small again after every rewind.

**With sleeping off** islands join and never split, so the lists reach their largest and stay. How many ticks that takes is the
tape's to say, and it is no guarantee. It costs every body awake: a mean of 51 awake bodies in the test room against 22.

## What it does not do

- A mover's weight does not press on a loose body it stands on; it only pushes what it leans on. A body much heavier than
  the mover still presses it down.
- A mover wedged between two slopes that are both too steep is in the air, and so cannot jump.
- Nothing says that moving ground squeezes a mover against a ceiling, nor that a platform comes down on it. The fixed thing
  holds it, and it is inside the moving one.
- A body only partly over a box of water floats as if all of it were in.
- A mesh is one-sided, and two meshes do not touch.
- `find_nan` reads thirteen floats of a body that is not fixed, and nothing of a fixed one: no step writes to it. Contact points, impulses, joints and sleep timers are not read: no call of bbox3d gives them.

## `phys.testworld`

Test content, not engine: a room (a walled floor, obstacles, forty loose bodies, a
ragdoll) built through the calls above. `phys.testworld.build(mut w)` gives a `Room` with
`moving` (the fifty-one dynamic bodies) and `head`. The tests of `phys` and `sim` and the headless
program of `sim` use it.
