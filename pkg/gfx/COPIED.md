# What this package has from elsewhere

`src/shade.blood` is ported from **Bones**, a game engine in Blood (MIT, [LICENSE-BONES](LICENSE-BONES)), as it is at commit
`60f5df6d79a74b0a5ed0927af3a38a6de89c436a`. No file was taken whole. The ideas and most of the constants are theirs; what is
wrong with the port is ours.

| Here | There | What was changed |
|---|---|---|
| `near_shade` | `bones_contact`, `engine/gfx/shaped.blood` | It marches over **this** frame's depth, in the camera's space. Theirs has only the last frame's, seen from the last frame's camera, so a thing that moves leaves its shade a frame behind. What is met must also stand out of the surface's plane by more the further along it is met: the normal that is kept here leans with the detail picture, theirs is the flat one. A thing is taken to be less thick: with their measure the floor just behind the rim of a crate was dark. And each measure blends where theirs switches, or the edge of the shade is ragged |
| `spread_over` | `bones_spread`, the same file | The name |
| `wide_shadow` | `bones_shaped_shadow`, `bones_shaped_place`, `bones_shaped_tap`, the same file | For a round lamp in a cone's map, which is a matrix here and a cube's side there. 12 looks for what stands in the way and 16 for the edge; theirs are 24, and 24 or more. Where few looks find anything it goes back to the plain four looks and not to full light: at a wall's foot theirs let light through. Deep in a shadow it stops after the first twelve |
| `fs_occlude` | `occlude`, `engine/gfx/post.blood` | The normal is the one that was drawn; theirs is made from neighbouring depths. 2 slices of 4 steps on each side at half the size. No last frame is mixed in: the upscale over time does that |
| `fs_soften`, `open_at` | `soften`, `engine/gfx/post.blood`; `bones_ao_seen`, `engine/gfx/prelude.blood` | The weights by distance are in metres |

`src/finish.blood` has three small things from the same commit:

| Here | There | What was changed |
|---|---|---|
| `fs_up`, the glare's way up | `grow_at`, `engine/gfx/post.blood` | The eight looks and their weights are the same (they are Bjorge's, 2015). The way down is ours: the first picture's dot is exactly four of the output's, so that a light that moves keeps its glare |
| `graded` | the grade of the same file | Contrast about a middle grey, a vignette and a tint for dark and for bright parts are its idea; the curves are ours |
| the weights in `fs_first` | `first_at`, the same file | A look weighs less the brighter it is, so that one bright dot does not flash |

`src/fewer.blood` is `engine/fewer/fewer.blood` as it is at commit `f7b737521dd5558f94588f183bf20d7a9a57db25`: how a mesh loses
triangles, and how it is measured what that changes. Here it has our vectors, one file and no outside door. Left out is what only
whole-number meshes need and the way to a fixed number of triangles. `src/coarser.blood` beside it is ours, with these ideas of
`engine/gfx/levels.blood`: an outline counts twice, a shadow map asks for the surface alone, and what shines keeps more. Ours are made
when a mesh is, not while the game runs; points that a sine's last bit keeps apart are one; and a map asks for a quarter of its dot,
theirs for a whole one: a shadow near the eye was too thin with that. Where two points become one, ours goes with the joints of both,
each as much as it is near (`between_skins`); theirs goes with those of the nearer. On a bent knee of 38 triangles that is off by 62 mm
where theirs is off by 68, and says so nearer: 172 mm and 236.

The methods themselves are older: horizons (Jimenez and others, 2016), a mesh's triangles by quadrics (Garland and Heckbert, 1997), a shadow whose width follows the distance to what
throws it (Fernando, 2005), points spread over a disc (Vogel, 1979).

**Tests.** Bones holds of these parts only that each piece of shader text joins where it is asked for (`prelude_tests.blood`);
that machinery is not here, so there was no test to bring. What they do is held by `src/frame_shade_tests.blood`, which is ours,
and by thirteen planted faults in `tools/plant.py`.
