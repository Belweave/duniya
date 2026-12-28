# 18 — Light

What light in Duniya has to do, said so that it can fail. Chapter 13 has the frame, the bake (its sections 3
and 6) and the lamps that move (section 11). **Nothing in this chapter is in the engine** but some small things of section 5: a flicker (`scenery.flicker`), a lamp's light through cloth and paper (`Material.thin`), and a sun and a sky that move, unbaked ([chapter 13](13-rendering.md), section 18). A trial in December 2026
built the reference, the bake, the preview and the torch for two small rooms, one bright and one dark, with a doorway
between them, on a MacBook Air M3 through bgpu. Where this chapter says "in the trial", it was measured there. Other numbers are estimates.

## 1. What it has to do

| # | It must | Shown by |
|---|---|---|
| 1 | Be right: a lamp of so many lumens lights a wall as it does in the world | Closed-form answers, and our own reference picture of the same room (section 3), within a stated error |
| 2 | Hold people: a figure walked from the lamp into the dark sits in the room at every step | A strip of twelve pictures and one moving, against the reference; no leak through a wall |
| 3 | Answer play: the torch in the hand lights what it points at, and the room answers with a bounce | The same, with the beam moved, at a cost in ms |
| 4 | Change with the story: a lamp dies, a door opens, a blackout | Any sum of the baked parts equals a bake of that state, within the same error |
| 5 | Be quick to work with: change a lamp, see the true result in seconds, not after a night | Seconds from the command to the picture, by machine |
| 6 | Tell an agent why: an agent cannot squint at a picture | The commands of section 6, tried by an agent that has never seen the room |
| 7 | Hold 60 at minute twenty on the M3 Air | `measure`, with all of the above on |
| 8 | Look right to people | Two people, looking at a finished room, still and moving |

Rows 5 and 6 are where the aim is to be better than the engines it learns from; the others are where those
already are. The model is The Last of Us Part II: mostly baked ambient light, and the effort spent on the
seam with what moves (Doghramachi 2020). Assassin's Creed Shadows kept a baked way beside its ray-traced one,
because ray-traced light at 60 frames was too dear on consoles (Ubisoft 2025). So light is baked first, and
traced as a tier above. A small first part of that tier, one carried lamp, may fit an M3 Air (D-153).

## 2. Light has units (D-149)

- Lamps are given in **lumens**, or candela for a spot; glowing surfaces in **nits**; colour in **kelvin** or linear RGB. The sun and sky in lux. A lamp has a **size** (ball, tube,
  rectangle, disc) and may carry a measured beam profile (IES). Its size makes its shadow soft and its highlight round, in the bake and in the frame.
- Pictures are linear until the last pass. **Exposure** is a camera's: a value in EV that a place or a scene may set, or an eased automatic one with written limits. A dark room stays dark:
  automatic exposure never lifts it past its limit.
- **White is a camera's too**: the colour, in kelvin, that it shows as white. Without it a room under 2,700 K lamps is orange all over, as the trial showed. A place or a scene sets it, as it sets exposure; lamps then differ from it on purpose.
- **One tone curve**, in one place, used by the frame, the reference and `look`. Which one is chosen by people, on pictures.
- Colours of materials are held to what exists: `lint` fails a wall whiter than fresh snow or blacker than coal, since a bake multiplies the fault at each bounce.

Until lamps have units nothing can be compared with anything.

## 3. Our own reference (D-150)

**One tracing kernel, three uses:** the *reference* (every ray, no short cut, no filter, slow), the *baker* (the same light, stored per texel and probe) and the *preview* (the
same, few rays, shown while it settles). The reference is what the other two and the frame are judged by.

Bloodshot, as installed, honours no lamp, sun, spot or fog: it can say where light comes from in a closed
room with large glowing panels, and not how bright (chapter 13, section 6). So a second judge is needed, and
it must not be believed because it is ours. It is held to:

1. **Closed forms**: a lamp over a floor, a rectangle seen from a point, a white furnace that must come back white, two spheres' form factor.
2. **Energy**: what goes in is what is absorbed or leaves, bounce by bounce.
3. **Two integrators** that share no sampling code (hit by chance, and aimed at the lamps) converging on the same picture.
4. **Bloodshot**, for the rooms it can be given.

In the trial lamps in lumens and candela agreed with closed forms to 0.18%, and the bake by the same kernel was within 5% of the reference at 95.4% of its dots. Bloodshot was not asked.

Then `judge` works for lamps, spots and torches, and later for fog, without waiting for anybody.

## 4. What is baked, and how it changes

- As chapter 13 sections 3 and 6: ambient plus one main direction per texel, eight coarse directions for the shade of what moves (section 5), probes, their occlusion, seams, a filter that knows charts.
- **In parts (D-152).** A room is baked as a few named parts, by who switches the light: the constant ones, *the corridor lamps*, *through the door*. The frame sums them by weights the
  world holds, so that a blackout is a weight going to zero and is on the tape. Light adds, so the sum is exact but for the one main direction per texel, whose error is measured. At
  most four parts a chunk; each costs its memory, and one lookup only while its weight is not zero.
