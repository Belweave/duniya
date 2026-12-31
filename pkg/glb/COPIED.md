# What came from Bones

`pkg/glb` began as a port of parts of **Bones**, a game engine in Blood by spacemandev, at commit `60f5df6d`. Its licence is MIT; the
notice is in [LICENSE-BONES](LICENSE-BONES) in full. Nothing here depends on Bones, and nothing is fetched from it.

| File here | From, in Bones' `engine/` | What changed |
|---|---|---|
| `src/json.blood` | `gltf/json.blood` | GLB only, no text files and no files beside them. A refusal has a code, a place and what to do next. A value of the wrong kind is refused and not replaced. The JSON is charged for before it is parsed. |
| `src/access.blood` | `gltf/access.blood` | Memory given back is counted; a stride in replaced values is kept; more replaced values than values are refused. |
| `src/read.blood` | `gltf/read.blood` | Every extension that is not read is told. Pictures stay as they are, one slot for each use, with wrap modes: nothing is packed together or worked into a picture. Clear coat has its roughness and its maps. A picture's decoder is charged for. |
| `src/parts.blood` | `gltf/read.blood` | Tangents, a second set of coordinates, declared bounds held against the points; names charged for; what is mended is told. |
| `src/scene.blood` | `gltf/scene.blood`, `gltf/lights.blood` | A node keeps its three parts and its own morph weights, and names several meshes instead of getting children for them. Morph keys belong to a node. A curve's keys are counted and charged before they are made. |
| `src/model.blood` | `geo/geo.blood` | An exchange type of our own: no `kept`, no `held`, no fields of Bones' renderer. |
| `src/read_tests.blood` | `gltf/read_tests.blood` | The awkward sample, the refusals and the damage, over GLBs made in the test. |
| `src/solid.blood` | `model/mesh.blood` | Triangles only, flat lists. Triangles that lie twice are found while corners are joined. |
| `src/tree.blood` | `model/bvh.blood` | The depth is bounded, and every walk counts its steps against what it may take. |
| `src/clash.blood` | `geo/clash.blood` | Pairs come from the tree and not from buckets. A colour is weighed by sums and roots, never by a power. |
| `src/touch.blood` | `model/held.blood`, `model/check.blood` | Only what hangs and what is hidden. |
| `src/judge.blood` | `model/form.blood`, `model/check.blood` | What was not looked at is said. The nearest unit is named: 100 times off was taken for inches. A mesh that shows both sides is told as not judged. A check that no case needed is gone. |
| `src/judge_tests.blood` | `model/form_tests.blood` | Shapes made in the test; a skeleton at rest; the bounds on work. |

`src/joined.blood` (a model as it stands, its joints counted in) and `src/vec.blood` are our own.

Left out: Bones' cutting of solids and its flat faces, writing files, other formats (FBX is [`pkg/fbx`](../fbx/COPIED.md); OBJ, PLY, STL), KTX2, levels of detail, and Bones' own notes in a file's `extras`.
