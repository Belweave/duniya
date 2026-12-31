# figure

A body that somebody modelled becomes one that lives. In goes a clay: a scan, a sculptor's work, what a service makes of four drawings, half a million triangles that stand still. Out comes a person in four finenesses, with a skeleton
down to the fingers, eyes behind lids that shut, a mouth that opens, and moves taken from anybody, set on their own legs. Values in, values out (`caps: []`); [`program`](program/src/main.blood) is the command around it.

```sh
blood build --release figure.program.main -o bin/figure
bin/figure face CLAY.glb 1.72 out/face.png            # the head on a grid of centimetres: where eyes, brows, mouth and the jaw's hinge are is read off it
bin/figure make PEOPLE.json CLAYS MOTIONS OUT NAME    # NAME.glb, NAME-mid.glb, NAME-far.glb, NAME-dot.glb
bin/figure mouths FOLDER OUT.blood                    # how far a mouth is open in every sixtieth of a second of every .wav there
blood test pkg/figure
```

A person is a few numbers in `PEOPLE.json`:

```json
{ "name": "elder", "high": 1.66, "compact": true,
  "looks": { "left": { "x": 0.024, "y": 1.536 }, "right": { "x": -0.0365, "y": 1.5325 }, "mouth": 1.462, "brow_x": 0.03, "brow_y": 1.559, "hinge_y": 1.5 },
  "manner": { "wide": 0.01, "arms": 4.0 },
  "does": [ { "name": "stands", "takes": "stands-old", "stoop": -24.0, "chin": 34.0 }, { "name": "hand-on-heart", "chest": true } ] }
```

With `compact` the nearest model aims for 15,000 skin triangles before face details and accessories. It keeps separate 512 × 512 head and clothing maps. The other three carry colours at the vertices. This leaves more texture space for a crowd or for scenery. Accessories keep their own maps. Omit the flag for 1024 × 1024 near maps and textured intermediate models.

| Step | Where | What it does |
|---|---|---|
| Thin | `Skin.thinned` | Joins edges where it costs least, more kept where a triangle is worth more: a face, hands |
| Joints | `Skin.finds` | Shoulders, hips and knees by the body's own widths, each finger by its tip |
| Who follows whom | `Skin.warmed` | Heat that runs along the skin from each bone; then a head is stiff and a skirt hangs from the hips |
| Face | `Skin.faced` | Openings cut for eyes and mouth, a true ball behind each lid, teeth and tongue behind the lips |
| Picture | `Skin.laid`, `Clay.painted` | The thin skin laid flat, and each dot asked of the clay |
| Moves | `taken`, `Move.on` | A stretch of a BVH in lengths of the leg; feet held where the actor had them; a round of two steps found by itself |
| What is worn | `Worn` | A clay of its own that hangs at the body, with a strap over the shoulder |

**What it wants of a clay:** standing, front to one side (`turn` says how far off), the arms half down, palms to the thighs, fingers clear of one another, nothing long over the hands. What stands apart from the body is best a clay of its own.

**What is not here:** cloth that swings by itself, hair that moves, a face that is read without a person looking at the grid. The tests hold thinning, laying flat, warmth and the reach of a limb; a whole person has been judged by eye only.