- **In seconds.** The trial traced 164 million rays a second with all bounces and shading, a fifth to a quarter of what bare rays reach. Its two rooms (87 thousand texels) took 13.5 s. A section of four million
  texels wants about 25 thousand million rays: by that arithmetic two and a half minutes. A preview of one moved lamp took 0.44 s, with 83% of texels within 5% and 96% within 10%.
- **Which charts are traced again.** Meant to be only those a change can reach; in the trial, through an open door, that was all of them. Whether it saves anything in a level is not known. A lamp that only
  changes strength or colour needs no ray: its layer is weighed anew.
- **A wall is cut where something stands through it**, or the filter carries light past a shut door. The baker does this itself, and `lint` says where.
- Bakes give the same bytes on the same machine; across machines they are compared by error and not by hash. The simulation never reads a pixel. If a game wants hiding in the dark, it reads a value baked into the level.

## 5. What moves

| Light | How |
|---|---|
| Torch, searchlight, beacon | A clustered spot with a shadow (chapter 13, section 11) |
| **Its bounce (D-151)** | The spot's own shadow map also keeps the colour and normal of what it hits. 64 points of it act as small lamps, summed each frame into the probes near by and eased. So a red wall reddens the face beside it. 0.06 ms in the trial, against a line of 0.4. It is one bounce, and in the trial's dark room that was under a third of the light from around |
| Flicker | As chapter 13: a small lamp and a glow on one curve; or the weight of its part. Each lamp has a pace of its own, or two waver together |
| People in the room | *The shade on the room:* the bake keeps, for each texel, eight directions that bring an eighth of its light each, and the figure's capsules are laid over them, with no ray and no grain. *The light on the figure:* each limb has a light map of 12 by 8 texels, made anew each frame by rays that read the bake where they land, since what was missing is the shade a body throws on itself. In the trial the figure was then within 6 to 14% of the reference at twelve steps from the lamp into the dark, where one ray and plain probes gave 16 to 51%. 0.49 ms for one figure, about 0.43 for each one more, and 11 MB of bake for the two rooms. **Still open:** near a lamp the hard shade under a foot is far too faint; shadows are softer and greyer than they should be. Tried on capsules only, not on a skinned body |
| A key light on a face | A lamp that belongs to a scene or a camera and lights only whom it names: film does it, and every engine of this kind does. It is told in the receipt, so that nobody takes it for the room's |
| Sun and sky | Built without a bake: up to three maps that are drawn again when something moved, and a sky that lights by nine numbers and is shut out of rooms by boxes. In a bake the sky is one more lamp |

**The light in the hand is a mix (D-153).** Its shadow comes from its map: as true as a ray's, and its edge does not crawl while the beam turns. Its first bounce comes from the map's points, each frame,
so it does not lag. Rays give the later bounces (a quarter of the probes a frame), the contact dark, and wet floors. One dot of four asks in a frame, by turns. In the trial that was 1.45 ms with a wet floor and
1.27 without, under its line of 2. A machine without hardware rays gets the map's way alone (0.33 ms), with a darker room.

**Two grids of probes meet in the doorway.** With a gap there the trial's figure was three times too bright while it passed through.

## 6. Light an agent can work with

| Command | Answers |
|---|---|
| `light` | Adds or changes a lamp in the units of section 2; says what it lights, in lux, at named places |
| `look --light` | The picture taken apart: lamps, bake, bounce, reflection, glow, fog, each alone; exposure; what is crushed to black or burnt to white, by thing |
| `why --dark THING` (or `--bright`) | Which lamps reach it, which are blocked and by what, what the bake gives, what the exposure takes |
| `bake --preview` | The room lit truly in seconds, and how far from settled it is |
| `judge` | Ours against the reference, difference by named cause and place |
| `check` | Written wishes that can fail: "her face is at least two stops over the wall behind", "the door reads first from the stairs", "no more than 5% of the picture is black" |

The last row is the taste of a lighting artist written down so that a machine can hold it. It holds what a person has decided; it does not decide what is beautiful.

## 7. What would make us think again

- A bake of a real level is not within the trial's error of its reference, or leaks where walls meet: then light probes alone, denser, for everything. (In the trial's two rooms: neither.)
- The mixed torch does not stay under 2 ms in a real level, or when the machine is warm: then the map's way on the M3. (Ray queries through bgpu take 1.14 times as long as Metal's own.)
- The frame with lightmap, probes and capsules does not fit chapter 13's lines on a warm M3.
- People look at the finished room and it does not hold up.

## 8. Sources

- Doghramachi, "Lighting Technology of The Last of Us Part II", SIGGRAPH 2020.
- Iwanicki, "Lighting Technology of The Last of Us", SIGGRAPH 2013.
- Ubisoft, "Raytracing the world of Assassin's Creed Shadows", SIGGRAPH 2025.
