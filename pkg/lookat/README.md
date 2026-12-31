# lookat

A look at one GLB or FBX file, for a person or an agent that was given one:

```sh
pkg/glb/tools/look-at.sh FILE.glb|FILE.fbx [--picture OUT.png [--clip NAME]] [--max-mb N]
```

It prints a receipt: what [`glb`](../glb/README.md) read, what an FBX was before it became a GLB ([`bring`](../bring/README.md)), what was left behind, what the judge says, and what nobody checked. Exit 0: read,
also when the judge found faults. 1: refused. 2: called wrongly. 3: read, but the picture that was asked for could not be made. It is a package of its own because it opens a file and `glb` may not.

It also says what the thing would be in a level, standing for good and loose: what one bumps into and why, and what it weighs ([`props`](../props/README.md)).

With `--picture` it draws the model by the same code a level uses, in good light: from the front (+z) and from the back, at rest, side by side,
2048 x 1024. With `--clip NAME` (a clip's name, a part of it, or `first`) it shows four moments of that clip instead, from the front and from its left. Every model is drawn equally large. No window opens. Pictures are kept at up to 2048 x 2048 dots here, where a level has 1024 x 1024. The
receipt lists what the picture does not show of this file; [what that can be](../props/README.md#what-the-frame-is-given) is one list for both.
