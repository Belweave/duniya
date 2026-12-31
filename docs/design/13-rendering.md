# 13 — Rendering

What the engine aims at: a baked base in the manner of The Last of Us Part II, a scalable ray-traced tier
above it, and 60 frames a second on a MacBook Air M3, through bgpu with a small Metal side door. Every
number in this chapter is an estimate unless it says that it was measured. Measurements are of December
2026, on a MacBook Air M3 with bgpu v0.1.3 unless another machine is named. "The alley" is a test scene
drawn to take them, a wet street at night, made of stand-ins throughout. The sources are in section 19.

## 1. The idea to hold on to

The Naughty Dog look is one idea and a set of cheap tricks around it. The idea: bake ambient light
per texel as **an ambient colour plus one dominant directional light**. The tricks all serve one
purpose, to make moving characters sit inside that baked world: capsule shadows, probes sampled
per pixel, probe occlusion, cone-traced contact shadow.

The seam between baked world and moving character is where the effort goes. Not the lightmap.

## 2. The frame (D-108)

**Clustered deferred for opaque surfaces. Forward for hair, eyes, teeth and transparents. One
light-cluster structure shared by both. Ray queries in compute for the ray-traced tier.**

Why:

- Both reference studios are deferred, with hero materials forward-rendered on top while still
  writing the G-buffer.
- Apple's guidance for its tile-based GPUs is single-pass deferred plus a forward pass on the same light lists.
- MetalFX's denoising upscaler wants G-buffer inputs anyway.
- The number of pipelines is set by G-buffer writers, not by materials times lights.

Passes, in order, with the first budget for a throttled M3 Air at 1280×832 internal resolution:

| Pass | ms |
|---|---|
| G-buffer, skinned figures included | 2.0 |
| Shadows: cached sun cascades, a few local updates | 1.8 |
| Light clustering and deferred lighting, with lightmap and probe apply | 2.0 |
| Ambient occlusion and screen-space cones at half resolution; capsule shadows at quarter | 0.8 |
| Skin scattering, hair, eyes | 1.0 |
| Reflections: probes and half-resolution screen-space | 0.9 |
| Volumetric fog | 0.9 |
| Transparents and particles | 0.7 |
| Post: bloom, depth of field, motion blur | 1.0 |
| MetalFX temporal upscale to 2560×1664 | 3.1 (2.94 measured in `pkg/gfx`; 2.5 without jitter) |
| Tone map, grade and UI, one pass at the output's size (D-146) | 1.3 (tone map alone 0.45 in `pkg/gfx`) |
| **Total** | **15.5** |
| Headroom | 1.1 |

What the end of the frame costs is easy to guess too low. At 2560×1664 MetalFX takes 2.73 to 2.94 ms once
it is given jitter, and a tone map after it up to 1.4 ms, on a tile GPU that pays for every dot of the
output. So the last pass has a line of its own, and the grade is inside it (D-146). G-buffer and lighting
together measured 1.74 ms in the alley (980,000 triangles, seven lamps) and about 2.5 in another scene (1.2
million triangles, 64 lights), so their two lines of 2.0 have room for real materials.

**Built** (`pkg/gfx`, `Frames.draw`; its [README](../../pkg/gfx/README.md)): G-buffer, clusters and lighting, shadowed spots, fog, reflections, rain, splashes and
glass, MetalFX, the last pass; ambient occlusion, the shade where things touch and the soft shadow of a wide lamp (D-159); bloom and a grade, a picture for glow, light through thin things, a mirror that settles, fire, smoke, snow and the like, and quality in steps (D-166); surfaces with holes and glTF's materials, and figures bent on the chip (D-167); the same frame in a window; and the lens, skies, a far light, planar mirrors, light into skin and a game's own surfaces, particles and shaders (D-174, section 18). Not built: the bake and its lookup, capsule shadows, morphs on the chip, hair and eyes, type that stands in the scene (section 16).

**Timed** (macOS 27.0.1, load 3.8 before and 4.0 after; 355,000 triangles, 51 lamps, 3 shadow maps, 9,960 particles): the whole frame
**8.12 ms** of 12.7 (before D-159), the 99th of 100 frames 8.62. G-buffer and lighting 2.60 of 4.0, shadows 0.44 of 1.8, fog 0.55 of 0.9, reflections 0.33 of 0.9, transparents 0.66 of 0.7, the last pass 0.45 of 1.3, the upscale 2.94 of 3.1.
These were short runs on a cool machine; minute twenty is not measured.

**With the shade of D-159 in the same scene** (load 3.8 before and 3.3 after): **9.72 ms** of 13.5, the 99th of 100 frames 10.30. Occlusion 0.57 of 0.8. Contact 0.40, which is part of the lighting's line, 2.60 of 4.0 with it.
The wide lamps' shadows 0.78, more than the 0.6 that was guessed for them, and part of the shadows' line, 1.29 of 1.8 with them.

**With D-166** (macOS 27.0.1, load 3.9 before and 3.4 after): the same scene, which sets none of the new numbers, **10.24 ms**, the 99th of 100 frames 10.78. Reflections 0.76 of 0.9, with the
pass that makes them settle. The transparents 0.64 of 0.7.

**A rich scene** (the ramen stall of Duniya 0.1.0: 486,000 triangles, 24 lamps, 3 shadow maps, three of the lamps wide and with contact, 2,084 particles, fog, wet street, signs and lanterns lit by pictures, cloth that light comes through, bloom, grade), 1920×1200 from 1280×800, all 600
frames of its film one after another by `tools/quiet.sh run out/ramen pace`, load 3.9 before and 3.1 after: **10.05 ms** at the median, **10.27** for the 99th of 100, 10.46 the longest, of 13.5. These are 26 seconds on a cool machine, not minute twenty.
What each part adds, by the frame with it less the frame without:

| Part | ms | | Part | ms |
|---|---|---|---|---|
| shadows, soft ones included | 1.93 | | occlusion | 0.54 |
| the softness of them | 1.88 | | bloom and grade | 0.53 |
| contact, for three lamps | 0.70 | | reflections, settled | 0.40 |
| fog | 0.64 | | the settling alone | 0.21 |
| | | | glass and particles | 0.31 |

A picture for glow, the size of water and light through a thin thing are a few lines in passes that run anyway. **What each effect adds** on a small stage at the same size, its own lamp included (`pkg/scenery/tools/page.sh out/scenery cost`, load 3.9 before and 3.0 after, medians of 80 frames):
thin cloth with a wide shadowed lamp behind it 0.73, rain 0.51 (6,142 particles), mist 0.49, steam 0.39, smoke 0.37, fire 0.32, dust 0.28 (2,500), snow 0.25 (7,600), glass 0.23, sparks 0.20, a sign lit by a picture 0.16, fireflies 0.13, a paper lantern 0.12, wet ground 0.07, the grade 0.02.
What is large on the picture is dear, not what is many.

**Steps for a slower machine** (D-166). A game's light has a word for each part since D-187, and the steps are functions in its own files. For whoever draws with `gfx` alone there are `Sizes.at_quality` and `Parts.at_quality`. The same film, the same way, milliseconds:

| Step | What goes | median | 99th of 100 |
|---|---|---|---|
| 3 | nothing | 10.05 | 10.27 |
| 2 | a quarter of the fog's cells each way; half the looks into soft shadows and mirrors | 8.73 | 9.64 |
| 1 | a fifth of the dots each way, half the fog's cells and the shadow maps' dots each way, occlusion | 6.21 | 6.37 |
| 0 | two fifths of the dots each way, soft shadows, contact, reflections | 4.17 | 5.26 |

Steps 1 and 0 were timed a little before the scene's last changes, which cost 0.16 ms at step 3. `gfx.costs` says for a game's own frames what each part adds. A chip with little to do lowers its clock, so at step 0 the parts seem to cost nothing.
A time taken beside another's work is worth nothing: the first run of the film said 15.49 for the 99th, while another build ran; seven runs on a quiet machine said 9.94 to 10.27.

**The alley, with everything on at once**: the whole frame 9.4 ms cool and 10.2 ms at minute twenty (99th
percentile 10.8). Shadows 1.29 to 1.76 of 1.8; fog 0.44 to 0.55 of 0.9; reflections 0.27 to 0.44 of 0.9;
water, rain and splashes 0.14 to 0.27 of 0.7; six skinned figures 0.7. Not drawn, and so still estimates:
ambient occlusion and cones, skin, hair and eyes, post, UI: 3.1 ms of the lines above. Motion vectors were
zero.

