# The website

```sh
bun dev.ts      # http://localhost:4327, rebuilt on every save
bun build.ts    # into ./dist, ready to serve from any static host
bun test
```

It needs Bun, and for a release the demos, which are made first and are in no repository: `tools/demos.py` puts them in `out/demos`. All the words are in `index.html`, and the setup box, used twice, in `setup.html`.

| File | What it does |
|---|---|
| `src/sim.ts` | The garden's world. Fixed ticks, one block of numbers, no clock and no `Math.random` |
| `src/tape.ts` | Edits, kept copies, rewind |
| `src/world.ts` | The one animation loop: scroll to tick, camera, and the quality ladder |
| `src/gl.ts`, `src/mesh.ts`, `src/kit.ts` | WebGL2 and the shaders, shapes from formulas, colours, and how a shape is set down |
| `src/ground.ts` | What stands in the way and what is wet. One list, for those who walk there and for those who draw it |
| `src/garden.ts`, `src/city.ts` | What stands still: the garden, and the town behind it. Made once |
| `src/scene.ts`, `src/figure.ts` | What moves, drawn from the world's state: crates, birds, boats, the drop, and the people. Also the day |
| `src/feel.ts` | Springs for the eye and the hand: the drop when touched, lanterns, rings on the water, who looks where |
| `src/page.ts`, `src/define.ts`, `src/twin.ts` | The exhibits |
| `demos/` | [The page of demos](https://duniya.belweave.com/demos/), in plain HTML and CSS. Each demo is a folder of its own under it, a page that `duniya page` or `pkg/page` made |
| `tools/` | The card and the head of [Dhak's page](https://duniya.belweave.com/tools/dhak/). The page itself is made in Dhak's own folder: `bin/dhak live PATH/out/tools/dhak.html` |
| `brand/` | The mark. `brand/sheet.html` shows every size and ground |
| `engine/` | Real pictures from the engine: two from `duniya look`, and a ramen stall, whose source is at the tag `before-the-clean-2026-12-30` |

**The garden is a model of the engine's ideas and not the engine.** The page says so; keep it so. Every number about the engine on the page has its source in [`docs/status.md`](../docs/status.md).

**Two kinds of spring.** One that is part of the world (a crate that squashes, cloth that trails) is stepped in `sim.ts` and is in the hash. One that is only for the eye lives in `feel.ts` or the camera in `world.ts`, reads the world, and never writes to it. A test holds that line.

**To take a picture of one place**, in the browser's console: `world.film = { eye: { eye: [9, 6.5, 11], at: [0, 2, 0], fov: .5 }, day: .42 }`, then `world.wake()`. `world.film = null` gives the camera back.

**To change the mark**, replace `mark.svg` (header and footer), `favicon.svg`, `touch.png` (180 dots, for a phone's home screen), and the files in `brand/`.

**Nobody walks through anything.** People steer round what `ground.ts` lists and round each other, and give each other the room their clothes take. A test walks the whole day and fails if anybody is in somebody else, in a solid thing or over the water, or is stuck. A new thing in the garden that has a body belongs in that list.

**After a change to `sim.ts`** the hashes change. The build works them out again, so there is nothing to update by hand. After a change to the garden's look, take `still.webp`, `still-phone.webp` and `card.png` again: they stand in for the garden where there is no WebGL2.

**A new demo** is a line in `tools/demos.py`, an `article` in `demos/index.html` with `<!-- size NAME -->` in it, and `tools/demos.py --pictures NAME`. In `vercel.json` a demo has no script policy from the server, because its own page brings a stricter one, sealed over its own script; all other pages keep the site's.
