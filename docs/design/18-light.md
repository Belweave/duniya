# 18 — Light

The [deferred frame](13-rendering.md) can trace diffuse light in the room around the eye. Nothing is baked. In a game's light file, set `fine: kit.Fine { bounce: .At60 }`. For a frame written directly, set `gfx.Frame.bounce`. The choice is presentation only.

| Setting | Grid | Spacing | Radiance rays per probe per frame | Old light kept |
|---|---|---|---|---|
| `.Off` (default) | none | | | |
| `.At60` | 20 × 8 × 20 | 0.95 m | 32 | 72% |
| `.At30` | 28 × 10 × 28 | 0.65 m | 64 | 62% |

A game can give its own numbers with `.Grid { count: [18, 8, 18], spacing: 0.8, rays: 48, history: 0.65 }`. The names are targets. Measure the whole game at its own size. `duniya film --costs` measures the difference with the part left out.

## One frame

The idea of a grid refreshed by rays, with visibility at each probe, follows Majercik et al., [Dynamic Diffuse Global Illumination with Ray-Traced Irradiance Fields](https://jcgt.org/published/0008/02/01/) (2019). Here each probe stores six colours and fourteen planes. The shader and grid are Duniya's own.

The Metal path builds a tree of indexed triangles once per rigid mesh and places those trees again when something moves. It includes things behind the eye. Skinned figures receive the light in the same pass as the room. They, glass and cutout surfaces are absent from the ray scene.

Each probe first casts six rays along the axes and eight along the diagonals to find the planes of nearby walls. The radiance rays sample a sphere, rotating every frame. A miss sees the sky. A hit takes the surface's glow and its diffuse colour times what reaches it from the sun, the lamps and the last grid. Each direct source has a visibility ray. Each frame thus carries the light one bounce further.

Six cosine-weighted averages store irradiance divided by π. A constant white field stays white. The eight probes round a point contribute in proportion to their trilinear weights, rejecting points beyond a wall. A probe knows its walls as planes without an end, so a slat set a little behind a beam would be beyond the beam's plane for every probe, and black. One short ray from each lit dot along its normal therefore finds free air first, and the light is looked up there: at half of the free way, at most a third of a cell. At the edge the frame fades to its usual ambient light. The grid moves by whole cells. Only matching world positions keep history. A cut empties it and restarts the ray sequence.

## Half the rays, and mirrors

`fine: kit.Fine { bounce_half: true }` asks for the free air from one dot of four, in a pass before the light. A dot takes the answer of a neighbour on its own surface: as far off, and facing the same way. There is then no ray in the lighting shader, and that is most of the gain. `mirrored_room: true` sends one more ray where a smooth surface mirrors what the picture does not show, and shades what it meets as a probe's ray does. Rough surfaces then mirror the bounced light from that way and not the open sky, which used to shine on walls in the shade. What is seen in a mirror so has no surface shader and no light from its own mirrors.

Both are off unless a game asks. In [the wet lane](../../examples/wet-lane/README.md), 1,500 things and 11 lamps at 1920 × 1200 on an Apple M4, `.At60`, 31 December 2026, medians of the chip's clock over 100 frames, one run each: 26.2 ms with a ray from every dot, 21.7 ms at half size; 0.07% of the dots of a picture differ by more than 8 of 255. `mirrored_room` costs 1.5 to 2.5 ms there.

## Looking for faults

`bounce_only: true` shows incoming diffuse light on opaque surfaces, without the colour of the receiver. Try [the range](../../examples/range/README.md). In `gfx.Drew.bounced`, `.Drew` reports probe, primary ray and instance counts. `.Off`, `.NoQueries`, `.OtherPath` and `.Empty` explain an absent pass. A chip without Metal ray queries draws the ordinary frame. There is no software tracer.

The planes approximate visibility. Narrow recesses, such as the gap behind a post, are still black, and small openings can be too dark and oblique surfaces missed by the fixed rays can leak. A small glowing surface can flicker. Probe shading uses triangle normals and coarse colour textures. It does not run a game's surface shader. Multiple views, custom lighting and transparent receivers still use the old lighting path. A moving mesh can change visibility immediately but the colour takes several frames to settle.

## What it costs

The range at 1920 × 1200 with 1,024,000 dots drawn, on a MacBook Air M3 (Metal, Blood 0.0.28), 360 frames each on a quiet machine, 30 December 2026. Median and 99th percentile of a frame, in milliseconds.

| Setting | Median | p99 |
|---|---:|---:|
| `.Off` | 5.7 | 6.0 |
| `.At60` | 9.6 | 9.9 |
| `.At30` | 11.7 | 12.1 |

Of the extra time, 2.6 to 3.0 ms are the one ray from each dot. It is asked at every dot unless `bounce_half` is on. These three rows were measured without it.