A fanless M3 Air sustains about 10.5 W and loses about a quarter of its GPU throughput under
prolonged load (a review's measurement). **Budgets are for minute twenty, not minute one.**

Capsule shadows run at quarter resolution, as in The Last of Us. Half resolution for ambient occlusion and
screen-space cones is our estimate, and so is the 0.8 ms that covers all three.

The shadow line was drawn for a level with a sun. In a night scene without one the 1.8 ms pays for the
shadowed spots of section 11.

**What a synthetic scene measured** after ten minutes of full load (1.2 million triangles, 300 draws, 24
materials, 64 lights and a sun):

- G-buffer, lighting and upscale together: 5.0 ms. With three uncached shadow cascades as
  well: 7.2 ms. Both figures end in the tone map at the output's size. The same four lines of the table above sum to 9.1 ms, so the estimate holds
  with room, for a scene with no skinning, no hero materials and no baked light.
- MetalFX costs the same cool or warm. If the frame runs short, the first thing to try is a smaller output
  (the upscale's cost follows the output size), before a smaller internal resolution.
- The M3 slowed by about 8 per cent in ten minutes, not a quarter.
- Deferred was 0.3 ms faster than forward+ with the same lights, so the choice stands.
- Ray queries run on the M3: 660 to 800 million rays a second, cool, against a static scene.

On other back ends the G-buffer and lighting are two passes. **On Metal they are two passes too**: WGSL has no way to read a colour attachment in the pass that wrote it, so the
single-pass form that keeps the G-buffer in tile memory cannot be written through bgpu v0.1.3.

**The grey room** (removed on 30 December 2026), the first place a person can walk about in under this frame, with five lamps and a torch, six shadow maps
and all of the above on, at 1920×1200 from 1280×800: flat out the chip takes
**5.6 ms** a frame at the median and 9.2 for the 99th of 100 (its line here is 13.5): lighting 2.1, the upscale 1.7, fog 1.1, occlusion 0.7, by marks that overlap.
Handed over at sixty a second as a window's frames are, with the frame two before waited for and no other, **5 of 3,597 came late**, over a minute with no window (MacBook Air M3,
macOS 27.0.1, load 3.4 before and 2.4 after). Waited for one by one at that pace, a third of them took longer than a refresh: the chip lowers its clock until the work fills the time, also for a
frame of 4 ms. So a count of late frames is only worth something with the frame in hand that a window has.

### In a window (D-159)

- **Only the last pass differs.** It draws to the window's own texture instead of a picture, by the same shader in the window's format. So
  a test off screen holds all of the frame but the system's last step, and a test on a view that is in no window holds the bytes.
- **What is reckoned follows the window's size**: all of its dots up to 1280×832 of them, and from there on MetalFX enlarges, which it does by three times each
  way at most. A new size makes the pictures anew, and that frame is a cut.
- **A machine that cannot draw it still plays.** The caller says why in the terminal and goes on in the same window with the small renderer.

## 3. Baked lighting

*Not built. What it must reach, its units, its judge and how it changes in play are in [chapter 18](18-light.md).*

- **Lightmaps**: ambient colour, directional colour, direction, per texel, for large static
  surfaces. Chosen over spherical harmonics because a person, or an agent looking at a picture,
  can read and adjust it (Iwanicki 2013).
- **Probes**: second-order SH, irregularly placed, for everything that moves and for small static
  things. 40 bytes each in Part II, with 8 bytes of occlusion to stop light leaking through walls.
- **Per-pixel probe lighting**: for each object the best probes are blended at the eight corners
  of its box into a small 3D atlas; a pixel takes one trilinear sample.
- **Dominant direction per pixel**, taken from the SH after masking by the pixel's normal, so
  characters are not flatly lit.
- **Reflection probes** and baked bent cones for specular occlusion.

### Seating characters

| Trick | Does |
|---|---|
| Capsule shadows | Each character is a few capsules. They occlude ambient light by a closed form and the dominant light by a traced cone, at quarter resolution. |
| Screen-space cone tracing | Self-shadowing of ambient light against the depth buffer. |
| Probe occlusion | Stops a character in a dark room from being lit by the bright one next door. |

## 4. Materials and characters

- **One material model**, OpenPBR as in Blood's `materials` package, so the same definition feeds
  our renderer and Bloodshot's path tracer. One definition, two renderers, a real comparison.
  One room was sent to both (Bloodshot 0.1.1): the base colour, roughness and glow Bloodshot used were the room's to three places,
  read back from its own AOVs. The road there is a glTF file, the only thing the installed
  program takes, so what crosses is what glTF's material extensions carry: a coat's weight and
  roughness, transmission and index, the strength of a glow. Bloodshot's own wetness field and
  every light do not cross. The model itself is not built: `pkg/gfx` has simple materials.
- **A small fixed set of shader variants**, with variety from parameters and textures. Never one
  generated shader per material: that is the property that hurt The Last of Us Part I on PC.
- **Skin**: screen-space subsurface scattering.
- **Eyes and teeth**: forward, still writing the G-buffer. The whole eye shader was under a
  millisecond in close-up on a PS4.
- **Hair**: cards with dithered alpha resolved by temporal anti-aliasing, adjusted normals, baked hair shadow.
- **Cloth**: a sheen model for cotton and wool, an anisotropic one for silk.

Skin, eyes and hair are where a character stops looking like a mannequin. Skin is built in a cheap form (section 18), eyes and hair are not.

### Wet surfaces (D-127)

*Built in part: `pkg/gfx` has wet ground. The placed regions, the drying of characters and the coat for
Bloodshot are not.*

Wetness is a parameter of the fixed shader variants, never a variant of its own.

- **Where the number comes from.** A `WetRegion` part in placement holds `wet: 0..1` for a volume;
  a chunk has a default; a script may set either. The part is in the world, so it is in the
  snapshot and on the tape, but nothing in the simulation reads it. Presentation.
- **What the G-buffer writers do.** Albedo is darkened and roughness lowered, each scaled by the
  material's `porosity` (a sidecar value: 0 for glass and metal, high for brick and cloth). Texels
  that face up take a shared animated ripple normal; the others take a shared streak normal that
  runs down. Two shared textures, two more reads a pixel.
- **Glass** takes the streaks on the forward glass variant.
- **Characters** take the wetness of the region they stand in, eased over seconds, so a coat dries
  slowly indoors. Hair cards take the lowered roughness only.
- **Bloodshot is given a coat.** At export the same rule writes a coat's weight and roughness,
  so the reference is a wet scene too. The animated normals are frozen at the judged moment.
- **Who darkens is not settled.** glTF has a field for a coat's weight and its
  roughness and none for its darkening, and Bloodshot darkens what lies under a coat by
  itself: a coated floor's light fell from 1.464 to 0.733 (Bloodshot 0.1.1). With our own darkening written into the base colour as well (0.775 of it), the floor was darkened
  twice. One of the two must darken, not both.

The cost sits inside the G-buffer line; the price is paid in reflections (section 12).

### Faces on the GPU (D-134)

*Not built.*

- A head mesh carries **morph targets**: sparse position and normal deltas, about two dozen
  (chapter 15, section 1). One buffer of deltas per head.
- Presentation hands over the weights each frame. The vertex stage adds the weighted deltas, then
  skins. Motion vectors include the morph, so the upscaler does not smear a mouth.
- Heads only. At most three heads take every target; the rest take visemes and blinks.
- The tear line is a thin forward mesh along the lower lid with a sharp highlight, part of the
  eye variant.

Leans on a vertex stage that reads a buffer of deltas by vertex number, which one head in the alley did
through bgpu v0.1.3. glTF carries the targets.

## 5. The ray-traced tier

- **Ray queries in compute passes**, never hit-shader pipelines. Metal cannot combine mesh shading
  with ray tracing in one render pipeline, and queries are the only form that maps to all three back ends.
- Not built. In order of what they give for their cost: shadows, ambient occlusion, reflections, and
  global illumination last.
- **Characters**: shipped games leave skinned characters out of the tree or trace proxies. So static
  geometry comes from low LODs and characters are their capsules; refitting a reduced skinned LOD for a
  hero character must be measured before it is relied on.
- **At 60 on the M3 Air, for one carried lamp at most** (D-153). In a trial through WGSL and bgpu it took 1.45 ms with a wet floor: its shadow by its map, and
  the later bounces, contact dark and wet floors by rays ([chapter 18](18-light.md), section 5). The base must still look finished without it, and traced light
  for a whole scene of lamps is for stronger GPUs: on consoles, ray-traced diffuse light alone costs 3 to 7 ms.
- A few large trees beat many small ones; build trees in
  small bites; on Metal, wait between building object trees and the top tree.

## 6. The baker (D-111)

Not built. Our own, on the GPU, sharing its tracing kernel with the ray-traced tier.

In dependency order:

1. **Lightmap UVs**: charts, texel density per instance, global packing. Baku can unwrap in
   Blender for the first room; a Blood packer follows.
2. **Texel samples**: rasterise UV space to world positions and normals; detect texels that see back faces; dilate.
3. **Integrator**: hemisphere path tracing with next-event estimation, stopping per texel on variance.
4. **Filter**: chart-aware, written in Blood. (Bloodshot can use an external denoiser; the baker does not link one.)
5. **Seam stitching** by least squares, as in The Last of Us.
6. **Encoding** into block-compressed HDR.
7. **Probes**: placement by rule and by hand, SH with de-ringing, the occlusion cube.
8. **Incremental**: re-bake only charts whose inputs changed; a progressive preview.

A level section is a few megapixels of lightmap. On a GPU that is minutes.

**Bloodshot is the ground truth** for shape, camera and colour; **for light our own reference is** (D-150, chapter 18, section 3), for the reasons in the table below. It is a separate path tracer with separate code, so agreement
means something. `judge` is to render the same scene, camera and moment in both and return the
difference. The baker is to be checked the same way: baked room against path-traced room.

**What Bloodshot can be a reference for** (version 0.1.1 as installed, December 2026):

| Of the scene | What a run showed |
|---|---|
| Geometry | The same, dot for dot: no dot away from an edge differs in which thing it shows; depth agrees to 2 cm. A thing 5 cm out or a camera 1 degree out is caught |
| Camera | The same, when it looks level or down, upright, through a lens of 36 degrees. The viewer has an orbit, not a camera of ours; no other lens, no looking up, no roll |
| Base colour, roughness, glow | The same, read back from Bloodshot's AOVs |
| Light | **One kind only.** Lights written into the file are ignored and nothing the program names sets one. A glowing thing of 25 cm or more in a closed room lights it, at 1,024 samples (54 s a picture on an Apple M4). So where light comes from can be compared (shadow place, lit side), in a closed room lit by large glowing things |
| Brightness | Not compared |
| A sun, a spot, a sky, the outdoors | Not at all, this way |
| Fog | None, this way (section 14) |
| The same picture twice | Bloodshot's picture came out the same bytes on the M3 and the M4 |

So a baker can be checked against it for a closed room lit by glowing panels of 25 cm or more, and for
nothing lit by a sun, a spot or a small flame. Comparisons are made in linear light from its AOVs:
Bloodshot's own picture is graded by a curve that is not ours.

## 7. No hitches (D-110)

Shader compilation while playing is a defect, not a setting.

- The pipeline list is an **output of cooking**, derived from materials × passes × vertex layouts.
  It is never discovered by playing.
- Each chunk's pack names its pipelines, and they are ready before the chunk is.
- On Metal the cook writes two things for each GPU family: the shader libraries, compiled
  ahead by Apple's `metal`, and a binary archive of the pipelines. Each has a hash in the cooked
  list, which the engine checks before Metal sees the file. Measured: 208 pipelines take 3.6 s to create cold with nothing ahead,
  2.8 s with the archive alone (three quarters of the time is Metal compiling shader source),
  and 30 ms with both, nothing compiled. A damaged archive is read by Metal without a word, hence
  the hash.
- bgpu v0.1.3 can take neither ([bgpu#10](https://github.com/Joseluk/bgpu/issues/10) asks for it). Until it can, the whole list is compiled at load on every core,
  behind the loading screen: 1.6 to 3.7 s for those 208. That is a bounded compile at load, not a
  compile while playing. On Vulkan and Direct3D 12 the same list drives the same bounded compile.
- A pipeline miss in a shipping build is counted and reported by `trace`, and `lint` fails if the
  cooked list and the archive differ.

## 8. Shaders (D-109)

WGSL, compiled by bnaga to Metal, HLSL and SPIR-V. Structs shared with Blood are generated by the `abi` derive, so a layout is never numbered by hand: a layout fault shows only as a wrong picture.

Shaders are text in the repository.

### What building the frame taught (`pkg/gfx`)

- MetalFX wants the **negative** of the jitter. As written the error against a still of many samples was 3.20; with one axis or the other turned, 3.78 and 4.92.
- **A `cut` starts the jitter and the noise again**, or two pictures of one moment differ.
- A surface nearly edge-on to a lamp shadows itself unless it is moved along its normal by more the more it is turned.
- A check that a part is drawn must compare it with a plain repeat of the same picture. Before that `frame.sh` said GREEN with shadows, fog, mirrors, rain or glass missing.
- **A march over the picture sees only the near side of things.** Take what it meets for thick, and the floor behind the rim of a crate is dark; take it for
  thin, and a shoe gives no shade. It is as thick as three looks are long. Every measure in it is a slope and no step, or the grain leaves the edge ragged.
- **Shade is read from this frame's depth.** The port's source had only the last frame's, and there the shade of a foot lies where the foot was.
- On Metal a bind group with fewer buffers than the one before it can trap in bgpu v0.1.3 ([bgpu#11](https://github.com/Joseluk/bgpu/issues/11)); the shaders step round it.

## 9. Lessons

- One `discard` in a full-screen shader cost 2.9 of 5.6 ms on an M3, because hidden surfaces
  could no longer be skipped. Cut the mesh instead.
- One struct carries all sizes, and tests run at two scales.
- Judge every effect from the front, the side, behind, and in motion.
- Blend whatever switches at a threshold, or it pops.
- An upscaler does not average noise on things that move.
- A paced game hides its cost: at a steady 60 the chip slows its clock. Compare at full clock;
  judge smoothness by late frames.
- Fog lies before what glows too. A sign drawn as a clear painted film had tinted the fog in front of it as well, and looked richer than it can;
  lit by its picture it was milky, until the lamps beside it lit less of the air (`Lamp.in_fog`).
- Set the triangle budget in the recipe, before the place is built.

## 10. What was measured first

| Question | Answer |
|---|---|
| Deferred against forward+ with the same content, warm | Deferred in two passes is 0.3 ms faster; one pass cannot be written through bgpu |
| MetalFX temporal upscale to 2560×1664 | 2.5 ms without jitter, 2.9 with it |
| Do ray queries run through bgpu's Metal back end? | Yes: 660 to 800 million rays a second, cool, against a static scene. A skinned refit was not measured |
| How big is a pipeline archive, and how fast is it read? | 208 pipelines made by rule give an archive of 2.2 MB and libraries of 0.3 MB, read in 6 to 11 ms and 2 to 4 ms. A game's own count is not known |

## 11. Lights the bake does not hold (D-130)

*Moving spots with shadows are built. The flicker over a bake is not, since there is no bake.*

At night there is no sun, many lamps that can be baked, and a few lights that move.

| Kind | Where its light is | Shadow |
|---|---|---|
| A baked lamp (kerosene, sodium) | In the lightmaps and probes | Baked |
| Its flicker | A small unshadowed clustered light at the lamp and an emissive scale, on one curve. The bake holds the steady part: one dominant direction per texel cannot flicker | None |
| A moving spot (flashlight, searchlight, beacon) | Clustered: deferred, forward and fog | At most N at once |

- A light part says `shadow: Never` or `shadow: Wanted(priority)`.
- Presentation gives a shadow map to at most **N = 3** `Wanted` spots, by priority, then by size on
  screen. A lamp to all sides takes six (section 18). N is a budget in `gfx`. The grey room asks for six: it is a small place that nothing else is drawn in. Three spots took 1.29 to 1.76 ms of the 1.8 in the alley.
- A shadow fades in and out over about ten frames. Nothing switches in one frame (section 9).
- A spot's map is 1024² of 16 bits and is redrawn only when the light, or something in its cone, moved. With
  no sun, the 1.8 ms shadow line pays for the spots. In a level with a sun they share it and N falls.
- `lint` is to fail a chunk in which more than N lights of the top priority can be seen from one place,
  and to say where.
- A spot without a shadow must still not shine through a wall: its reach is cut by one physics ray
  (section 14). The ray goes past what is `.with` the lamp, and `look` names what else cuts it off.
- A lamp that is dark asks for no map and stands in no list.
- The choice of which spots get maps is presentation. It reads the snapshot and may differ between
  runs. What an enemy sees is never taken from it.
- None of this can be judged against Bloodshot as installed: it takes no spot, and a flame is taken only as
  a glow that lights by chance hits, too dark when small (section 6).

The far view is low LODs in a chunk's pack behind fog. The sky is a picture or a game's own function (section 18).

## 12. Reflections

One pass, the 0.9 ms line of section 2. The screen-space rays are built; the probes are not.

- Screen-space rays at half resolution against this frame's depth and normals, taking colour from
  last frame's lit picture, reprojected. Where a ray leaves the screen, or the surface is rough,
  the nearest reflection probes answer instead. A `Cut` event clears the history (chapter 14,
  section 6).
- **Wet changes the load.** Wetness lowers roughness nearly everywhere, so most pixels ask for a
  ray. Rays are cast only below a roughness threshold and within a distance; beyond, probes alone.
  That threshold is the first thing to turn when the pass is over its line.
- Forward surfaces that write the G-buffer (eyes, world type) are seen in reflections.
  Transparents drawn after this pass (rain, mist) are not.
- **The mirror settles (D-166).** One ray a dot sparkles where the surface is a little rough. A second pass looks at twelve neighbours, spread as wide as the surface's roughness mirrors at the
  distance the ray went, and leans on the frame before where that saw the same surface. A mirrored thing moves by where it is and not by where the surface is, so the history is looked up there.
  In the wet street of the ramen stall, over two seconds of a slow turn, the light of a tile of 64 dots changed from frame to frame by 1.81 steps of a byte before and 1.24 after, the
  worst tile by 12.4 and 6.2. That counts the camera's own movement, so none can be 0. It costs 0.21 ms.
- **How large water's shapes are** is a number of the material (`water_size`): a street of full size with puddles metres wide, or a model on a table.

## 13. Water (D-128)

*The simulation's half is built. Of the drawing, a flat face at the water's level is: clear or dark, with ripples in its surface, and it can be a planar mirror (section 18). The copy, what is bent under water, absorption by depth and the wake rings are not.*

The simulation holds the water; presentation draws it. The part is in chapter 12, section 8.

- **What presentation is given.** In the frame value: each `WaterVolume`'s box and level,
  interpolated between snapshots like everything else.
- **Drawing.** The top of a volume is one forward surface, drawn after opaque lighting and
  reflections and before other transparents. Per pixel: absorption by the depth of water behind it;
  refraction from a copy of the lit opaque picture, offset by the normal; reflection from section
  12 and the probes; two scrolling normal layers, wind and rain.
- **The copy** is a cost that no line of section 2 holds: about 0.3 ms. It is made only while a
  volume is in view.
- **Wake rings are presentation.** Presentation sees in the snapshot where a walker stands in a
  volume and how fast it moves. It keeps a fixed pool of 32 rings (place, first frame, strength)
  and adds each ring's normal in the water's shader by formula. There is no simulated height texture.
- **Bloodshot** is given a flat dielectric with absorption at the same level; ripples are frozen. It was given a pane of glass (transmission 1, index 1.5): taken, and the noisiest part of the
  picture at 256 samples. What is behind glass is not in its id and depth pictures, so `judge`
  cannot compare geometry under water. Absorption was not tried.

**Open water is another thing** (built; `kit.Water`, `pkg/kit/src/water.blood`): no box and no pane of glass, but a mesh of the game's that its own surface function lifts (`moved_of`) and paints. How it moves is data and one rule,
written for the world in Blood and for the chip by `Water.code()`, with a test that lays the two side by side dot by dot. The swell is not a train that goes straight on: a tool works out how many seconds a front needs to every place
(`land.water_field`, the first to arrive over a cost of one over the pace that the depth allows), and the wave at a place is the one that set out so long ago. So it bends, crowds and turns to a beach with no case of its own for any of it.
Each train goes a whole number of times into ten minutes, for a picture's seconds begin anew then. It is opaque: what lies under it is said by its colour. Bent light under water, and a camera below the surface, are not there.

Leans on reading the opaque depth while drawing against it (a read-only depth attachment, or a copy
of depth). The alley did it through bgpu v0.1.3 with a copy. Left open: a camera under the surface, caustics, shore foam.

## 14. Fog (D-129)

*Built in `pkg/gfx`. The ray for spots without a shadow is asked by `pkg/stage`, when the place is made and when a lamp moves.*

- **Measure along the ray, not along the camera's axis.** A cell's length is the true length of its ray; with depth alone the fog was about 40 per cent too thin at the picture's corners.
- **A grid of cells in view space**, about 160×104×64, filled by a
  compute pass: density from placed fog volumes and a chunk default, light from the shared
  clusters, ambient from the probes on a coarser grid. It is blended with last frame's grid; a
  `Cut` clears it.
- **A shadowed spot** samples its shadow map in each cell. Its cone has edges and things inside it
  throw shafts.
- **An unshadowed spot** lights cells only as far as its `reach`: one physics ray along its axis,
  cast by the simulation (chapter 12, section 6) and carried in the snapshot. The cone stops at the
  wall. It is coarse: the edge of a beam can still cross a thin corner.
- A second compute pass sums the grid from the camera outward. Deferred lighting and every forward
  and transparent surface apply it with one lookup.
- A fast-turning light smears in a blended grid. A light part may say `fast`, which lowers the
  blend in the cells it lights.
- **Bloodshot** 0.1.1 gives no fog through the installed program, so a fogged scene is compared with fog off
  in both renderers.

## 15. Transparents: rain, particles, glass, the surge (D-131, D-132)

*Rain, splashes, glass and, since D-166, fire, smoke, steam, sparks, dust, snow, fireflies and low mist are built in `pkg/gfx`, with their numbers in [`pkg/scenery`](../../pkg/scenery/README.md). Sheets of mist, foam and the surge were measured with stand-ins, in
short runs, and are not built.*

Order: water (section 13) and the surge with its foam, in a pass that writes depth, after a copy of
the opaque depth; then, in a second pass that this depth hides, glass, particles and rain.
**As built** glass and particles are one pass, glass first and writing depth. So **rain behind a pane is not drawn**, and it shows when a pane is near.
Two ways to mend it: rain first where a pane covers it, or panes without depth. (Drawn in one pass without
depth, mist and rain behind a wave showed through it.) Each applies fog by one lookup. None uses `discard` (section 9): shapes are cut meshes.

- **Particles are presentation.** Fixed pools declared per chunk, nothing allocated while playing,
  seeded from the frame count and never from the world's generator. The simulation sends only
  events in the snapshot ("a splash here, this strong"). Nothing in the simulation reads a particle.
- **Far rain.** Two or three sheets of streaks fixed to the camera, scrolled, lit by ambient and
  by the fog grid, so that rain flashes inside a beam. `pkg/gfx` has these and drops fixed in the world.
  Drops fixed in the world read as rain in stills of a fast turn, and sheets fixed to the camera read as
  scratches on a lens, so the world's drops are what is used. Nobody has yet watched them move.
- **An effect is a function that puts pools, a lamp or fog into a frame** for a place and a second: `scenery.fire(mut f, at, seconds, lamp)`. Particles that are born in a place go their own way from there by formula, so nothing is
  kept, a rewound second looks as it did, and `weight` takes an effect away with no jump. What sways must not sway by the numbers its place is made from, or it draws strands. Two fires need a pace each, or they waver together.
- **Near rain.** Splash sprites from a pool on up-facing surfaces near the camera.
- **Glass.** Forward, refracting, with the streaks of section 4.
- **Mist and foam.** Soft sprites and scrolling layers. Four sheets of mist over 55 per cent
  of the picture cost 0.2 ms. A half-size buffer joined by a depth-aware upsample saved nothing
  there, so it is not built until a dearer mist is measured to need it. What does save is giving a
  particle pool a weight that a sequence can bring down while something large fills the picture:
  blended, never switched, or it pops.
- **The surge front** is an animated-vertex mesh: positions and normals for each frame of a clip,
  quantised, blended between frames, played by a sequence's time read from the snapshot. Its foam
  is scrolling layers on that mesh. It is authored offline in Blender through Baku (ba 0.7.5 has
  `bake.physics` with a fluid solver) and cooked by a new step (chapter 14, section 3). The level
  it raises and the debris it carries are simulation (chapter 12, section 8).

The vertex stage was shown reading its frames from a buffer through bgpu v0.1.3: 100,000 triangles,
24.8 MB for 4 s. The front costs 0.83 to 0.91 ms, most of it not overdraw; fewer triangles with
distance and doing without the depth copy are the two things to try. Not shown: that a fluid bake
gives one fixed grid of points through a whole clip, which this format needs.

## 16. Type and UI (D-139)

*Not built, but for the words of the last part.*

- **No font system at run time.** A line of type is an asset. Baku sets it in Blender from a font
  file and exports a mesh, or a distance-field texture for a quad, with its recipe (chapter 14).
- **World type** (words that stand in the scene): forward surfaces on a locator, drawn with the forward
  hero pass, so they write the G-buffer, take fog and are seen in reflections.
- **Screen type** (a title, prompt glyphs): quads in "UI and composite", after the upscale, at the
  output's size. A fade is a parameter.
- Text that changes at run time is below.

### Words that change while the game runs (D-161)

*Built: [`pkg/text`](../../pkg/text/README.md) lays them out, `gfx` draws them in both its paths (`Frames.write`, `Gpu.write`), and the grey room has a prompt, a line and a menu.*

- **Plain items.** A subtitle, a prompt and the pause menu become a list of boxes and letters, 48 bytes each, and one picture of
  2048 by 2048 bytes that holds how far each dot of a letter is from its edge. No chip is needed to make or to test them. A
  frame whose words have not changed asks for no memory.
- **Where.** Last in the frame's last pass, at the output's size, so the upscale never sees a letter. One pipeline, one draw, and no pass of its own. The small renderer has
  the same words, for a machine that cannot draw the deferred frame needs its menu too. A picture for which nothing was written costs nothing.
- **Light, not bytes.** That pass writes to an sRGB target, so the chip blends light. A dark plate then covers less than its number
  suggests: over white, one of 0.82 leaves pure white words a contrast of 4.5 to 1, the least that is asked for. The plates are at 0.9.
- **The judge** (`check_screen`) takes the picture behind the words to be anything from black to white and asks for 4.5 to 1. It also
  finds words cut, broken, over each other, under a plate, off the picture, too small, or with a letter missing, and lines that
  are gone before they can be read. It found the first colour of the speaker's name too faint, at 3.4 to 1.
- **Time** is the tick's. A subtitle has a first and a last tick, so a replay shows it on the same ticks.
- **The chip and the software painter agree**: no byte is further than 2 from the other's, on an Apple M3 and with Linux's software driver. The shader mixes the atlas's texels itself, for each chip's sampler rounds in its own way.
- **Not there**: letters that join or run from the right, Chinese signs, a second weight, signs of gamepad buttons, the mouse in the menu, settings.

## 17. The frame in weather, and presentation's own budgets (D-142)

*The first table was measured with stand-ins; the second is still estimates.*

What each part of the weather draws on:

| Thing | Line of section 2 | Asked beyond the line (estimate) |
|---|---|---|
| Wet surfaces | G-buffer | none |
| Three spot shadows | Shadows | none without a sun |
| Rays on wet ground and water | Reflections | none: 0.27 to 0.44 ms of the 0.9 |
| The copy for refraction | none | 0.2 ms (0.12 to 0.24) |
| Cones in fog | Volumetric fog | none: 0.44 to 0.55 ms of the 0.9, all seven lamps asked in every cell |
| Rain, mist, foam, the surge | Transparents and particles | rain and splashes none (0.2 ms); with a surge filling the picture 0.65 ms, or 0.45 with the mist brought down (1.35 and 1.15 ms in all, short runs) |
| Morph heads | Skin scattering, hair, eyes | small |
| Skinned figures | G-buffer and Shadows | none: six figures with one morph head 0.7 ms in all |

Added up at the worst moment, the surge in view, what is still asked beyond the lines is the copy and the
surge: 0.65 to 0.85 ms of the 1.1 of headroom section 2 has. No surge has been measured at minute twenty. If
a real scene runs short, the output's size gives most back: it touches 4.2 ms of the frame. A third shadowed
spot gives 0.45 to 0.6, and fog depth, ray distance and particle size 0.5 or less each.

Presentation's share of the CPU and of memory. The tick's table and the whole memory table are in chapter 10, section 12.

| Budget | Estimate | Measured |
|---|---|---|
| Interpolation, IK, faces, culling, command encoding: wall time on the performance cores | 3 ms a frame | no |
| Render targets and history | 0.4 GB | the alley: 95 MB, summed from sizes |
| Shadow maps | 0.2 GB | the alley's three maps: 12 MB |
| Fog grids | 0.05 GB | the alley's grid: 25 MB |

## 18. The look is the game's (D-174)

*Built in `pkg/gfx`, said by a game in `kit`, tried on one small stage in [`pkg/looks`](../../pkg/looks/README.md).*

The rule for all of it: the engine gives the mechanism, every number and every choice is the game's, and what is ready-made is ordinary values over what a game can also say itself. A test holds each ready
effect of `kit` to the same numbers as `scenery`'s, so a fire is no more than a list that one can copy.

**What nobody asks for costs nothing, and changes nothing.** The passes that light (lighting, the fog's cells, clear things, particles) have two forms of one text (`src/lighters.blood`). The plain one draws every frame that asks for
none of the below, and draws it as it did, to the dot. A switch asked while the chip runs did not do that: with the sky's code beside it, switched off, the compiler ordered its sums otherwise and dots moved by a step of a byte. The
pictures of the lens, the mirrors and the far light's maps are made on the chip at the first frame that asks. Every pipeline is made with the layer; those of a game's own shaders when its place is made.

| Part | How | What it does not do |
|---|---|---|
| **Lens** (`optics.blood`) | After the upscale, before the glare. A circle by the opening in metres and the distance it is set to; 30 looks at half the size, nine dots sharing nine sets; what is sharp throws nothing about. Streaks along the longest movement of a tile of 32 dots, the camera's part and the things' each by its own time | One gather for before and behind: at the rim of something soft that is near, what lies behind it is guessed. What is seen in a mirror or through glass is as sharp as the mirror and the glass |
| **Sky** (`dome.blood`, `sky.blood`) | Twice as wide as high, from an `.hdr` file or a function. Worked out on the processor when the place is made: six copies of growing roughness for what mirrors, nine numbers for what is dull. Two at a time, one turning into the other | It is infinitely far off and goes through walls: boxes shut it out (`Shut`), softly from their sides inward. **What leaks:** a room with no box has the whole sky in it; near a doorway the box's edge does not know where the door is, so the wall beside it is as light as the opening; what goes about, a car, a boat, a market stall, takes the light from around off the ground under it (`Shut.under`, `kit.Shown.shades`), and without that floats on a grey day. A sky may light by another picture than it is seen and mirrored as (`Dome.lit_by`, `kit.OwnSky.lights`): chrome wants a dark ground with an edge, a face in the shade a warm one. A sun in the picture gives no shadow |
| **Far light** (`star.blood`) | One to three boxes of shadow, set by whole dots, drawn again only when something in one moved. Its edge gets soft by how far off what throws it stands | Light on what is inside a wall thinner than two dots of its map. One such light |
| **Planar mirror** (`planar.blood`) | The scene once more from behind the mirror, forward, with clusters of its own and depth reckoned from the mirror on. The surface's own ripples lean it, its roughness blurs it over five copies | Clear things, particles and other mirrors are not in it. At the flattest angle a line one dot high shows at the foot of a wall |
| **Skin** (`flesh.blood`) | No pass of its own: light goes round the edge by a width for each colour, and through what is thin by the lamp's own map | The light of one wrinkle does not run into the next. A lamp without a map shines through nothing |
| **Surfaces** | A game's function paints a picture when the place is made (`kit.OwnPaint`), colour, height, roughness, metal and glow, from noise in plain code; or PNG files. The sixteen patterns are of the same kind: a function that is given a place | A picture is square and repeats |
| **Particles** | Every number of a pool, a picture of one's own that may turn and be a film | They do not meet anything |
| **Shaders** (`own_shaders.blood`) | A surface function in a G-buffer pipeline of its own, and one more for mirrors; and a last look inside the tone map, which may ask depth, normal and colour anywhere. Eight in all. A fault is said with the game's own line and the thing is drawn without | What moves no points: a surface function cannot bend a mesh. Clear things and those with holes are not drawn by them. Where such a surface glows over a fifth of white, its glow is all it shows |

**What it costs.** Apple M4, macOS 27.2, 1920x1200 from 1280x800, December 2026, by `tools/quiet.sh run pkg/looks/tools/looks.sh cost`: milliseconds of the chip, the middle of 36 frames with the part and of 36 without it, by turns. Two runs
of the last lines were up to 1.0 apart; what lies between them is said as from and to.

| Part | Adds | The frame with it | Without | Adds on an Apple M3 |
|---|---|---|---|---|
| Lens, one thing sharp | 2.4 | 10.8 | 8.4 | 2.2 |
| Streaks: the camera turns / only things move | 2.2 / 1.3 | 9.3 / 8.9 | 7.2 / 7.6 | 2.5 / 1.4 |
| Sky, seen, lighting and mirrored: at dusk / by day | 1.0 / 0.3 | 8.8 / 5.2 | 7.8 / 4.8 | 1.3 / 0.4 |
| One sky half turned into another; or its colour in the fog as well | 1.1 | 8.8 | 7.7 | 1.3 |
| Sun: three maps / one | 1.5 / 1.3 | 6.7 / 6.5 | 5.2 | 1.8 / 1.6 |
| Moon through a cloth; sun in haze | 0.5; 0.8 | 4.8; 5.6 | 4.3; 4.9 | 0.6; 0.9 |
| Planar mirror: a pool / a glass on a wall | 0.3 / 0.2 | 9.6 / 7.8 | 9.3 / 7.6 | 0.3 / 0.2 |
| Skin, a face that fills the picture | 0.5 | 6.1 | 5.6 | 0.6 |
| A surface function on one wall | 0.2 | 9.0 | 8.8 | 0.3 |
| A last look: ink / coarse dots | 0.3 / 0.5 | 9.1 / 9.2 | 8.8 | 0.5 / 0.6 |
| **All of it in one picture** | **6.8 to 7.0** | **15.3** | 8.3 to 8.5 | **8.3**: 17.5 with, 9.3 without |

| Quality | All of it: the middle, and the 99th of 100 | The same place with none of it | On an Apple M3: all of it; none of it |
|---|---|---|---|
| 3 | 15.9 to 16.3, 16.7 | 8.3 to 8.6, 9.1 | 17.6, 18.6; 9.2, 9.8 |
| 2 | 12.9 to 13.9, 15.1 to 16.7 | 7.2 to 7.6, 8.0 to 8.9 | 14.6, 15.4; 8.0, 8.6 |
| 1 | 8.1 to 8.9, 8.3 to 9.1 | 5.1 to 5.7, 5.3 to 5.9 | 9.3, 9.9; 5.8, 6.3 |
| 0 | 4.0 to 4.4, 4.2 to 4.6 | 3.4 to 3.5, 3.5 to 6.5 | 4.4, 5.0; 3.7, 3.9 |

The 99ths at quality 3 are of the second run alone: in the first something else was on the machine, and they were 18.4 and 17.0.

A mirror's cost is that of what stands behind it: this court has few triangles, and a street in a glass will take more. What asks for none of it is as quick as before: the ramen stall 8.68 and 8.73 where the program before had 8.77 twice, the proof
place 9.06 and 9.13 where it had 9.09 and 9.28.

**What is to stand together.** Not all of it at full quality: that is 15.3 ms on an Apple M4 and 17.5 on an Apple M3, where 13.5 are to be had. The M3's column is one run of the same command on a MacBook Air on mains power, 28 December 2026, begun at a load of 3.9; what a part adds there is a seventh to a quarter
more than on an Apple M4; the lens takes a little less. Beside a frame of ten milliseconds that leaves about three: a sky with a sun of one map and skin; or a lens with a mirror and a surface of one's own; streaks only for a moment. A place that is plainer than the
stall has room for more. At quality 1 all of it fits.

**On a page** all of it is there: the test yard's tape came to the hash of the Mac in Chrome 159 with no window, and its last picture was 0.6 of 255 apart in the mean. At 1920x1200 one frame followed the other in 16.7 ms, 17.6 for the 99th of 100, and in 8.1 with no rate to keep (Apple M4, December 2026, on a quiet machine). Two things differ. The upscale is our own, as
everywhere but on Metal. And a browser tells of a shader's fault some frames later and does not say whose it was, so there the picture stops and the small renderer goes on; on the Mac the line is named. Find the fault there first.

**A lamp to all sides throws shadows when its game asks for it** (`round_shadow`, D-183). It has six maps, one to each side of a cube, a little wider than a quarter turn so that a soft look near an edge stays in its own map: there are no seams. Each map rests by itself, by a hash of the lamp and of what it sees, and a side that lights nothing in the picture is not drawn.
Cones and lanterns have their maps out of one store, 1 to 32 of them, whose number and dots the light file says. What is asked for is ranked by its priority and then by how large its light is in the picture; for a lantern that is reckoned from a place half its reach ahead of the camera, so that of several one stands among, those ahead come first. A lamp has all
its maps or none. Who has none is named in the receipt. The store is there from the first lamp that asks and is given back as every picture is (D-187): a place where none asks has none. A light of the game's own (`light_of`) is handed a lantern's light with its shadow in it, as a
cone's is.

**All shadow maps have 16 bits a dot** (`MAP_BITS`), those of suns too. Every chip smooths them, where an iPhone smooths 32 only from the A17 on, and they are half the bytes. A lamp's map begins at 3 thousandths of its reach and no nearer than before, so that at its reach a place is known to a quarter of a hundredth of the way.
Against 32 bits, in 18 pictures of five places (the starter's yard, a lantern in it, a street with a lantern that reaches 34 m and a beam that reaches 70, the Pump House, Marble at noon): 0.01 to 0.10 of 255 apart in the mean, at most 0.05 per cent of the dots more than 8 of 255, all of them on the edges of shadows, and no speckle and no gap. A map that is drawn has one pass, cleared
at its beginning, and a map that rests has none.

What it costs the chip, in milliseconds a frame (MacBook Air M3, off screen, a film at 1920x1200, December 2026, on a quiet machine). Lanterns at rest cost the looking into their maps; those that move, swinging on a wire, have all six drawn anew every tick.

| Things near | No lamp | One, no shadow | One, at rest | One, moving | Four, no shadow | Four, at rest | Four, moving |
|---|---|---|---|---|---|---|---|
| 20 | 8.33 | 8.38 | 9.33 | 9.62 | 8.53 | 10.86 | 11.90 |
| 300 | 8.77 | 8.82 | 9.88 | 10.03 | 8.95 | 11.59 | 12.66 |

The table was taken while the maps had 32 bits. With 16 it was timed only on a busy machine, 300 things and nine films each: the quickest were 11.33 against 11.57 for four at rest and 12.35 against 12.65 for four that move.

With `bulb: 0.0`, a sharp shadow that is looked up without the search for its width, one at rest is 9.02 and four are 9.73. A place with no such lamp takes what it took before (8.32 and 8.79), and its pictures are the same to the byte. A small thing near a wide lamp is the hard case: the limit on how much of a lamp one thing may hide, which cones have, gave a post's
shadow a hard edge three metres on, so a lantern looks over more of its lamp and has a limit of its own.

## 19. A frame pays only for what it uses (D-187)

**What is absent is not there.** `Frame.needs` (`pkg/gfx/src/needs.blood`) tells from the frame alone what must be there: a yes or a no for each extra. The pictures (`sheets.blood`), the pipelines (`kits.blood`), the bits
that the shaders ask and the count of bytes all go by it, so none can say another thing than the next. An extra is needed when the frame asks for it and something in the place shows it. Each such case is exact: from a
roughness of 0.6 on a surface mirrors nothing at all, so where the smoothest dot of the smoothest thing is over that no ray is sent; a picture that makes a surface smoother is looked at once, when it is brought. Marble,
the Pump House and the test yard are drawn to the dot as they were before, by our own upscale and by MetalFX.

**When it is made.** Pictures come with the first frame that needs them and go when none has for 240 frames, so a turn of the head makes nothing anew. Shaders come once. A place hands over, while it loads, a frame for
each look that it can turn into, with every effect going on, and one with all of them together: no pipeline is made while somebody plays (D-110), and a test draws a storm, steam and a lens to see that.

**The count.** The bytes that each pass writes and reads and that all pictures hold are a table, in the README of [`gfx`](../../pkg/gfx/README.md#a-frame-has-only-what-it-needs) and to the letter in `weight_tests.blood`.
The same test draws each row and asks the chip how many pictures it has and how many bytes it set aside for them.

**A light of the game's own, or none.** Two more kinds of shader beside those of section 18: what a surface throws back of one lamp's light, and the curve from light to picture. With either no light of ours is
reckoned: the engine still finds which lamps reach a dot and whether a shadow lies there. If the frame then has no air, glass, particles, glare or lens it is short (`short.blood`): one pass over the things, light and
curve and words in it, straight to the screen; each dot from four if edges are to be smooth, which in tiles moves no byte more. Enlarged, or with a last look that asks for other dots, it is two passes. With any of our
extras the same functions light the long frame.

**What it costs.** One yard, four light files, off screen on an Apple M4 on a quiet machine (29 December 2026): the median of the chip's time for ten moments of one tape, each after 27 frames; bytes counted.

| The yard's light | 1920x1200, ms | to and from memory, MB | held for the frame, MB | 2556x1179, our own upscale, ms |
|---|---|---|---|---|
| ours, as `duniya new` has it: rain, air, wet ground, glare | 7.61 | 117 + 131 | 111 | 6.88 |
| a cartoon of its own light, three steps and ink | 1.7 | 37 + 40 | 37 | 2.04 |
| one bit, 230,400 dots as blocks | 0.52 | 16 + 13 | 16 | 1.14 |
| no light, every dot from four | 0.37 | 9 + 0 | 9 | 0.46 |

The first row was 7.71 ms with the program before (four turns each, 7.4 to 8.1 and 7.3 to 7.9), the Pump House 8.1 and 8.2 before and after, Marble 7.0 before and 6.5 after: it has no air and, for most of its way, nothing clear, so it gives back 57 MB. No phone has timed any of it.

**Dots that follow the time.** Between a least and a most of the game's own, held under so many milliseconds (`steady.blood`). The chip's own marks of a frame are fetched two frames later, so nothing waits; what a frame waited for the one before is not counted
as its own. Twenty-four frames are looked at together and three quarters of them must be quick enough. Too slow: down at once, as far as the dots alone say, ten steps from most to least. Easy for two seconds and a half: up by one step,
an eighth of the dots or less. After it had to go down nothing goes up for ten seconds, and for twice as long each time that it has to again soon after, up to five minutes: a place that is heavy and light by turns of five seconds has 15 changes in ten minutes and not 120, and ends with what its heavy part bears. Our own upscale does it, for its history is as large as the screen and lives on through a change;
MetalFX is made for one size. The window says at its end what was chosen and how often. `look`, a take and the judge of a tape always have the most.

## 20. Several views of one frame (D-188)

A frame can name up to eight views (`gfx.Frame.views`, `views.blood`): each a camera, a place as shares of the picture, what of a frame it wants (its `Parts`, and a light, a curve and a way to its size of its own), or a
picture that something in the world wears. A later one lies over an earlier one. One of no width costs nothing. With none the frame is what it was, and one view of the whole picture is that frame to the byte.

**Once a frame:** figures are bent, things, materials and lamps are handed over, and lamps' maps are drawn. A lamp is chosen by the view that sees it best, and has its map if any view wants shadows. The maps lie on the frame's own `Sheets` and are lent to the views (`Studio.lend`); of a lamp to all sides those of its six are drawn that light something in any view, once for all of them. **Once a view:** which
things lie in it, the lamps' clusters, the maps of the far light (they lie round where one looks from), air, mirrors, corners, glare, and what is kept from one frame to the next. Each view has its own `Sheets`, so what it
does without has no picture and no pass (section 19), and what weighs a frame weighs all of its views.

**Dots.** All views together have as many reckoned as one picture has: each is as fine as the whole would be. The view that takes the whole picture is enlarged as a frame's only one is; the others by our own upscale, for
a scaler of MetalFX takes a quarter of a second to make and a view may come and go. While a view grows or shrinks it is drawn at the size it has and drawn out; when it has rested for eight frames its pictures are made
for the new size. What is not drawn for 120 frames is given back.

**A screen in the world** is drawn before what looks at it, and only when some view sees something that wears it. A screen that is seen in itself is drawn again for each depth, up to the number that is said (four at most), and
beyond it is dark. Each is laid into the place's own album with its smaller copies, so it is looked at as every other picture is: a mirror, and later the far side of a door, take the light itself and are not bent twice.

**A budget for them.** A picture in the world is drawn for all the dots of its own picture (512 or 1024 each way) and seen on far fewer, so fewer dots alone save next to nothing: what it costs is what stands in
it. A view may be so many times coarser than the frame (`View.coarse`, `kit.Pane.coarse`), and leave out what is less wide than so many of its dots (`View.least`, `.least`); a frame may draw at most so many of them
(`Frame.screens`, `kit.Fine.screens`), those first that have waited longest, while the others keep the picture they have. After a cut, and where one comes into sight, nobody waits. What a resting one is
enlarged by later is the camera it was last drawn with. A driving game's three mirrors then cost what one does; so do a guard's six monitors.

**A drawing.** A view with no light, nothing kept over time and none of the extras is one pass over the things, each dot from four: a map in a corner costs next to nothing.

**What it cannot do yet.** Things are sorted out for each view by its own camera, so four views of a place with very many things draw each up to four times, each with the mesh that is fine enough for its own dots; what stands lies on the chip once for all of them (section 21). Smoke and rain are as many in each view as in one picture. A view in the
world is not seen in a flat mirror's picture anew: the mirror shows what the screen shows. `present` tells what the chip took for the whole, not for each view.

**What it takes.** `pkg/gfx/tools/views.sh`: the proof place on a picture of 1920 by 1200, 1306 by 816 of its dots reckoned, frames back to back on a quiet M3, 200 of each in five rounds that take turns. Milliseconds of the chip, the middle
one and what one of ten is over:

| | whole | without shadows, haze, small things, mirrors, corners, glare and blur |
|---|---|---|
| one, nothing said | 8.5 (9.2) | |
| one, named | 8.2 (8.6) | 4.7 (4.9) |
| two beside each other | 7.7 (8.0) | 3.7 (6.6) |
| two and a map in a corner | 7.7 (7.9) | |
| four | 8.9 (9.1) | 4.2 (4.2) |
| four at half the dots | 6.8 (7.0) | |
| four drawn and not lit | | 4.0 (4.0) |

The same on a quiet Apple M4, 40 frames of each in three rounds: one 7.4, one named 7.0, two 6.7, two and a map 6.5, four 7.8, four at half the dots 5.8; without the extras one 4.2, two 3.3, four 3.6; four drawn and not lit 3.4. In one of the
three rounds four took 13.4; nobody has looked why.

So the dots are what costs, and they are shared out: four pictures take a twentieth more than one. Two take less than one: they are enlarged by our own way and not by MetalFX, there is a gap, and the second looks at another part of the place;
which of these it is was not taken apart. A map in a corner is lost in the noise. But four drawings that fill the picture take nearly what four that are lit and have no extras do: a drawing is worth it for a small picture, not for a large one.

## 21. What stands still is told once, and what is small has fewer triangles (D-190)

**What stands** is told once and stays on the chip (`pkg/gfx/src/stand.blood`). The caller's keeper has it in groups of at most 64 things that are near each other; a frame names the groups by a number made of what is in
them, and brings along only those that no frame had before. So a frame still says everything, in whatever order frames are drawn, and 100,000 things are 1,600 numbers. A thing that begins to move leaves in that picture and is
told anew from then on; one that has rested for eight pictures is back. The chip draws both from the same bytes, so nobody sees which way a thing went: a test compares fourteen frames to the bit.

**What is seen of it is chosen on the processor**, for each view by one function that says of a ball whether it is outside, partly inside or wholly inside (`seen.blood`): each of a picture's cameras, a mirror, a cone's map, each of a lantern's six, the
far light's. It is asked of the groups first, so most things are never asked. One view more is one function more. A map whose groups and movers are those of the frame before is not even listed. It needs nothing that a browser
lacks. Drawing the near ones first was tried and gained nothing on an M4, for coarser meshes sort near from far already. What is hidden behind other things is drawn all the same: nobody has measured what leaving it out would give.

**Coarser meshes** come by themselves when a place is made: a mesh of 128 triangles or more has a few behind it, each with about two fifths of the triangles of the one before (`fewer.blood`, from Bones). The edge whose loss moves the
surface least goes first; borders and the seams of pictures stay; the same mesh gives the same bytes on every machine. With each goes how far it is off: its surface, and what looks different on it, on a dull thing, on one that
shines and on polished metal. It is drawn where that is less than one dot of what is shown, an outline half a dot. A shadow map goes by its own dots, a quarter of one: with a whole one a pin near the eye had too thin a shadow. What is clear,
has holes, or shines like a mirror stays as it is. A game says of a piece `.coarse(3.0)`, `.coarse(0.0)` for never, and `coarse` in `kit.Fine` for everything; at 0 a picture is to the bit what it is with none made.

**A level's stage** looks at a picture's time only at what stirred in the last tick, what does not rest yet and what hangs on a lamp. A level holds 5,000 pieces.

**What it costs.** A night street with six shadow maps and 24 small lamps, 1920x1080, without fog and mirrors, on an Apple M4 (29 December 2026): the median of 90 frames, two rounds that take turns with the program before, on a quiet machine; the balls of 480 triangles.

| In the street | processor before, ms | now | chip before, ms | now | triangles in the picture before | now |
|---|---|---|---|---|---|---|
| nothing more | 1.2 | 1.2 | 5.0 | 5.0 | 300 | 300 |
| 10,000 balls at rest | 3.4 | 1.3 | 8.2 | 6.1 | 4.9 million | 1.0 million |
| 100,000 balls at rest | 22.8 | 1.5 | 34.5 | 12.7 | 48.8 million | 9.9 million |
| 3,000 balls that move | 1.9 | 2.0 | 8.5 | 6.1 | 1.5 million | 0.3 million |
| 10,000 balls that move | 3.6 | 4.1 to 4.3 | 16.9 | 8.4 | 4.9 million | 1.0 million |

What moves is dearer for the processor than it was, by half a millisecond for 10,000: a mesh is chosen for each of them in each of seven views.

The same 100,000 seen from one, two and four places at once, each a part of the picture (section 20): 1.2, 2.0 and 3.1 ms of processor, 12.3, 15.5 and 20.7 of chip, 9.9, 17.4 and 23.0 million triangles. Nothing of what stands is sent again.
Marble, the Pump House and a new game's yard take what they took: 5.9, 7.0 and 6.3 ms of chip at 2556x1179 with our own upscale, before and after, the middle one of seven moments of a tape. Making their coarser meshes takes 20 ms at the start of
Marble and 70 at that of the Pump House.

A town of 5,000 pieces, 1,129 of them in the picture, at 1920x1248: a tick takes 0.84 ms, most of it the snapshot that its hash is made of and that a finished game does not take (D-194: 0.27 ms for 1.08 on an M3); telling the picture 0.005, packing and sending it 1.3, the chip 4.4.

`look frame many --still 100000 --bare` prints a row. The finished games are other by no more than an rms of 0.5 of 255 (22 pictures); on a walk past 60 balls, through every place where one mesh gives way to the next, 83 of 100,000 dots
are off by more than 24 of 255.

## 22. People, and whatever else has joints, hang on them (D-197)

**One mesh for all who wear the same.** A thing may name a pose of its frame (`Thing.pose`, `pkg/gfx/src/hung.blood`): the vertex stage then takes each point of the mesh to where the joints have it, in the picture and in every
map, and to where they had it in the frame before. Nobody is bent into points of their own first. That way had a wall: each figure had two more sets of its points, all in one list, and a list on the chip ends at 134 MB, which
was about 150 people. The list of joints grows with the frame, as that of things does. A mesh names its parts and a pose says their colours, so those who are dressed alike but for the colours share it. The engine finds that out from
the clothes; no game says it.

**How somebody is built** (`kit.Build`) is carried by the bones, so it breaks no sharing. The figure is ticked where everything is as much smaller as its legs are longer: its place, its speed and the ground it asks for are
divided by them, and what it does is as much larger again. So the stride goes with the leg (for legs of 1.207 and 0.775 the steps are 1.207 and 0.775 times as long), and the soles are where the ground is. The trunk has what legs and head leave of the
height. The world knows nothing of it: whoever walks is met as before, and one of whom nothing is said has the very bones there were.

**What has joints has coarser meshes too.** A point that follows the wrong joint goes astray when that turns, so each joint counts, or a knee would be cut short. The threads that a coat hangs by count a quarter: each goes almost as its
neighbours do. Counted whole, a coat of 3,312 triangles was said to be 51 mm off; in a walk, a run and a crouch it is 9 to 20, and now it says 25.

**In a map** who hangs on joints is as fine as one sees it: the shadow may be two dots of the picture off, seen from as near as it may fall, a height and a half before them. A shadow's edge is softened over more than that. Who
is nearer than some four metres throws the shadow of the finest mesh. All else goes by the map's own dots, as in section 21.

**Models from files** hang in the same way. Each that a game shows plays its clip at a moment the game gives (`kit.shown(..).plays("wave", seconds)`), and those of one file who stand alike are reckoned once, so a wave through a stand of
thousands is as many poses as the clip has sixtieths.

**What it costs.** People in rows from four metres on, a sun and two round lanterns with shadows, 1920x1080, on an Apple M4 on a quiet machine (29 December 2026): the median of 40 frames, the span of three to six rounds.

| People | one view, chip ms | of it maps | four views, chip ms | telling, processor ms | packing and sending |
|---|---|---|---|---|---|
| 24 | 7.9 to 8.0 | 0.7 | 11.4 | 0.35 | 1.4 to 1.5 |
| 100 | 10.3 to 10.4 | 1.9 | 15.2 to 15.4 | 1.4 | 2.2 |
| 300 | 13.1 to 13.2 | 2.6 to 2.7 | 20.7 to 20.9 | 3.8 to 4.1 | 3.3 to 3.5 |
| 300 with `.coarse(4.0)` | 9.7 | 0.9 | 13.7 to 14.1 | 4.0 to 4.1 | 3.3 to 3.4 |
| 300, hung, each with meshes of their own and none coarser | 22.6 to 24.4 | 16 to 17 | 50 to 55 | 6.4 to 7.7 | not taken |

One dot stands for whoever says nothing: in a crowd the last bit of quality is a third of the chip's time, and `.coarse(4.0)` is there for the maker who has one. Enlarged three times it can hardly be told from 1 on people who
walk.

A tick with 300 who walk takes 3.5 to 3.9 ms. By a profile (its shares, not its times: the machine was not quiet) 26 of 100 are finding the way, 25 choosing the next step from the clips, 13 what goes between the game and the
engine for each of them, 9 standing the figures on the ground, 7 moving the bodies, 4 looking people up by name.

**Open: the processor.** Tick and telling are 7.3 to 8 ms for 300 together, and 4 is what a game should pay. Three things are known and not built: poses kept over several pictures for whoever is small in them, as a coarser mesh is;
the choosing of steps spread over ticks; and names looked up once.

## 23. Sources

- Iwanicki, "Lighting Technology of The Last of Us", SIGGRAPH 2013.
- Doghramachi, "Lighting Technology of The Last of Us Part II"; Saraswat, "Low-Level Optimizations"; Kovalovs, "Volumetric Effects"; Brinck and Tang, "The Technical Art", all of The Last of Us Part II, SIGGRAPH 2020.
- El Garawany, "Deferred Lighting in Uncharted 4", and Xu, "Temporal Antialiasing in Uncharted 4", SIGGRAPH 2016.
- McAuley, "Rendering God of War Ragnarök", GDC 2023.
- O'Donnell, "Precomputed Global Illumination in Frostbite", GDC 2018.
- Ubisoft, "Raytracing the world of Assassin's Creed Shadows", SIGGRAPH 2025.
- Apple's sessions on Metal, MetalFX and ray tracing, WWDC 2019 to 2026.
- McGuire and others, "A Reconstruction Filter for Plausible Motion Blur", 2012; Karis, "Real Shading in Unreal Engine 4", 2013; Ramamoorthi and Hanrahan, "An Efficient Representation for Irradiance Environment Maps", 2001; Worley, "A Cellular Texture Basis Function", 1996; Perlin, "Improving Noise", 2002.
