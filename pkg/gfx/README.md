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

On one machine, run after run and device after device, `render` gives the same bytes (a test proves it, and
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

### What a frame is made of

| Name | What it is | Example |
|---|---|---|
| `Frame` | Everything one frame is drawn from: `camera`, `camera_before`, `things`, `materials`, `lamps`, `ambient`, `sky`, `fog`, `pools`, `seconds`, `cut`, `parts`. Exposure is `camera.exposure`. | above |
| `Thing` | One drawn thing: `solid`, `material` (its place in `Frame.materials`), `now`, `before`, `casts` (throws a shadow, default true). | above |
| `Thing.still(solid, material, at)` | A thing that did not move. | above |
| `Place` | `position`, `rotation`, `scale`. | `gfx.Place { position: gfx.v3(0.0, 1.0, 0.0), scale: gfx.v3(2.0, 1.0, 1.0) }` |
| `Material` | `base`, `rough` 0.6, `metal` 0, `glow`, `wet` 0, `porosity` 0.5, `clear` 0 (above 0 it is glass), `picture`, `detail`, `bump` 1, `repeats` 1. | `gfx.Material { base: gfx.rgb(0.9, 1.0, 0.95), rough: 0.05, clear: 0.97 }` |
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
| `Pool` | A fixed number of particles, drawn from numbers alone: `look`, `within`, `count`, `weight`, `velocity`, `travelled`, `size`, `life`, `shutter`, `ground`, `colour`, `opacity`, `seed`. Add `velocity * dt` to `travelled` each frame. | see `proof_place.blood` |
| `PoolLook` | `.Drops` (streaks), `.Rings` (on the ground), `.Puffs` (soft and round). | `look: .Drops` |
| `PoolWhere` | `.AroundCamera { half }`: the box goes with the camera and the drops do not. `.In { centre, half }`. | `within: .AroundCamera { half: gfx.v3(7.0, 5.0, 7.0) }` |
| `Parts` | `shadows`, `fog`, `reflections`, `transparents`, `contact`, `soft_shadows`, `occlusion`: leave one out, for a quality setting or to time it. | `parts: gfx.Parts { fog: false }` |
| `SHADOW_FADE` | Frames a shadow takes to come or go: 10. | |

### Meshes and pictures

| Name | What it is | Example |
|---|---|---|
| `Solid` | Triangles as data: `points`, `normals`, `tangents` (may be empty), `uvs` (may be empty), `corners`, counter-clockwise from outside. | `gfx.Solid { points, normals, corners }` |
| `Solid.box(half, cells)`, `Solid.ball(radius, around, down)` | Made by rule. | `gfx.Solid.ball(1.0, 48, 24)` |
| `Solid.sheet(across, down, uv, at)` | A surface from `at(u, v)`. Its outside is where `u` crosses `v`. | `gfx.Solid.sheet(8, 8, [1.0, 1.0], { (u: f32, v: f32) -> gfx.V3 => gfx.v3(u, v, 0.0) })` |
| `Solid.turned(height, around, down, radius)` | Turned about y, open at its ends. | `gfx.Solid.turned(0.4, 32, 6, { (v: f32) -> f32 => 0.3 - 0.24 * v })` |
| `s.add(more)`, `s.triangles()`, `s.fault()` | Joins another in; counts; why the chip cannot take it. | `s.fault() is .None` |
| `Image` | `rgba`, `Sizes.image_dots` square. A `picture` is sRGB; a `detail` is lean along u, lean along v, roughness, height. | `gfx.Image { rgba: bytes }` |
| `waves(u, v, across, down, seed)` | Smooth unevenness, 0 to 1, that repeats at the edges: for pictures made by rule. | `gfx.waves(0.3, 0.7, 5, 7, 1)` |
| `SolidId`, `ImageId` | The handles. They stay good as long as the layer does. | |

### Drawing it

| Name | What it is | Example |
|---|---|---|
| `Frames` | The service. `chip()`, `sizes()`, `add_solid(s)`, `add_image(i)`, `draw(frame)`, `present(frame, size)`, `present_and_read(frame, size)`, `enlarged_by()`, `times()`, `read(which)`. | `gfx.Frames.draw(frame)?` |
| `Frames.Bgpu(sizes, how)` | The real layer. Every pipeline is made here and none later. | above |
| `Frames.present(frame, size)` | Draws a frame to the window of `How.to`, `size` dots large, and waits for the display. `.Skipped` if the window took none. | `gfx.Frames.present(frame, size)? is .Presented` |
| `Frames.write(canvas)`, `Gpu.write(canvas)` | Words over the next picture of either path, drawn or presented, and over that one only: a filled [`text.Canvas`](../text/README.md), begun at the picture's own size. They go on last, in the last pass, after the upscale. More than `WORDS_AT_MOST` (2048) boxes and letters, or a canvas of another size, are refused. With no canvas nothing is written or drawn. | `canvas.begin(2560, 1664); canvas.prompt(action); gfx.Frames.write(mut canvas)?` |
| `Frames.TestBox(sizes)` | No chip: packs and refuses as the real one does, and draws one flat grey. | `provide { gfx.Frames.TestBox(gfx.Sizes {}) } { .. }` |
| `FramesBelow` | What the real layer needs under it; provide it in the same `provide`. | above |
| `Sizes` | Every size there is: `inner` 1280×832, `output` 2560×1664, `tile`, `slices`, `fog`, `shadows` 3, `shadow_dots` 1024, room for meshes and pictures, and the most of each thing in a frame. | `gfx.Sizes { shadows: 2 }` |
| `s.grid()`, `s.fault()` | The clusters across, down and deep; why these sizes cannot be. | `gfx.Sizes {}.fault() is .None` |
| `MAPS_AT_MOST`, `LAMPS_AT_ONCE` | 8 shadow maps; 128 lamps lit in one picture, the largest first (`Packs.lamps_left_out` counts the rest). | |
| `s.shown_at(size)` | These sizes for a window: all of its dots reckoned up to 1280 by 832 of them (`RECKONED_AT_MOST`), and from there on enlarged, three times each way at most. | `gfx.Sizes {}.shown_at(size).inner` |
| `How` | `to`: `.OffScreen`, or a window (`host.Window.target()`). `timed`: each frame is waited for and timed. `plain`: no MetalFX and no jitter. | `gfx.How { timed: true }` |
| `Drew` | What `draw` did: `packs`, `particles`, `words`, `metalfx`, `pipelines`. | `gfx.Frames.draw(frame)?.pipelines == 14`; two more with a window: the tone map and the words in its format |
| `Packs` | Counts: `things`, `seen`, `triangles`, `lamps`, `lamps_left_out`, `asked`, `held`, `redrawn`, `cast_triangles`. | `drew.packs.held` |
| `Frames.enlarged_by()` | `metalfx`, or `plain: ` and why. | `plain: MetalFX is only on Metal` |
| `Times`, `PASSES`, `PIPELINES` | Milliseconds by the chip's own clock (the package reads no other) for each pass, -1 for one that did not run; the names of the 11 passes and the 14 pipelines. On Metal the passes overlap: a part's cost is the frame with it less the frame without. | `gfx.Frames.times().chip` |
| `Which` | What can be read back: `.Shown`, `.Motion`, `.Depth`, `.Light`. Slow: the frame is waited for. | `gfx.Frames.read(.Shown)?` |

A frame over a budget, or one that names a mesh, material or picture that is not there, is refused with the number.

**Memory.** Once its lists have grown the packing asks for none. bgpu asks by itself, for encoders, passes and submissions:
about 90 times a frame in the tests' scene on an M3 (130 is the ceiling). Two tests hold both numbers, by `@budget`.

**In a window** the frame goes the way of the picture, pass for pass, and only the last pass draws to the window's own texture
instead. `present` follows the window: at a new size the pictures are made anew and the frame is a cut, and so is the first after
one the window did not take. A test holds that a window is given the bytes of the picture off screen, at two sizes and back; it
does so on a view of AppKit's that is in no window, so what no test sees is the system's last step, the picture on the glass.

**The same bytes again.** With `plain` the same frames after a cut give the same bytes. MetalFX keeps a little of its
own over its reset: in the proof place a repeat differs by 0.07 steps of a byte a dot.

**Off Metal** the picture is enlarged by a plain filter, and `enlarged_by()` says so. llvmpipe draws the proof place,
slowly: `frame.sh --small` on Linux.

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

### For a new layer, or a test of the packing

`FramePack.pack(frame, spans, images, jitter)` turns a frame into the bytes the shaders read; it needs no chip.

| Name | What it is |
|---|---|
| `FramePack`, `SolidSpan`, `DrawRun`, `Runs` | The packed bytes and lists; where a mesh lies; what is drawn at a call. |
| `far_to_none`, `Lens.sees`, `cast_view` | Reversed depth without an end (near over metres); whether a ball is in the picture; a cone's own view. |
| `halton`, `jitter_of`, `JITTERS` | Where in its dot each of 32 frames looks. |
| `Held`, `Asks`, `deal_maps` | Which cone has which shadow map, and how a shadow comes and goes. |
| `frame_text`, `FRAME_LAYOUT_WGSL` | A shader's whole text; the structs they share. |
| `PART_SHADOWS`, `PART_FOG`, `PART_REFLECTIONS`, `PART_CONTACT`, `PART_SOFT_SHADOWS`, `PART_OCCLUSION`, `PART_BEFORE`, `POOL_SHIFT` | Bits the shaders and the packing agree on. |
| `FRAME_GLOBALS_BYTES`, `LAMP_BYTES`, `THING_BYTES`, `MATERIAL_BYTES`, `SOLID_POINT_BYTES`, `FOG_BOX_BYTES`, `POOL_BYTES`, `CAST_BYTES` | Struct sizes. A test reads the shaders' own structs and holds every member to its place. |
| `Fx` | The few foreign calls behind MetalFX. It is in `FramesBelow`; nobody else needs it. |

**Skinned meshes** have a door and no more: the vertex stage reads points from a storage buffer by index, so a compute
pass may write them. Nothing does yet, and their motion would need last frame's points as well.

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
| `.Stdio`, `.Fs` | Only for the small program `gfx.look.main`, which prints lines and writes PNG files. The library uses neither. |
| `allow_ffi` on `bgpu`, `bgpu_core`, `bgpu_hal`, `bgpu_metal` | They call the system's graphics API. The last two are named to reach the Metal objects behind a texture and the queue. |
| `ffi`: `dlopen`, `dlsym`, `@indirect` | MetalFX is opened by its path while the program runs, on macOS only. Nothing foreign is linked. |

Because a package's grants bound all of it, anything that depends on `gfx` must grant it `.Stdio` and `.Fs` too.
A home for tool programs outside engine packages would take those two away again.

## Not here

In neither path: textures from files, sound.

In the deferred path: a sun and its cascades, baked light and probes,
skinned meshes, skin, hair, eyes, depth of field, open water, UI, ids of what is under a dot.

bgpu v0.1.3 traps on Metal when a bind group has fewer buffers than the one before it
([bgpu#11](https://github.com/Joseluk/bgpu/issues/11)). The lit group of `frames_bgpu.blood` steps round it: its clusters are
the last buffer. [`tools/repros/bgpu-buffer-sizes`](../../tools/repros/bgpu-buffer-sizes) shows the fault; `run.sh` runs it.
