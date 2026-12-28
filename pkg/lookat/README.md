# lookat

A look at one GLB file, for a person or an agent that was given one:

```sh
pkg/glb/tools/look-at.sh FILE.glb [--picture OUT.png] [--max-mb N]
```

It prints a receipt: what [`glb`](../glb/README.md) read, what was left behind, what the judge says, and what nobody checked. Exit 0: read,
also when the judge found faults. 1: refused. 2: called wrongly. 3: read, but the picture that was asked for could not be made. It is a package of its own because it opens a file and `glb` may not.

With `--picture` it draws the model with [`gfx`](../gfx/README.md) as it is: from the front (+z) and from the back, at rest, side by side,
2048 x 1024. Every model is drawn equally large. No window opens. The receipt lists what the picture does not show of this file:

- where a surface is metal and where not: a material has one number here, the mean of its picture;
- pictures larger or smaller than 1024 x 1024, which are stretched to that size;
- how a picture ends at its edge: here it always begins again;
- a second way in which pictures lie, holes that a picture cuts out, glow and shade that come from pictures, varnish, sheen, colours at points,
  morphs and clips.
