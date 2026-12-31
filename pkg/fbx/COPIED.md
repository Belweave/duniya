# What came from Bones

`pkg/fbx` began as a port of the FBX reader of **Bones**, a game engine in Blood by spacemandev, at commit `f7b73752`. Its licence is MIT; the notice is in
[LICENSE-BONES](LICENSE-BONES) in full. Bones' README says of that reader that it follows public descriptions of the format and files that programs wrote, and holds no
code of a vendor's kit or of another reader; its sources and their history name none either. Nothing here depends on Bones, and nothing is fetched from it.

| File here | From, in Bones' `engine/gltf/fbx/` | What changed |
|---|---|---|
| `src/tree.blood`, `src/sums.blood` | `tree.blood`, `sums.blood` | A refusal has a code, a place and what to do next. |
| `src/scene.blood` | `scene.blood` | It says who made the file, its unit and its axes. |
| `src/mesh.blood` | `mesh.blood` | Several materials are several meshes of one node, and no nodes are added for them, so a part keeps its name. Faces marked as holes are left open. |
| `src/skin.blood`, `src/moves.blood` | `skin.blood`, `moves.blood` | Our own exchange type. A take called after who moves in it (`rig\|walk`) is called `walk`. |
| `src/paint.blood` | `paint.blood` | A PNG, JPEG or WebP goes on as the bytes it was. A picture that is missing is named by its last part, never by a path. Wrapping and two-sidedness are read. |
| `src/read.blood` | `read.blood` | What was turned into something else is counted and said. |
| `src/pen_tests.blood`, `src/made_tests.blood`, `src/moves_tests.blood`, `src/rude_tests.blood` | the writer in `write.blood`, and the tests of the same names | The writer is for tests only. |

`src/fbx.blood` and `src/write.blood` (the GLB that comes out) are our own, and so are the scenes in `tests/`, made in Baku by `tools/recipes/scenes.js`.

Left out: writing FBX, and Bones' own notes in a file.
