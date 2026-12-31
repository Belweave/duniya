# forge

Shapes for things that are made by a program: turned, swept, laid over a grid, sawn out, given a thickness, joined, painted, hung on hinges and bones, and written as a GLB. Values in, values out (`caps: []`); it depends on
`core` and `glb`. [How such a program is written](../../docs/making.md) has three whole ones; `duniya guide making` is the short form.

```sh
blood test pkg/forge                       # closed, seen from outside, as much room as they should have; and glb's survey on things with one fault each
duniya words --of forge                    # every word, a line each
```

```blood
let m = forge.model("mug")
m.stuff("clay", forge.hex(0xB5533C), 0.5)
m.part("mug", forge.lathe([(0.0, 0.0), (0.038, 0.0), (0.042, 0.095)], 40).thick(0.004, 3).of("clay"))
let bytes = m.bytes()?
```

| File | What is in it |
|---|---|
| `form.blood` | `Form`: points, light, picture, brush way, colour, joints; everything that changes one |
| `ways.blood` | Lines of places, in space and flat: `spline`, `bent`, `helix`, `oval`, `brick`, `eased`; `dice` |
| `sheet.blood` | `rows`, `sheet`, `through`, `loft`, `lathe`, `sweep`, `pipe`, `rod` |
| `solids.blood` | `box`, `ball`, `plate` with holes, `Form.thick` |
| `finer.blood`, `rounding.blood` | `Form.finer`: points where a long board is to bend; `Form.rounded`: every sharp edge made round |
| `cut.blood` | `without`, `fused`, `common`: one body cut out of another, two as one skin, what both fill |
| `plants.blood` | `leaf`, `blade`, `Form.lit_from`, `strewn`, `all_ways`; `Model.shaded`: shade in the corners, in the points' colours |
| `smooth.blood` | Light: which faces share it and where there is an edge |
| `paint.blood` | Pictures by rule: colour, holes, bumps, sheen, one `grey` number |
| `model.blood` | Parts, stuffs, hinges, joints, skins, clips, `touch`; `glb()` and `bytes()` |
| `clips.blood` | Moves by rule: `swings`, `shifts`, `turns_at`, `moves_at`, `sizes_at`, `wave`; `Model.leg` finds a knee from where the foot is to be, `tread` is a foot on its round, `Model.walks` a walk on any number of legs whose feet do not slide; `place_of`, `slim` |
| `shop.blood` | What a program hands over, and what it asks for: `asked("size", 1.0, 0.1, 20.0, "metres")` is a number that `size=1.2` changes, `said` a word; `unheard` names a word that nothing asked for |

**What holds of every form**: metres, y up; faces run against the clock seen from outside; its light is there and is one long; a way and a colour are there for all its points or for none. A round thing's last point is its first
again to the bit, so it is closed. `Form.shaped` with your own rule works its light out anew.

## What is weak

- `without`, `fused` and `common` want closed bodies that do not run through themselves. A wall with four round windows has about a hundred triangles more for each; a ball of 14,000 triangles with fifteen bites out of it takes about
  four seconds, for every cut goes over all of it. Tried on 2,000 pairs at any angle and with shared sides, all closed.
- `box`, `plate`, `brick` and `eased` round their edges as they are made, with the fewest triangles. `.rounded(0.004)` does it to any closed body, also after a cut: a drilled hole gets a round rim. Where it is too tight for so large a radius the edge takes less of it, or stays sharp: of 2,600 bodies thrown together by chance 7 percent of the length of all edges stayed sharp, none got a crack from it, and in eight a small spot is folded over: look at what you made. An edge that runs along a leaning of less than `sharp` degrees is no edge. Paint and joints come after it.
- `thick` moves points along their light. A sheet that bends more sharply than its thickness runs into itself.
- `held_near` shares points out by how far bones are, straight through the air: a hand that hangs beside a hip can be taken along by it. Say `held_to` or `held_by` for that part.
- Bumps from a picture (`bumps`) are not drawn by `easel`; the game shows them.

A walk, for a creature with the joints `root`, `leg_l`, `leg_l_shin`, `leg_l_foot` and the same with `r`:

```blood
m.clip("walk", m.walks("root", [("leg_l", 0.0, 1.0), ("leg_r", 0.5, 1.0)], 0.9, 0.7, 0.1, 0.02))    // 0.9 s and 0.7 m a round, feet 10 cm up
m.clip("nod", [forge.turns_at("head", [(0.0, forge.at(0.0, 0.0, 0.0)), (0.2, forge.at(25.0, 0.0, 0.0)), (0.5, forge.at(0.0, 0.0, 0.0))])])
```
