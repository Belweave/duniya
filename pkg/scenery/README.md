# scenery

What a scene is built from when nobody has drawn anything for it: shapes, surfaces and effects, each made by a rule. It stands on
`pkg/gfx`; the page "Light a scene" in [its README](../gfx/README.md) shows the two together from nothing to a lit picture.

**Shapes** (`src/shapes.blood`). Each is a `gfx.Solid`, its picture laid on in metres so that nothing stretches.

| Shape | What it is |
|---|---|
| `rounded(half, round)` | a box whose edges catch light; most of what people build |
| `pipe(path, r, around, closed)`, `rod(a, b, r)`, `ring(centre, axis, big, r)` | what runs along a line |
| `bent(path, by)`, `hanging(a, b, sag)` | paths for a pipe: with its corners bent round, and as a cable hangs |
| `lathe(profile, around)`, `drum(r, half_high, round)` | what is turned: bowls, pots, lanterns, barrels |
| `cloth(across, along, size, rule)` | a sheet that is seen from both sides, where the rule puts it |
| `flat(half_x, half_z)`, `standing(half_x, half_y)` | one face with one whole picture |

`Kit` gathers them: `k.put(material, shape, at, turn)` lays each into one mesh a material, which is what the chip draws fastest;
`k.sign(..)` makes a body with a lit face; `k.roll()` is chance that is the same every time; `k.things()` puts it all on the chip.

**Surfaces** (`src/surfaces.blood`): `brick asphalt crossing paving wood concrete plaster paint metal cloth_weave planks slabs earth rust plain`, and in
`src/lights.blood` what glows: `paper window`. Each is a function from
a place on the picture to a `Dot`: colour, height, roughness. `surface(folder, name, dots, steep, rule)` paints it, colour and detail,
and keeps it in `folder`; the next start reads it from there. A file that is broken, or that a changed rule would paint otherwise, is
painted again. A rule of your own is one function more; `painted` paints without keeping.

**Effects** (`src/effects.blood`): `fire smoke steam puff sparks dust snow fireflies mist rain`. Each puts pools, lamps or fog into a
`gfx.Frame` for a place and a time. Nothing is kept between frames and no clock is read. `weight` takes one down with no jump.
A lamp that flickers alone is `flicker(seconds, seed)`.

```
tools/turn.py pkg/scenery/tools/page.sh out/scenery          # every surface and effect in one picture, out/scenery/page.png; no window
tools/turn.py pkg/scenery/tools/page.sh out/scenery fire     # one of them
tools/quiet.sh run pkg/scenery/tools/page.sh out/scenery cost  # what each effect adds to a frame of 1920x1200, in ms of the chip
blood test pkg/scenery
tools/turn.py python3 pkg/scenery/tools/plant.py         # one planted fault for each rule; each must be caught
```

What `package.blood` grants, and why: `Fs`, for the pictures that are kept and the page; `Env` and `Stdio`, for the page's arguments
and lines; `ffi` for `gfx`, which speaks to Metal. A game that only builds a scene asks for `Fs` alone, or for nothing if it paints anew.
