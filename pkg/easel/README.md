# easel

Pictures made by the processor alone: a model from any side, numbers as lines, maps, bars and fields, many pictures on one sheet, and two held against one another. Values in, dots out (`caps: []`). Letters and lines are
[`text`](../text/README.md)'s, painted by its painter without a chip.

```sh
blood test pkg/easel
duniya thing-look FILE.glb               # a model on a sheet
duniya picture-plot FILE.csv             # numbers
duniya picture-sheet A.png B.png         # side by side
duniya picture-compare A.png B.png       # by how much they differ, and where
```

```blood
let s = easel.stood(model)
let sheet = easel.sheet("Before and after")
sheet.add(s.look(.Round { turn: 35.0, up: 18.0 }), "in its light")
sheet.add(s.look(.Even { side: .Left, high: 0.0, at: .None }, as_: easel.As.Clay), "from its left; red is a back that shows")
let c = easel.chart("How fast", "metres", "km/h")
c.row("car", pace)
c.mark("limit", 80.0)
sheet.add(c.drawn())
let file = easel.png(sheet.drawn())
```

A sun and twenty lamps in the sky each see the model once (a map of depths), and every dot asks those maps for its shade; so a car of 60,000 triangles takes 0.3 s for the first picture of 520 x 390 and about 0.2 s for each
after it (x86-64, 8 threads, one used; 30 December 2026). The colours of rows stand in an order that eyes which see red and green as one can tell apart.

## What is weak

- It is no picture of the game: its light is its own, bumps from pictures are not seen, glass is one colour over another, a mirror mirrors a sky that is not there.
- One thread. A sheet of many large pictures takes seconds.
- `Chart` has one scale each way, by intent: two things of different kinds are two charts (`--mode apart`).
