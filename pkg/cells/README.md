# cells: a land cut into pages

What a tool of a game made whole (`pkg/land`: ground, sea, stone, and places by the form that stands there) is cut here into cells that can come and go by themselves (`pkg/stream`). `duniya cells` calls it.

- **Meshes**: squares that hold about as many triangles, small where there are many. Each has up to three finenesses, the coarser made by gfx's own rule, which never moves an open border: so a cell fits its neighbour whichever each is
  drawn at. Every cell that is written is held against that, and `duniya cells` refuses a file in which one is torn.
- What has points of its own for each face (rock, planks) is softened, made coarser, and given its edges back.
- Ground and sea, whose `uvs` are distances and no place on a picture, are weighed so that a metre counts at the shore and not a kilometre inland.
- **Places**: by the cell, larger ones for what stands far apart; a cell is there or it is not.

```sh
blood test pkg/cells
```
