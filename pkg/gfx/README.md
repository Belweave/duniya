# gfx

Two renderers that share a camera and nothing else. Both take plain data and know nothing of the simulation, physics
or bbox3d, and nothing above `gfx` names bgpu.

- **The small one**, `render(scene, size)`: simple shapes under one sun, drawn to a **picture** of colour, depth and
  ids, dot for dot the same each time. Tools and senses look at the world with it. It is the first half of this page.
- **The deferred frame**, `Frames.draw(frame)`: meshes, materials, many lamps, shadows, fog, a wet mirror, glass, rain,
  and an upscale over time, as [chapter 13](../../docs/design/13-rendering.md) sets out. It is [the second half](#the-deferred-frame).

Every name below is public; each has one example.

## Try it

```sh
pkg/gfx/tools/look.sh                    # draws the test scene off screen, writes pkg/gfx/out/look*.png, prints one line
pkg/gfx/tools/look.sh --fault no-light   # the planted fault: prints check=FAIL-black, exits 3
BLOOD_NO_VERDICT_CACHE=1 blood test pkg/gfx
python3 pkg/gfx/tools/plant.py           # plants each fault in turn and shows the named test catching it (in a scratch copy only)
pkg/gfx/tools/frame.sh                   # the deferred frame: pictures with each part left out, and milliseconds by part
pkg/gfx/tools/weigh.sh                   # what each part of the picture moves and holds, counted
pkg/gfx/tools/frame.sh --film            # its silent films, for a person to judge ghosting, shimmer and rain
```

`look.sh` prints: `look size=960x600 hash=b3:… check=ok | luma … | depth=…m instances_seen=5/5 | chip="…" | files`.

## A scene

```blood
let scene = gfx.Scene {
    camera: gfx.Camera { eye: gfx.v3(7.0, 5.0, 10.0), target: gfx.v3(0.0, 0.8, 0.0) }
    sun: gfx.Sun { towards: gfx.v3(0.45, 0.8, 0.35), colour: gfx.rgb(2.2, 2.1, 1.9) }
    ambient: gfx.rgb(0.22, 0.26, 0.34)
    sky: gfx.rgb(0.32, 0.5, 0.85)
    instances: [
        gfx.Instance { shape: .Ground, position: gfx.v3(0.0, 0.0, 0.0), colour: gfx.rgb(0.5, 0.55, 0.45), id: 1 },
        gfx.Instance { shape: .Box(gfx.v3(0.5, 0.5, 0.5)), position: gfx.v3(0.0, 0.5, 0.0), colour: gfx.rgb(0.8, 0.2, 0.2), id: 2 },
    ]
}
```

| Name | What it is | Example |
|---|---|---|
| `V3`, `v3` | Three `f32`. Metres, y up. `add sub scale dot cross length unit`. | `gfx.v3(1.0, 0.0, 0.0).cross(gfx.v3(0.0, 1.0, 0.0))` |
| `Quat` | A rotation. `Quat.none()`, `Quat.about(axis, angle)`, `a.then(b)`, `q.turn(v)`, `q.back()`. | `gfx.Quat.about(gfx.v3(0.0, 1.0, 0.0), 0.6)` |
| `m4_mul`, `m4_point` | 4×4 matrices as `[f32; 16]`, columns first. | `gfx.m4_point(lens.view_proj(), p)` |
| `Colour`, `rgb` | Linear light, not sRGB bytes; may exceed 1. `c.scale(k)`. | `gfx.rgb(2.2, 2.1, 1.9)` |
| `Size` | A picture's width and height in dots. `size.dots()`. | `gfx.Size { width: 960, height: 600 }` |
| `Camera` | `eye`, `target`, `up` (default y), `fov_y` (default 60°, radians), `near` 0.1, `far` 200, `exposure` 1. | above |
| `Sun` | `towards` (from the ground to the sun), `colour`, `shadows` (default true). | above |
| `Shape` | `.Box(half extents)`, `.Sphere(radius)`, `.Capsule { radius, half_height }` (along its own y), `.Ground`. | `.Capsule { radius: 0.45, half_height: 0.55 }` |
| `Instance` | A shape with `position`, `rotation` (default none), `colour`, and an `id` you choose. | above |
| `NOTHING` | The id of a dot where no instance is: `0xFFFF_FFFF`. Do not give it to an instance. | `if id == gfx.NOTHING { .. }` |
| `Scene` | The whole of it. `scene.without_light()` puts every light out (the planted fault). | above |
| `test_scene(turn)` | The scene `look.sh` draws: ground, box, ball, capsule, slab; the box turned by `turn` radians. | `gfx.test_scene(0.6)` |
| `TEST_GROUND` … `TEST_SLAB` | The ids in it: 1 to 5. | `p.dots_of(gfx.TEST_BALL)` |

`.Ground` is a plane through its position, facing its rotated y axis, drawn as far as the camera sees, with
squares of one metre that stay where the instance is. It takes shadows and throws none.

## Drawing

```blood
// In a main or a test: the real chip, off screen. Nothing else in the program names bgpu.
provide { std.Unsafe } { provide { gfx.Below, gfx.Gpu.Bgpu(gfx.Target.OffScreen) } {
    let picture = gfx.render(scene, gfx.Size { width: 960, height: 600 })?
    std.sys.Fs.write("look.png", picture.colour_png())?
} }
```

What stands by the thousand and is a simpler mesh further away is one thing, not one for each mesh: `gfx.Thing { solid: near, far: 20.0, then: [.Some(gfx.Step { solid: middle, far: 60.0 }), .Some(gfx.Step { solid: distant, far: 200.0 }), .None], .. }`. It costs one record on the chip, and is always seen as exactly one of them.

| Name | What it is | Example |
|---|---|---|
| `Gpu` | The service. Code that draws writes `needs { gfx.Gpu }`. Ops: `chip()`, `draw`, `present`, `present_and_read`. | `gfx.Gpu.chip()` → `Apple M3 (Metal)` |
| `Gpu.Bgpu(target)` | The real layer, on bgpu. Making it fails with `GpuError` naming the missing adapter. | above |
| `Target` | `.OffScreen`, or `.Window(handle)`, which `host.Window.target()` gives. | `gfx.Target.OffScreen` |
| `Below` | What `Gpu.Bgpu` needs under it; provide it in the same `provide`. | above |
| `Gpu.TestBox` | A `Gpu` with no chip: every dot one grey (`64 + first id % 128`). For tests around a renderer. | `provide { gfx.Gpu.TestBox } { .. }` |
| `render(scene, size)` | Draws off screen: a `Picture`. | above |
| `show(scene, size)` | Draws to the window and shows it at the next refresh: `.Presented` or `.Skipped`. | `gfx.show(scene, size)?` |
| `show_and_read(scene, size)` | The same, and gives back the RGBA bytes the window was given. Slower. | `gfx.show_and_read(scene, size)?` |
| `Shown` | `.Presented`, or `.Skipped` when the window could not take a frame just now. | |
| `GpuError` | `why: str`. Every failure of this package. | `catch { gfx.GpuError { why } => .. }` |
| `pack(scene, size)` | The bytes a `Gpu` layer is given: `Packed`. Pure; refuses more than `INSTANCE_BUDGET` (4096) instances and a picture of no dots. | `gfx.pack(scene, size)?` |
| `Packed`, `Run`, `Drawn` | What goes to a `Gpu` layer and what comes back. Only a new layer needs them. | |
| `GLOBALS_BYTES`, `INSTANCE_BYTES`, `SUN_DOTS` | Sizes the shader and `pack` agree on: 208, 96, 2048. | |
| `sun_view(scene)` | The sun's own view for shadows, or `.None` if nothing throws one. | |
| `Shape.mesh()`, `Shape.reach()` | Which mesh draws a shape, and how far it reaches from its position. | |
| `Mesh`, `MESHES`, `Part`, `Meshes`, `meshes()`, `POINT_FLOATS` | The four meshes, made once. Only a new layer needs them. | |

## A picture

| Name | What it is | Example |
|---|---|---|
| `Picture` | `size`, `colour` (sRGB bytes, 4 a dot), `depth` (metres ahead, `f32` a dot), `ids` (`u32` a dot). | |
| `p.id_at(x, y)` | Which instance is under a dot, exactly; `.None` for the sky or off the picture. | `p.id_at(480, 300) == .Some(2)` |
| `p.depth_at(x, y)` | Metres ahead of the camera, `.None` where nothing is. | |
| `p.colour_at(x, y)` | `(r, g, b)` bytes. | |
| `p.dots_of(id)` | How many dots show an instance. | `p.dots_of(2) > 800` |
| `p.hash()` | `b3:` and 32 hex digits, of all three pictures' bytes (`p.bytes()`). | `b3:b6716a4b6277b24c34f728c3cd636670` |
| `p.colour_png()`, `p.depth_png()`, `p.ids_png()` | PNG bytes. Depth is grey, nearer is lighter; ids are one flat colour each (`id_colour`). | |
| `p.depth_range()` | Nearest and farthest metres in the picture. | |
| `png(rgba, size)` | PNG bytes of any RGBA bytes. | `gfx.png(bytes, size)` |
| `check(rgba)` | The picture check: `.Ok`, `.Black` (nothing brighter than 16) or `.Flat` (too few tones). | `gfx.check(p.colour).word()` → `ok` |
| `Looked`, `Verdict` | What the check measured (`mean`, `darkest`, `brightest`, `spread`, `colours`) and what it said. | `gfx.Looked.at(p.colour).verdict()` |
| `Lens`, `Camera.lens(size)`, `Lens.view_proj()` | The camera's maths, with no chip. | |
| `Camera.project(size, p)`, `Spot`, `Spot.is_on(size)` | The dot a place lands on, and its distance. | `scene.camera.project(size, gfx.v3(0.0, 1.0, 0.0))` |
| `Lens.through(size, x, y)` | The other way about: the way from the eye through a place on the picture, as a step that goes one metre ahead. `eye + through * d` is `d` metres ahead and lands on `(x, y)`. The middle of dot `(x, y)` is `(x + 0.5, y + 0.5)`. `pkg/sense` casts its rays with it. | `lens.eye.add(lens.through(size, 480.5, 300.5).scale(9.0))` |

## The same scene gives the same bytes

On one machine whose chip is not shared, run after run and device after device, `render` gives the same bytes (a test proves it, and
`look.sh` twice prints the same hash). Between machines they may differ: another GPU or driver fills edges, rounds
shader arithmetic, derivatives and the sRGB curve differently, and another bgpu or OS shader compiler may order
arithmetic differently. Everything before the chip (`pack`, the camera, the meshes) uses `core.maths` and integers.

## The deferred frame

```blood
// In a `main` that holds std.sys.Fs. Meshes and pictures go to the chip once and are named by handle; a frame is plain data.
provide { std.Unsafe } { provide { gfx.FramesBelow, gfx.Frames.Bgpu(gfx.Sizes {}, gfx.How {}) } {
    let floor = gfx.Frames.add_solid(gfx.Solid.box(gfx.v3(10.0, 0.1, 10.0)))?
    let ball = gfx.Frames.add_solid(gfx.Solid.ball(1.0))?
    let camera = gfx.Camera { eye: gfx.v3(0.0, 2.0, 6.0), target: gfx.v3(0.0, 1.0, 0.0) }
    let frame = gfx.Frame {
        camera, camera_before: camera
        things: [
            gfx.Thing.still(floor, 0, gfx.Place { position: gfx.v3(0.0, -0.1, 0.0) })
            gfx.Thing { solid: ball, material: 1, now: gfx.Place { position: gfx.v3(0.1, 1.0, 0.0) }, before: gfx.Place { position: gfx.v3(0.0, 1.0, 0.0) } }
        ]
        materials: [gfx.Material { base: gfx.rgb(0.4, 0.4, 0.4), wet: 0.8 }, gfx.Material { base: gfx.rgb(0.8, 0.6, 0.3), rough: 0.3, metal: 1.0 }]
        lamps: [gfx.Lamp { id: 1, position: gfx.v3(2.0, 5.0, 2.0), colour: gfx.rgb(90.0, 80.0, 60.0), radius: 14.0,
            kind: .Cone { towards: gfx.v3(-0.3, -1.0, -0.3), inner: 0.4, outer: 0.7 }, shadow: .Wanted(1) }]
        ambient: gfx.Ambient { from_above: gfx.rgb(0.03, 0.03, 0.05), from_below: gfx.rgb(0.01, 0.01, 0.01) }
        sky: gfx.rgb(0.01, 0.01, 0.02)
        fog: gfx.Fog { density: 0.02 }
        cut: true
    }
    let _ = gfx.Frames.draw(frame)?
    std.sys.Fs.write("frame.png", gfx.png(gfx.Frames.read(.Shown)?, gfx.Frames.sizes().output))?
} }
```

Three things the caller must do every frame, or the picture smears:

1. Give **where everything was**: `camera_before`, and `before` in each `Thing`. Motion is reckoned from them.
2. Set `cut` when the picture has nothing to do with the last one. Everything after a cut is the same whatever came before.
3. Never take a pool or a lamp away at once if it can be seen: bring its `weight` or `colour` down.

A stale frame does not show by itself. A caller that forgets `before` sees a sharp picture that ghosts only in motion.

## Light a scene

For live diffuse light, set `Frame.bounce` to `.At60`, `.At30` or a `.Grid` of your own. It defaults to `.Off`. `Drew.bounced` tells whether rays ran and how many. `Frame.bounce_only` shows the incoming light. See [Light](../../docs/design/18-light.md) for limits and [Range](../../examples/range/README.md) for a room to try.


From nothing to a lit picture, for one who has never seen this engine. The shapes, surfaces and the fire come from
[`pkg/scenery`](../scenery/README.md), and everything else on this page is `gfx`. Make `examples/yard/` with these two files:

`examples/yard/package.blood`

```blood
Package {
    name: "yard"
    src: "src"
    entry: "yard.main"
    deps: [
        Dep { name: "core" }
        Dep { name: "gfx", allow_ffi: true, caps: [.Env, .Stdio, .Fs] }
        Dep { name: "scenery", allow_ffi: true, caps: [.Env, .Stdio, .Fs] }
    ]
    caps: [.Env, .Stdio, .Fs]
    ffi: Ffi {}
}
```

`examples/yard/src/yard.blood`

```blood
/// A yard at night: a fire, a paper lantern, a lit sign, wet stones.
namespace yard

// A material's number is its place in `Frame.materials`.
const STONES: u32 = 0
const BRICKS: u32 = 1
const PLANKS: u32 = 2
const PAPER: u32 = 3
const FACE: u32 = 4

/// What a sign shows: a white moon on red. Black would give no light.
fn face(u: f32, v: f32) -> scenery.Dot {
    let far = core.maths.sqrt((u - 0.5) * (u - 0.5) * 4.0 + (v - 0.5) * (v - 0.5))
    if far < 0.3 { scenery.Dot { r: 1.0, g: 0.95, b: 0.8 } } else { scenery.Dot { r: 0.5, g: 0.04, b: 0.02 } }
}

struct Yard { things: Vec<gfx.Thing>, materials: Vec<gfx.Material> }

/// Once, before the first frame: shapes and pictures go to the chip.
fn Yard.new() -> Yard needs { gfx.Frames, std.sys.Fs } fails { gfx.GpuError } {
    let k = scenery.Kit.new(5)
    k.lay(STONES, scenery.flat(9.0, 9.0), gfx.v3(0.0, 0.0, 0.0), scenery.upright())
    k.put(BRICKS, scenery.rounded(gfx.v3(6.0, 2.2, 0.15), 0.02), gfx.v3(0.0, 2.2, -2.2))
    for i in 0u32..5 {
        let at = gfx.v3(0.65 + 0.6 * (i % 3).to_f32() + 0.3 * (i / 3).to_f32(), 0.25 + 0.5 * (i / 3).to_f32(), -1.3 + k.about(0.08))
        k.put(PLANKS, scenery.rounded(gfx.v3(0.25, 0.25, 0.25), 0.02), at, scenery.about_y(k.about(0.2)))
    }
    k.put(PAPER, scenery.lathe([[0.06, -0.24], [0.13, -0.2], [0.17, -0.1], [0.18, 0.0], [0.17, 0.1], [0.13, 0.2], [0.06, 0.24]], 40), gfx.v3(-1.4, 2.02, -1.9))
    k.put(PLANKS, scenery.pipe(scenery.hanging(gfx.v3(-3.2, 2.7, -1.9), gfx.v3(0.4, 2.7, -1.9), 0.45), 0.008, 6, false))
    k.sign(PLANKS, FACE, gfx.v3(0.6, 0.3, 0.05), gfx.v3(1.2, 2.2, -1.98))

    // Painted at the first start and read from out/kept at every other one.
    let stones = scenery.surface("out/kept", "stones", 512, 1.0, scenery.paving)
    let bricks = scenery.surface("out/kept", "bricks", 512, 1.0, scenery.brick)
    let planks = scenery.surface("out/kept", "planks", 512, 1.0, scenery.wood)
    let shown = scenery.surface("out/kept", "face", 512, 0.0, face)
    let white = gfx.rgb(1.0, 1.0, 1.0)
    Yard {
        things: k.things([PAPER, FACE])?
        materials: [
            gfx.Material { base: white, rough: 0.8, wet: 0.55, water_size: 0.35, repeats: 9.0, picture: .Some(gfx.Frames.add_image(stones.0)?), detail: .Some(gfx.Frames.add_image(stones.1)?) }
            gfx.Material { base: white, rough: 0.9, repeats: 0.7, picture: .Some(gfx.Frames.add_image(bricks.0)?), detail: .Some(gfx.Frames.add_image(bricks.1)?) }
            gfx.Material { base: white, rough: 0.7, picture: .Some(gfx.Frames.add_image(planks.0)?), detail: .Some(gfx.Frames.add_image(planks.1)?) }
            gfx.Material { base: gfx.rgb(0.9, 0.5, 0.25), rough: 0.9, thin: 0.6, glow: gfx.rgb(1.3, 0.36, 0.07) }
            gfx.Material { base: gfx.rgb(0.02, 0.02, 0.02), glow: gfx.rgb(1.2, 1.2, 1.2), glow_picture: .Some(gfx.Frames.add_image(shown.0)?) }
        ]
    }
}

/// One frame, from the time alone.
fn Yard.at(y: Yard, seconds: f32) -> gfx.Frame {
    let camera = gfx.Camera { eye: gfx.v3(0.5, 1.6, 4.2), target: gfx.v3(0.0, 1.15, -1.0), fov_y: 0.72 }
    let moon = gfx.v3(-5.0, 7.0, 4.0)
    let f = gfx.Frame {
        camera, camera_before: camera, seconds
        things: y.things.clone()
        materials: y.materials.clone()
        lamps: [
            // The main light has a shadow. A size (`source`) makes that soft, `contact` finishes it where things touch.
            gfx.Lamp { id: 1, position: moon, colour: gfx.rgb(45.0, 72.0, 130.0), radius: 20.0, source: 0.12, contact: 0.15
                kind: .Cone { towards: gfx.v3(0.0, 0.5, -1.0).sub(moon), inner: 0.4, outer: 0.65 }, shadow: .Wanted(1) }
            // What glows lights nothing by itself: a small lamp goes with it.
            gfx.Lamp { id: 2, position: gfx.v3(-1.4, 2.0, -1.6), colour: gfx.rgb(1.4, 0.6, 0.2), radius: 4.0 }
            gfx.Lamp { id: 3, position: gfx.v3(1.2, 2.2, -1.6), colour: gfx.rgb(0.9, 0.35, 0.2), radius: 3.0, in_fog: 0.2 }
        ]
        ambient: gfx.Ambient { from_above: gfx.rgb(0.02, 0.03, 0.06), from_below: gfx.rgb(0.015, 0.012, 0.01), hidden_within: 0.5 }
        sky: gfx.rgb(0.004, 0.007, 0.016)
        fog: gfx.Fog { density: 0.012 }
        bloom: gfx.Bloom { strength: 0.12 }
        grade: gfx.Grade { contrast: 1.08, vignette: 0.25 }
    }
    scenery.fire(mut f, gfx.v3(-0.6, 0.0, -0.5), seconds, 4, scenery.Fire { wide: 0.35, light: gfx.rgb(5.0, 2.0, 0.55) })
    f
}

pub fn main() -> u8 needs { std.sys.Stdio, std.sys.Env, std.sys.Fs } {
    provide { std.Unsafe } { try {
        provide { gfx.FramesBelow, gfx.Frames.Bgpu(gfx.Sizes {}, gfx.How {}) } {
            let y = Yard.new()?
            // Fog, soft shadows and the upscale gather over frames: lead up to a picture with a second of them.
            for i in 0u32..60 {
                let f = y.at(3.0 + i.to_f32() / 60.0)
                f.cut = i == 0
                let _ = gfx.Frames.draw(f)?
            }
            std.sys.Fs.write("out/yard.png", gfx.png(gfx.Frames.read(.Shown)?, gfx.Frames.sizes().output))?
            0
        }
    } catch {
        gfx.GpuError { why } => {
            std.sys.Stdio.eprintln("yard STOPPED: $why")
            1
        }
        std.sys.IoError { path, .. } => {
            std.sys.Stdio.eprintln("yard STOPPED: cannot write $path")
            1
        }
    } }
}
```

```sh
blood build yard.main --release -o out/yard && out/yard      # out/yard.png, off screen; no window
```

**Then change it, in this order.** Each step is judged by eye, so open the picture after each one.

1. **One main light**, a cone with a shadow, from the side and above. `colour` is its light at one metre: five metres away a
   twenty-fifth of it is left, so numbers of 40 to 150 are usual for a moon or a street lamp. Give it `source` 0.05 to 0.15 and `contact` 0.15.
2. **Little ambient.** Where it is over a tenth of the main light the picture goes flat. `hidden_within: 0.5` makes corners dark.
3. **Warm against cold.** A small warm lamp stands with each thing that glows: glow is only what the eye sees, and lights nothing.
4. **Glow between 1 and 2.** Over that a colour goes white. Let `bloom` say that it is bright (0.08 to 0.2).
5. **Water.** `wet` 0.5 has puddles, 1 is a flood. `water_size` 1 is a street, 0.3 a yard, 0.1 a model on a table.
6. **Air.** Fog of 0.005 to 0.02. It lies before signs and windows too and takes their colour: give the lamps beside those `in_fog: 0.2`.
7. **The grade last**, and little of it: `contrast` 1.05 to 1.1, `vignette` 0.2.

| It looks | Because |
|---|---|
| like giants' stones, or like sand | `repeats`. `scenery.flat` and `scenery.standing` have one picture over all of them; a shape of `scenery` that is put down with `put` has one a metre |
| smeared when it moves | `before` or `camera_before` is not the frame before's |
| like matt plastic, where it should be lacquer, a glaze or a waxed floor | it has one skin. Leave it `rough` 0.3 to 0.6 and give it `coat: 1.0`: a clear smooth skin with its own sheen, which mirrors the sky more the flatter one looks along it |
| like grey plastic, where it should be chrome | `rough` is over 0.1, or there is no sky to mirror (`Frame.dome`): in even light a perfect mirror is one even grey |
| veiled, where there is glass in a case or under a roof | it mirrors open sky, for the frame knows nothing of so small a roof: `shut: 0.9`. Lamps still shine on it |
| as if things floated | the main lamp has no `contact`, or `hidden_within` is 0 |
| spotted, or noisy at its first picture | fog, shadows and the upscale gather over frames: draw a second of them first |
| milky before a sign | see 6 |

**What it costs**: make the layer with `gfx.How { timed: true }` and ask `gfx.costs(160, { (i: u32) -> gfx.Frame => .. })`.
**On a slower machine**: `sizes.at_quality(step)` and `frame.parts.at_quality(step)`, 3 (all of it) to 0.

### What a frame is made of

| Name | What it is | Example |
|---|---|---|
| `Frame` | Everything one frame is drawn from: `camera`, `camera_before`, `things`, `materials`, `lamps`, `ambient`, `sky`, `fog`, `pools`, `bends`, `seconds`, `cut`, `parts`, `bloom`, `grade`. Exposure is `camera.exposure`. | above |
| `Thing` | One drawn thing: `solid`, `material` (its place in `Frame.materials`), `now`, `before`, `casts` (throws a shadow, default true). | above |
| `Thing.still(solid, material, at)` | A thing that did not move. | above |
| `Standing` | The keeper of what stands still, which is told once: `put(thing)` gives a number, `set(id, thing)`, `take(id)`, and `into(mut frame)` for each frame. `Stand`, `Frame.stood` and `Frame.brought` are its own business; `Frames.bring(stands.all())` hands over all of it, after `make_room`. | `stands.put(gfx.Thing.still(ball, 1, at))` |
| `Solid.coarsen()` | Makes coarser meshes of a mesh, before `add_solid`; `coarsen(true)` for one that no picture lies on. Without it a mesh is drawn as it is, however far away. `Solid.takes()` says how many points and corners all of them want in `Sizes`. | `ball.coarsen()` |
| `Thing.coarse`, `Frame.coarse` | How many dots of the picture a coarser mesh may be off, 1; 0 is never one. The two are multiplied. | `gfx.Thing { coarse: 3.0, ..t }` |
| `Place` | `position`, `rotation`, `scale`. | `gfx.Place { position: gfx.v3(0.0, 1.0, 0.0), scale: gfx.v3(2.0, 1.0, 1.0) }` |
| `Material` | `base`, `rough` 0.6, `metal` 0, `glow`, `glow_picture` (where and in what colour it glows), `wet` 0, `water_size` 1 (0.1 for a model on a table), `porosity` 0.5, `thin` 0 (light on its back comes through: cloth, paper), `clear` 0 (above 0 it is glass), `airy` 0 and `fades` 0 (of what is clear and glows: light in the air, seen most in its middle, none at its outline), `picture`, `detail`, `bump` 1, `repeats` 1; for what somebody brings `surface`, `cut` 0, `ends` ([below](#brought-surfaces)); and `skin` 0, `inside`, `shader`, `own` ([below](#a-look-of-ones-own)). | `gfx.Material { base: gfx.rgb(0.9, 1.0, 0.95), rough: 0.05, clear: 0.97 }` |
| `Lamp` | `id` (the same from frame to frame), `position`, `colour` (at one metre), `radius`, `kind`, `shadow`, `reach`, `in_fog` 1, `fast`, `contact` 0, `source` 0. | above |
| `LampKind` | `.Round`, or `.Cone { towards, inner, outer }` in radians from its middle. | above |
| `Shadow` | `.Never`, or `.Wanted(priority)`: a map if one is free, by priority and then by size on the picture. | `shadow: .Wanted(2)` |
| `Lamp.reach` | Metres along a cone's axis to the first wall, from one ray you cast. With no map its light ends there. | `reach: 8.6` |
| `Lamp.contact` | Metres towards the lamp in which whatever stands close to a surface shades it, also with no map. 0: not looked for. | `contact: 0.3` |
| `Lamp.source` | Metres from the lamp's middle to its rim. Its shadow is then sharp beside what throws it and soft far from it. It wants a map; 0 is a point. | `source: 0.06` |
| `Ambient.hidden_within` | Metres in which a corner hides itself from the light from all around. 0: not looked for. | `hidden_within: 0.8` |
| `Ambient` | Light that is there without a lamp, from above and from below. **Baked light and probes plug in here**: `ambient_at` in `frame_shaders.blood` is the only shader function that reads it. | above |
| `Fog` | `density` (light lost a metre), `low_density` / `low_from` / `low_height` near the ground, `colour`, `boxes`, `near`, `far`, `fresh`. | `gfx.Fog { density: 0.012, low_density: 0.045 }` |
| `FogBox` | More or less fog in a box: `centre`, `half`, `density` (may be below 0), `edge`. | `gfx.FogBox { centre: c, half: h, density: -0.02 }` |
| `Pool` | A fixed number of particles, drawn from numbers alone: `look`, `within`, `count`, `weight`, `velocity`, `travelled`, `size`, `life`, `shutter`, `ground`, `colour`, `opacity`, `seed`, `glow`, `grows`, `spread`, `falls`, `sway`, `ragged`, `blinks`. Add `velocity * dt` to `travelled` each frame. | see `proof_place.blood` |
| `PoolLook` | `.Drops` (streaks), `.Rings` (on the ground), `.Puffs` (soft and round), `.Flames`, `.Sparks`, `.Flakes` (snow, dust, fireflies), `.Pictures` (each shows `Pool.picture`, may turn, and may be a film of `frames`). `pkg/scenery` has them ready as fire, smoke and so on. | `look: .Drops` |
| `PoolWhere` | `.AroundCamera { half }`: the box goes with the camera and the drops do not. `.In { centre, half }`. `.From { centre, half }`: each is born there and goes its own way. | `within: .AroundCamera { half: gfx.v3(7.0, 5.0, 7.0) }` |
| `Roof` | A flat piece that no drop, flake or ring is seen under: `centre`, and `across` and `along` from there to the middles of two sides. Held against the way each one fell, so wind drives rain in at the side. At most `ROOFS`, 48, in `Frame.roofs`. | `gfx.Roof { centre: c, across: gfx.v3(2.0, 0.0, 0.0), along: gfx.v3(0.0, 0.0, 1.5) }` |
| `Bloom` | The glare round what is brighter than a picture can show: `strength` 0 (none), `from` 1, `wide` 0.65. | `gfx.Bloom { strength: 0.12 }` |
| `Grade` | The last word on colour, before the tone curve: `contrast` 1, `saturation` 1, `shadows` and `lights` (tints), `vignette` 0, `grain` 0. | `gfx.Grade { contrast: 1.08, vignette: 0.25 }` |
| `Parts` | `shadows`, `fog`, `reflections`, `settle`, `transparents`, `contact`, `soft_shadows`, `occlusion`, `bloom`, `focus`, `streaks`, `mirrors`, `star`, `fine_star`: leave one out, for a slower machine or to time it. `fewer_soft`, `fewer_rays`, `fewer_focus`, `fewer_streaks` have half as many looks into soft shadows, mirrors, the lens and what is drawn out. | `parts: gfx.Parts { fog: false }` |
| `Sizes.at_quality(step)`, `Parts.at_quality(step)` | Looks for time in fixed steps, `FULL_QUALITY` 3 to `LEAST_QUALITY` 0. What each step takes is in `src/quality.blood`. The sizes are for a new layer; the parts may change from frame to frame. | `gfx.Sizes {}.at_quality(1)` |
| `costs(frames, at)`, `Cost` | What each part adds to a game's own frames, in ms of the chip. For a tool: it waits for every frame, and a chip with little to do slows its clock and then says too little. | `gfx.costs(160, { (i: u32) -> gfx.Frame => .. })?` |
| `SHADOW_FADE` | Frames a shadow takes to come or go: 10. | |

### A frame has only what it needs

What a frame does not ask for has no pass, no picture and no shader; nor has what it asks for and nothing in the place would show: mirrors where all is matt, air where there is none. It is told from the frame
alone (`src/needs.blood`), and each case is exact: the picture without the part is the same to the dot. Pictures come when a frame first needs them and go when none has for `KEPT_FOR` frames, shaders come once and stay.
What it all moves and holds is counted by the same lists that make it, and `weight_tests.blood` holds the table to the letter and against the chip's own count. On a phone's screen, 2556 by 1179
(`pkg/gfx/tools/weigh.sh`; what is held is without the place's meshes and surfaces, and without a picture that is shown where there is no window):

| What is there | written, MB | read, MB | held, MB |
|---|---|---|---|
| `lit: .Nothing`, every dot of the screen | 12.1 | 0.0 | 0.0 |
| the same, 1.07 million dots reckoned | 20.6 | 24.1 | 8.5 |
| the game's own few lines for each lamp, every dot | 12.3 | 0.0 | 0.0 |
| and each dot laid together from four | 12.3 | 0.0 | 0.0 |
| and a last look that asks which way things face | 60.6 | 48.2 | 48.2 |
| our lamps and nothing else, 1.07 million dots | 37.8 | 41.2 | 25.6 |
| our light and smooth over time | 67.2 | 83.5 | 79.2 |
| our light and a cone's shadow, all in it moving | 39.9 | 43.3 | 31.9 |
| our light and a lantern's shadows, all about it moving | 44.1 | 43.3 | 31.9 |
| our light and air | 54.8 | 58.2 | 51.2 |
| our light and mirror rays | 50.6 | 57.2 | 38.5 |
| our light and settled mirrors | 57.0 | 72.2 | 44.9 |
| our light and corners | 39.9 | 45.5 | 27.8 |
| our light and flat mirror | 40.5 | 43.9 | 28.3 |
| our light and glass | 64.5 | 66.8 | 39.5 |
| our light and particles | 56.0 | 58.3 | 31.0 |
| our light and soft lens | 74.0 | 113.5 | 61.8 |
| our light and drawn out | 66.2 | 73.9 | 54.0 |
| our light and glare | 41.9 | 52.4 | 27.7 |
| all of these at once | 196.2 | 273.9 | 201.7 |

The shadow maps are there when a lamp first asks for one, all of them at once, and go as the rest does: here 12 of 512 dots a side, 6 MB; the 12 of 1024 that a place with one lantern has are 25 MB. A lamp in whose light nothing
moves draws none of them anew, and writes nothing for them. A place where no lamp asks has none.

| Name | What it is | Example |
|---|---|---|
| `Frame.wind`, `.wind_gone`, `.went` | Metres a second that the air goes, for things that `sways`; how many metres it has gone, on which gusts ride (not said: as if it had always blown so); and marks of what went through (`Went`, the youngest first, at most `WENT_MOST`), which parts what sways for a second. | `f.wind = gfx.v3(4.0, 0.0, 0.0)` |
| `Frame.reckon`, `Reckon` | How many dots: `most` (0: as `Sizes` says), and with `least` and `ms` as many of them as keep a window's frame under so many milliseconds of the chip. It goes down within half a second and up a step at a time after seconds of ease, and not for a while after it had to go down, longer each time. Only `present` does this; `draw`, `film` and what is read back have `most`. | `reckon: gfx.Reckon { most: 1000000, least: 300000, ms: 12.0 }` |
| `Frames.steady()`, `Frames.took(ms)` | How that went, and `.words()` for a receipt; and a time that is told instead of the chip's own, for a test or a machine whose chip keeps none. | `gfx.Frames.steady().words()` |
| `Frame.lit`, `LitBy` | What light does to a surface: `.Lamps` (ours), `.Nothing` (each its own colour), `.Own(shader)`: the caller's `light_of` for each lamp that reaches a dot. With no air, glass, particles, glare or lens in it such a frame is one pass over the things, straight to what is shown. | `lit: .Own(gfx.ShaderId { index: 0 })` |
| `Frame.enlarge`, `Enlarge` | How it comes to its size: `.OverTime` (MetalFX or ours), `.Plain`, `.Blocks`. | `enlarge: .Plain` |
| `Frame.curve`, `Curve` | From light to picture: `.Film` or `.Straight`. The caller's own is a shader of kind `.Curve`, named by `Frame.last`. | `curve: .Straight` |
| `Frame.finer` | Each dot of such a one-pass frame from four: smooth edges with nothing kept, and in tiles no byte more. | `finer: true` |
| `Fog.cells` | Into how many cells the air is cut; 0 each: as `Sizes.fog`. | `cells: [80, 52, 32]` |
| `Frames.ready(frames)` | Has all shaders made that frames like these need, and the first one's pictures. A place says it while it loads, a frame for each look it can take on; what was not said is made when it is first drawn. | `gfx.Frames.ready([now, storm])?` |
| `Frames.weighed()`, `Weighed`, `weight_table(sizes)` | What the last frame moved, pass by pass, and holds; how many pictures the chip has and what it set aside for them; the table above for any size. | `gfx.Frames.weighed().written()` |

### Several views

`Frame.views` has up to `VIEWS`, 8, looks at one frame (`src/views.blood`); empty is one picture through `Frame.camera`. How it works and what it costs: [chapter 13](../../docs/design/13-rendering.md#20-several-views-of-one-frame-d-188).

```blood
let left = gfx.View { key: 1, camera: a, camera_before: a_was, at: [0.0, 0.0, 0.497, 1.0] }
let right = gfx.View { key: 2, camera: b, camera_before: b_was, at: [0.503, 0.0, 0.497, 1.0], dots: 0.5 }
let map = gfx.View { key: 3, camera: above, camera_before: above, at: [0.4, 0.7, 0.2, 0.28], lit: .Some(.Nothing), enlarge: .Some(.Plain), finer: .Some(true), parts: less }
let screen = gfx.View { key: 4, camera: elsewhere, camera_before: elsewhere, to: .Some(picture), shape: 1.6 }
frame.views = [left, right, map, screen]
```

`key` is what it keeps from frame to frame under, `at` its place in shares of the picture, a later one over an earlier one; one of no width is not drawn. `to` puts it on a picture that a material wears (`glow_picture`), drawn only
when that is seen; `shown` says as what: `.Seen` a screen, `.Light` an opening, `.Turned` a mirror. `deep` is how often it is drawn in itself. `Thing.hidden_in` has a bit for each view that a thing is not seen in (`View.bit`).
`Frames.read_of(key, which)` reads one back. `Drew.views` says how many were drawn.

### How a picture is made

`Frame.xray` lays views of its own making over the finished picture (`xray.blood`): the edges of every triangle, clay, only light, which mesh each thing is drawn by now, how often a dot is drawn over, eighteen in all.
Each is a layer with a part of the picture (a line that has crossed it, a circle, a box), so a wipe between two shows one moment. A frame that names none has no pass, no picture and no shader of it, and is the same to the bit.

```blood
f.xray = .Some(gfx.Xray.of([gfx.XrayLayer { view: .Clay, part: .Line { gone: 0.4, turn: 0.0 }, rim: 2.0 }, gfx.XrayLayer { view: .Wire, much: 0.5 }]))
```

**A second eye** (`Xray.eye`): the picture is seen from there, while `Frame.camera` still decides what is drawn, by which mesh and with which shadows; what that leaves out is gone, or a thin ghost. Its pyramid, the groups that stand
and boxes of the caller's own (`Frame.cells`, by their `XrayState`) are drawn in lines. All of it is read from the frame's own lists after they were made. `Xray.counts` has them counted (`Drew.counts`, and by mesh `Frames.counted_by`).

For whoever keeps a world that comes and goes: `Frame.states` says of things, by their numbers, whether they are wanted, on their way, there or going (`XrayRange`), and the view `.Memory` shows each in that colour, ghosts too.

`Rgba16Float` with four looks a dot at the shown size is what forms are drawn on: for films, not for play. Particles and throngs are in `.Wire`, `.Heat` and `.Effects`, each placed by the very stage that draws it.

### A look of one's own

All of it is off until a frame asks, and a frame that does not is drawn to the dot as if it were not there: the shaders that light have a second form for it (`src/lighters.blood`). How each works and what it cannot do is in
[chapter 13](../../docs/design/13-rendering.md#18-the-look-is-the-games-d-174); [`pkg/looks`](../looks/README.md) draws each with and without, and times it.

| Name | What it is | Example |
|---|---|---|
| `Frame.focus`, `Focus` | A lens: `at` metres, `open` metres wide (0: all is sharp), `sharp`, `most`. | `focus: gfx.Focus { at: 3.0, open: 0.03 }` |
| `Frame.shutter`, `Shutter` | What moves is drawn out: `camera` and `things`, each as a part of the time between two frames, and `most`. | `shutter: gfx.Shutter { camera: 0.2, things: 0.5 }` |
| `Dome`, `Frames.add_sky(d)`, `SkyId` | A picture of all that is around, twice as wide as high: `Dome.painted(wide, at)` from a function, `Dome.read(bytes)` from an `.hdr` file, `d.written()` back to one. `Sizes.skies` is the room for them. | `gfx.Dome.painted(256, { (way: gfx.V3) -> gfx.Colour => .. })` |
| `Frame.dome`, `Sky` | The sky of a frame: `now`, `next` and `part` (one turns into another), `turn`, `bright`, `there`, `lights`, `in_fog`. | `dome: .Some(gfx.Sky { now: id })` |
| `Frame.shut`, `Shut` | Boxes that keep the sky's light out: `centre`, `half`, `turn`, `open`, `edge`. At most `SHUTS`, 16. A room without one is as light as the open. | `shut: [gfx.Shut { centre: c, half: h }]` |
| `Frame.star`, `Star` | One far light, a sun or a moon: `towards`, `colour`, `wide`, `shadows`, `reach`, `maps` 1 to 3, `dots`, `in_fog`, `contact`, `seen`. (`Sun` is the small renderer's.) | `star: .Some(gfx.Star { towards: up, colour: c })` |
| `Frame.mirrors`, `Mirror` | Flat things in which one sees what the screen does not show: `centre`, `across`, `along`. At most `MIRRORS`, 2, each a scene drawn once more at `mirror_part` of the size. | `mirrors: [gfx.Mirror { centre: c, across: a, along: b }]` |
| `Material.skin`, `Material.inside` | How far light goes in (1 a face, 3 wax) and what of it comes out again. | `skin: 1.0` |
| `Shader`, `ShaderKind`, `Frames.shaders(all)` | WGSL of the caller's own, `.Surface`, `.Light`, `.Last` or `.Curve`, at most `SHADERS`, 8. Compiled there and then. Gives back a sentence for each that is refused, with what is wrong and in which of its lines; none if all are good. | `gfx.Frames.shaders([mine])` |
| `Material.shader`, `Material.own` | A surface by the caller's function, and four numbers for it. | `shader: .Some(gfx.ShaderId { index: 0 })` |
| `Frame.last`, `Last` | The caller's last word over the picture, before words are drawn. | `last: .Some(gfx.Last { shader: id })` |

### Meshes and pictures

| Name | What it is | Example |
|---|---|---|
| `Solid` | Triangles as data: `points`, `normals`, `tangents`, `uvs`, `colours`, `mirrored` (each may be empty), `corners`, counter-clockwise from outside. | `gfx.Solid { points, normals, corners }` |
| `Solid.box(half, cells)`, `Solid.ball(radius, around, down)` | Made by rule. | `gfx.Solid.ball(1.0, 48, 24)` |
| `Solid.sheet(across, down, uv, at)` | A surface from `at(u, v)`. Its outside is where `u` crosses `v`. | `gfx.Solid.sheet(8, 8, [1.0, 1.0], { (u: f32, v: f32) -> gfx.V3 => gfx.v3(u, v, 0.0) })` |
| `Solid.turned(height, around, down, radius)` | Turned about y, open at its ends. | `gfx.Solid.turned(0.4, 32, 6, { (v: f32) -> f32 => 0.3 - 0.24 * v })` |
| `s.add(more)`, `s.triangles()`, `s.fault()` | Joins another in; counts; why the chip cannot take it. | `s.fault() is .None` |
| `Image` | `rgba`, `Sizes.image_dots` square, or `Sizes.large_dots` with `large`. `copies`: how its smaller copies are made. A `picture` is sRGB; a `detail` is lean along u, lean along v, roughness, height. | `gfx.Image { rgba: bytes }` |
| `waves(u, v, across, down, seed)` | Smooth unevenness, 0 to 1, that repeats at the edges: for pictures made by rule. | `gfx.waves(0.3, 0.7, 5, 7, 1)` |
| `SolidId`, `ImageId` | The handles. They stay good as long as the layer does. | |

### Many moving parts, few calls (`bunch.blood`)

```blood
let bunch = gfx.Frames.add_bunch(parts, solids, false)?            // the meshes of one machine, which are on the chip already; `solids`: all meshes in the order in which they went there
f.bunches.push(gfx.Bunched { bunch, first: f.things.len().to_u32() })
for i in 0..parts.len() { f.things.push(gfx.Thing { now: .., before: .., ..gfx.Thing.still(parts[i], stuff[i], ..) }) }
```

One mesh is one call, so a machine of 300 parts that each move by themselves was 300 calls in the picture and in every shadow map. As a bunch it is a call for each way its parts are drawn: by the engine's
surface, by each of the game's own, with holes; and one more for each fineness and each long stretch of parts that nobody sees. A material is a number and costs no call. Each part stays a `Thing`: it is culled,
hidden, made coarser, casts and says how it moved by itself, and `whose_at` knows it. Glass among the parts is drawn by itself, as all glass is. The picture is the same to the bit. A frame that names no bunch has no
second form of a shader compiled. At most 1,024 meshes in a bunch, none with bones.

**A land cut into tiles** is as many meshes as it has tiles, and each stands in one place. `add_bunch(tiles, solids, true)`, and `Frame.tiled` says of which materials they are: then what a view sees of it is a few calls,
and no frame names a tile. The stage does so with every piece of a level that a `.land` file has.

`look frame bunch --still 220 --moving 80` draws such a machine both ways by turns: 1,485 calls and 43, with the same triangles (x86-64 Linux, 30 December 2026). `Packs.calls` and `Packs.cast_calls` say how many
a frame took. What a chip saves by it was not measured yet: Mesa's software chip says nothing of that. The stage makes a bunch of every model whose line in the level has `.parts(..)`.

### Brought surfaces

What a glTF material needs beside the above (`src/brought.blood`, `src/copies.blood`). [`props`](../props/README.md) fills all of it from a file. A frame with none of it draws what it did.

| Name | What it is |
|---|---|
| `Material.surface` | A picture of the normal's x and y (128 is none), roughness, metal: glTF's, in one. `rough` and `metal` are multiplied by it, `bump` is the normal's scale. It takes the place of `detail` |
| `Material.cut` | Above 0: what has less alpha than this in `picture` is a hole, for the eye and for the lamps, and the thing is seen from both sides. These surfaces have two pipelines of their own, the only ones with a `discard`; all others keep the chip's early depth test |
| `Material.ends`, `Ends` | What a picture does beyond its edge, along u and along v: `.Again`, `.Mirrored`, `.Held` |
| `Solid.colours`, `Solid.mirrored` | A colour a point; where the picture lies mirrored |
| `Sizes.large`, `large_dots`, `LARGE`, `Images` | A second size of pictures, 1024 dots unless told otherwise. None are there until asked for |
| `Sizes.picture_bytes()` | What all pictures take: 5.3 bytes a dot. 1.4 MB for 512 x 512, 5.6 for 1024 x 1024 |
| `Copies` | `.Plain`, `.Colour` (light is averaged), `.Cut(least)` (as much of a leaf is there far off as near), `.Surface` (small bumps become roughness) |
| `fitted`, `Dots`, `Light`, `surface_bytes`, `roughened`, `leaning` | A picture of any size and shape made square, and a `surface` picture from its parts |

### Drawing it

| Name | What it is | Example |
|---|---|---|
| `Frames` | The service. `chip()`, `sizes()`, `add_solid(s)`, `add_image(i)`, `draw(frame)`, `present(frame, size)`, `present_and_read(frame, size)`, `enlarged_by()`, `times()`, `read(which)`. | `gfx.Frames.draw(frame)?` |
| `Frames.make_room(sizes)` | Room for a level that wants more than the layer was opened with: meshes, pictures, bones. What was put there before is gone, so stock it again, also when nothing had to grow. No pipeline is made | above |
| `Frames.Bgpu(sizes, how)` | The real layer. Every pipeline is made here and none later. | above |
| `Frames.present(frame, size)` | Draws a frame to the window of `How.to`, `size` dots large, and waits for the display. `.Skipped` if the window took none. | `gfx.Frames.present(frame, size)? is .Presented` |
| `Frames.write(canvas)`, `Gpu.write(canvas)` | Words over the next picture of either path, drawn or presented, and over that one only: a filled [`text.Canvas`](../text/README.md), begun at the picture's own size. They go on last, in the last pass, after the upscale. More than `WORDS_AT_MOST` (4096) boxes and letters, or a canvas of another size, are refused. With no canvas nothing is written or drawn. | `canvas.begin(2560, 1664); let _ = canvas.words(t, room, style); gfx.Frames.write(mut canvas)?` |
| `Frames.TestBox(sizes)` | No chip: packs and refuses as the real one does, and draws one flat grey. | `provide { gfx.Frames.TestBox(gfx.Sizes {}) } { .. }` |
| `FramesBelow` | What the real layer needs under it; provide it in the same `provide`. | above |
| `Sizes` | Every size there is: `inner` 1280×832, `output` 2560×1664, `tile`, `slices`, `fog`, `shadows` 3, `shadow_dots` 1024, room for meshes and pictures of two sizes (`images` of `image_dots`, `large` of `large_dots`), and the most of each thing in a frame. | `gfx.Sizes { shadows: 2 }` |
| `s.grid()`, `s.fault()` | The clusters across, down and deep; why these sizes cannot be. | `gfx.Sizes {}.fault() is .None` |
| `MAPS_AT_MOST`, `LAMPS_AT_ONCE` | 32 shadow maps, for cones one each and for lamps to all sides six; 128 lamps lit in one picture, the largest first (`Packs.lamps_left_out` counts the rest). | |
| `s.shown_at(size)` | These sizes for a window: all of its dots reckoned up to 1280 by 832 of them (`RECKONED_AT_MOST`), and from there on enlarged, three times each way at most. | `gfx.Sizes {}.shown_at(size).inner` |
| `How` | `to`: `.OffScreen`, or a window (`host.Window.target()`). `timed`: each frame is waited for and timed. `plain`: no upscale over time and no jitter. `own`: our own upscale even where there is MetalFX. `reads`: depth and motion are kept for `Frames.read` also where the frame has no use for them. | `gfx.How { timed: true }` |
| `Drew` | What `draw` did: `packs`, `particles`, `words`, `metalfx`, `pipelines`. | `pipelines` is the same after every frame that needs what the one before did |
| `Packs` | Counts: `things`, `seen`, `triangles`, `lamps`, `lamps_left_out`, `asked`, `held`, `redrawn`, `cast_triangles`. | `drew.packs.held` |
| `Frames.enlarged_by()` | `metalfx`; or `own: ` or `plain: ` and why. | `own: MetalFX is only on Metal` |
| `Times`, `PASSES` | Milliseconds by the chip's own clock (the package reads no other) for each pass, -1 for one that did not run; the names of the passes. On Metal the passes overlap: a part's cost is the frame with it less the frame without. | `gfx.Frames.times().chip` |
| `Which` | What can be read back: `.Shown`, `.Motion`, `.Depth`, `.Light`. Slow: the frame is waited for. | `gfx.Frames.read(.Shown)?` |

A frame over a budget, or one that names a mesh, material or picture that is not there, is refused with the number.

**Memory.** Once its lists have grown the packing asks for none. bgpu asks by itself, for encoders, passes and submissions:
about 90 times a frame in the tests' scene on an M3 (130 is the ceiling). Two tests hold both numbers, by `@budget`.

**In a window** the frame goes the way of the picture, pass for pass, and only the last pass draws to the window's own texture
instead. `present` follows the window: at a new size the pictures are made anew and the frame is a cut, and so is the first after
one the window did not take. A test holds that a window is given the bytes of the picture off screen, at two sizes and back; it
does so on a view of AppKit's that is in no window, so what no test sees is the system's last step, the picture on the glass.

**The same bytes again.** On a chip that does nothing else, `plain` and the same frames after a cut give the same bytes. On one that
other programs draw with, about one frame in seven hundred at 1376×774 has a few dots off, beside the edges of triangles: there the chip
takes the slope between two dots now from the one triangle and now from the next (docs/lessons.md). Hold two pictures against each other as
`by_edges` of `pkg/cut/tools/try.py` does, or draw again. MetalFX keeps a little of its
own over its reset: in the proof place a repeat differs by 0.07 steps of a byte a dot.

**Off Metal**, on Linux and in a browser, the picture is enlarged by our own upscale over time (`src/upscale.blood`, one pass of
WGSL, D-164), and `enlarged_by()` says so. It builds the larger picture from frames that each look elsewhere in their dots, as MetalFX
does. Against a picture of four times the dots, in the tests' scene on an Apple M3, in steps of a byte a dot: moving, a plain filter is
off by 4.08, ours by 3.30 and MetalFX by 3.20; standing still 4.33, 1.50 and 1.63. To the eye the edge of what moves is a little more
ragged than MetalFX's. It is no dearer: the proof place at 2560×1664 took the chip 7.5 to 8.0 ms a frame with ours and
8.9 to 9.0 with MetalFX (six frames each, on a busy M3: not a judged time). `How { own: true }` asks for it on a Mac too, so that one machine can hold the two against each other. llvmpipe
draws the proof place, slowly: `frame.sh --small` on Linux; since D-164 that was not run there.

### Shade where things touch

Three parts, each off until it is asked for, and all from **this** frame's depth and normals (`src/shade.blood`). They are ported
from Bones, an engine in Blood under the MIT licence: [COPIED.md](COPIED.md) says what and how it was changed.

- **Contact** marches from a surface towards a lamp over the depth picture, twelve looks for a dot and a lamp. It finds the gap between
  a shoe and the floor that a shadow map is too coarse for. A picture has only the near side of things: what stands behind another
  thing gives no shade, and a thing is taken to be as thick as three looks are long, so a surface that close behind the rim of a thing
  can be shaded when it should not.
- **A wide lamp** looks for what stands in the way in its map first, and then spreads its looks by how far that is. It costs more than
  the plain four looks only where the lamp's cone falls.
- **Occlusion** is at half the size, and darkens only `ambient`. It has no part in a lamp's light.

### Glare, grade and a mirror that holds still

- **Bloom** (`src/finish.blood`) is laid round the light before the tone curve, on what the upscale made, so a light keeps its glare when it moves. With
  `strength` 0 its pass does not run. The grade is inside the last pass. Words are drawn after both.
- **A mirror settles** (`src/mirror.blood`): each dot of the half-sized reflection looks at its neighbours by how rough the surface is, and leans on
  the frame before where that showed the same thing. `Parts.settle: false` is the single ray of before.
- **A thin thing** is lit on this side by a part of what falls on its other side, with the shadows that lie there. It has no thickness and one sees no thing through it.

### For a new layer, or a test of the packing

`FramePack.pack(frame, spans, images, jitter)` turns a frame into the bytes the shaders read; it needs no chip.

| Name | What it is |
|---|---|
| `FramePack`, `SolidSpan`, `DrawRun`, `Runs` | The packed bytes and lists; where a mesh lies; what is drawn at a call. |
| `far_to_none`, `Lens.sees`, `cast_view` | Reversed depth without an end (near over metres); whether a ball is in the picture; a cone's own view. |
| `halton`, `jitter_of`, `JITTERS` | Where in its dot each of 32 frames looks. |
| `Held`, `Asks`, `deal_maps` | Which lamp has which shadow maps, one for a cone and six for a lamp to all sides, and how a shadow comes and goes. |
| `frame_text`, `FRAME_LAYOUT_WGSL` | A shader's whole text; the structs they share. |
| `PART_SHADOWS`, `PART_FOG`, `PART_REFLECTIONS`, `PART_CONTACT`, `PART_SOFT_SHADOWS`, `PART_OCCLUSION`, `PART_BLOOM`, `PART_GRADE`, `PART_SETTLE`, `PART_MIRRORED`, `PART_FEWER_SOFT`, `PART_FEWER_RAYS`, `PART_FEWER_FOCUS`, `PART_FEWER_STREAKS`, `PART_BEFORE`, `POOL_SHIFT` | Bits the shaders and the packing agree on. |
| `FRAME_GLOBALS_BYTES`, `LAMP_BYTES`, `THING_BYTES`, `MATERIAL_BYTES`, `SOLID_POINT_BYTES`, `FOG_BOX_BYTES`, `POOL_BYTES`, `CAST_BYTES` | Struct sizes. A test reads the shaders' own structs and holds every member to its place. |
| `Fx` | The few foreign calls behind MetalFX. It is in `FramesBelow`; nobody else needs it. |

### Skin

How a point finds its place is asked in `placing_now`, `place_now` and `place_before` of `MESH_WGSL`, and what every mesh with points of its own shares is `src/own_points.blood`: two sets of them, written by turns before anything is drawn.
A new way of placing points is a file of its own that calls `own_span`, `takes_turn` and has its line in `record_own_points`.

**To hang on joints** is the way for whatever has any (`src/hung.blood`): the vertex stage takes each point to where the joints have it, so all share the mesh.

```blood
let body = gfx.Frames.add_solid(mesh)?          // with joints and weights
frame.poses.push(gfx.Pose { bones, before, centre, radius, dyes })
frame.things.push(gfx.Thing { pose: frame.poses.len().to_u32(), ..gfx.Thing.still(body, material, place) })
```

| Name | What it is |
|---|---|
| `Frame.poses`, `Pose` | How somebody stands: of each bone three rows of four, from where the point was modelled to where it is; the same in the frame before, or nothing for one who was not there; a ball that holds it all; and the colours of its parts |
| `Thing.pose` | Which of them it hangs on, from 1; several things may name one |
| `Solid.parts`, `Pose.dyes` | Which named part each point is of, and what colour each part has on this one |
| `Solid.limp` | Its joints from this number on are threads of cloth: a coarser mesh needs fewer corners among them |

**To have points of its own** is the other way, one compute pass before everything else (`src/skin.blood`), and what hanging is held against in a test. Each figure is a copy with two more sets of the points.

```blood
let body = gfx.Frames.add_solid(mesh)?          // with joints and weights; drawn by itself it stands as it was modelled
let one = gfx.Frames.add_bent(body)?            // a figure's own copy: each that stands otherwise than another wants one
frame.things.push(gfx.Thing.still(one, material, place))
frame.bends.push(gfx.Bend { solid: one, bones, centre, radius })
```

| Name | What it is |
|---|---|
| `Bend` | How a figure stands in this frame: of each bone three rows of four, from where the point was modelled to where it is; and a ball that holds it all, for what is left out of the picture is left out by it |
| `Frame.bends` | One for each figure that has moved. One that is not in it stands as it stood |
| `Frames.add_bent(of)` | Two sets of points, written by turns: the last frame's are still there, so the motion of every point is known and nothing smears. After a cut, or a frame in which it was not bent, it has none |
| `Sizes.skinned`, `bends`, `bones` | Room for points with bones, and for the figures and all their bones in one frame. 0 unless asked for; a frame with more bones gets the room |

A shadow map is drawn anew when a figure in its cone stands otherwise. Bones that stretch one way only bend the normals a little wrong. No morphs.

### The proof place

`gfx.proof` (`Arcade`, `camera_at`, `Asked`, `asked_for`, `run`, `stopped`) is the test place behind `frame.sh`: a wet
arcade made by rule. It is reached as `look frame look|parts|time|film`. Nothing in the engine depends on it.

`frame.sh` ends GREEN, RED (exit 1), or NOT JUDGED (exit 3: the machine was not quiet). It leaves each part out in turn
and asks that the picture change by more than a repeat of the same picture does.

## Tests

Tests that draw need a chip. With none they **fail**, each naming the missing adapter; none is skipped. Packing,
PNG, the check, the hash, the meshes and the camera are tested with no chip and run anywhere. No test opens a window.
The deferred path's tests draw at two sizes. They pass on an Apple M3 and on llvmpipe.

## Grants (`caps`) and why

| Grant | Why |
|---|---|
| `.Env` | bgpu reads `WGPU_*` environment settings; its packages are granted it and nothing else. |
| `.Stdio`, `.Fs` | Only for `src/proof.blood`, the part of the small program `gfx.look.main` that is kept here: it prints lines and writes PNG files. The rest of the library uses neither. |
| `allow_ffi` on `bgpu`, `bgpu_core`, `bgpu_hal`, `bgpu_metal` | They call the system's graphics API. The last two are named to reach the Metal objects behind a texture and the queue. |
| `ffi`: `dlopen`, `dlsym`, `@indirect` | MetalFX is opened by its path while the program runs, on macOS only. Nothing foreign is linked. |

Because a package's grants bound all of it, anything that depends on `gfx` must grant it `.Stdio` and `.Fs` too.
The program itself has a package of its own since Blood 0.0.26 (`program/`). With `proof.blood` moved there too, those two would go.

## Not here

In neither path: sound. Pictures and models from files come in through [`props`](../props/README.md).

In the deferred path: baked light, light that spreads under skin from dot to dot, hair, eyes, open water, UI,
ids of what is under a dot, and shaders that move points.

bgpu v0.1.3 traps on Metal when a bind group has fewer buffers than the one before it
([bgpu#11](https://github.com/Joseluk/bgpu/issues/11)). The lit group of `frames_bgpu.blood` steps round it: its clusters are
the last buffer. [`tools/repros/bgpu-buffer-sizes`](../../tools/repros/bgpu-buffer-sizes) shows the fault; `run.sh` runs it.
