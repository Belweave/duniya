# A 3D model of my own

Asked as: my own model, 3d model, import a model, glb, gltf, fbx, blender, mesh, add a character model, custom model

One file and one line. The file lies in the game's folder, a binary `.glb` with its pictures in it, or an `.fbx`.

```blood
// level.blood, into `let all`:
        kit.model("props/chest.glb", kit.at(-3.1, 0.0, -0.6)).named("chest").loose(18.0)
```

```sh
./duniya swap
./duniya show chest   # says kg
./duniya look --cut chest
```

The place is where the middle of its foot stands. `.loose(18.0)` can be pushed and weighs 18 kg, `.goes()` is sent by the game, `.air()` is only seen, and with none of them it stands for good. `.turned(kit.at(0.0, 90.0, 0.0))`
turns it, `.plays("idle")` has a figure go through a clip of its own.

**Out of Blender:** File, Export, glTF 2.0, format "glTF Binary (.glb)"; metres, "+Y up" on, "Apply Modifiers" on, and the front along -Y in Blender, which is +z here. No Draco. Name the file by what it is (`barrel.glb`): then a wrong unit is found.

| It does not look right | Why |
|---|---|
| a hundred times too large or small | another unit: `.scaled(0.01)`, or better, apply the scale and export again |
| one bumps into air beside it | the rule chose a box: `./duniya show chest` says what and why, `.bumps(.Hulls)` or `.bumps(.Triangles)` is a choice of yours |
| parts of it are missing from one side | its faces look inwards: `./duniya thing check props/chest.glb`, and `thing mend` turns them |
| it stands beside its place | its foot is counted with all that hangs under it: delete the shadow plane |

**The player as a model of your own** is not a word yet: the player is the engine's figure in clothes of yours (`player:` in the level). A game about something that is no person shows any model: `who: .Nobody`, `duniya guide no person at all`.
**No model maker at hand?** A small Blood program makes one: `duniya guide making`. All that a file may have: `duniya guide models`.
**What can go wrong:** whose is it? `app` and `page` ask for `props/credits.txt`, which says who made each and on which terms.
