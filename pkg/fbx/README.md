# fbx

An FBX that somebody brings, said again as a GLB. The bytes of one go in and those of a GLB come out, so everything after it is the one road for models:
[`glb`](../glb/README.md), its judge, a level's line. It opens no file, reads no clock and is granted nothing (`caps: []`). Most of it came from Bones: [COPIED.md](COPIED.md).
To put an FBX into a level, name it there as you would a GLB: ["Bring a model"](../props/README.md#bring-a-model). What finds its pictures beside it is [`bring`](../bring/README.md).

```sh
pkg/glb/tools/look-at.sh FILE.fbx --picture OUT.png   # what is in it, what was turned into something else, what was left behind
blood test pkg/fbx                                    # files made in the tests, each for one thing the format can say
blood test pkg/bring                                  # Baku's scenes, as FBX and as GLB: both must be one model
pkg/fbx/tools/make.sh                                 # makes those scenes again (wants Baku, `ba`)
python3 pkg/fbx/tools/plant.py                        # plants faults, each of which a test must catch (in copies only)
```

```blood
let made = fbx.to_glb(bytes, glb.Limits {}, [fbx.File { name: "wood.png", bytes: wood }]) catch { e => return refuse(e.code, e.at, e.what, e.next) }
for s in made.said { say(s) }            // "its unit was the centimetre, and is now the metre"
for w in made.warnings { say("${w.at}: ${w.what}") }
let b = glb.read(made.glb, glb.Limits {})?
```

| Name | What it is |
|---|---|
| `is_fbx(bytes)` | Whether it begins as an FBX does. |
| `wants(bytes, limits)` | The pictures it names that are not inside it, as it names them. |
| `to_glb(bytes, limits, files)` | The GLB, `said`, `warnings`, `charged`. Any bytes are safe: a refusal, never a trap. |
| `read(bytes, limits, files)` | The same, read by `glb.read`. |

`said` and the warnings lie in the GLB too (`asset.extras.duniya`), and `glb.read` gives them back: a file that was converted yesterday still says what it was.

Codes: `not_fbx` `cut_short` `damaged` `wrong_version` `bad_value` `does_not_fit` `empty` `too_large` `too_slow`, and those of `glb`.

## What it reads

FBX 6000 to 7700, binary and text. Older files are refused by their version.

| In the file | Here |
|---|---|
| Unit, axes, left hand | Metres, y up, z in front, right-handed. Said. |
| Pivots, offsets, turns before and after, orders of rotation, how a scale is inherited | Worked into where each node stands, and into its clips. Said. An offset of a mesh alone goes into its points. |
| Polygons of any number of corners, holes that are bridged | Triangles that do not overlap. Faces that are marked as holes are left open. Said. |
| Several materials on one mesh | One node with several meshes, so its name still moves all of it. |
| Lambert, Phong | Roughness and metal are worked out from how they shine. Said: look at them. |
| Names that Arnold, Stingray, Substance and 3ds Max give their materials | Read as what they are. |
| Pictures inside, or beside | PNG, JPEG and WebP go on as they are; TGA and BMP become PNG. One that is nowhere is named, and the model comes without it. |
| Skins | The four strongest bones a point. |
| Shapes (morphs), and shapes on the way to others | Morphs, and the clips that drive them. |
| Takes, layers, curves | A clip each, thirty keys a second where a curve bends. `rig\|walk` is called `walk`. It begins at its first key, not at the time the file gives it. A take that rests all the while, such as a T-pose, is a clip too, unless one of its name moves. |

Not read, and told: NURBS and patches, caches of points, subdivision (the cage is shown), dual quaternions (bent as an ordinary skin), pictures as EXR or PSD, takes that move a
material, lamps, cameras.

## How it is held

- **Against the same scene as GLB** ([`bring_tests.blood`](../bring/src/bring_tests.blood)). Baku writes four scenes twice: a car whose wheels have names; nodes in nodes, turned and
  stretched, with six-cornered faces, two surfaces, a picture and painted corners; a skinned arm with two takes; a face with two shapes. Every corner of every triangle must have its like
  in the other: within 0.02 mm, and its normal, colour and place on the picture within 0.002. The arm at five moments of each take too.
- **Against files made in the test**, for what Baku cannot write: other units and axes, left hand, pivots, turns before and after, offsets of a mesh, text, FBX 6, Lambert.
- **Against real files, once, by hand**: 29 of the CC0 pack Adventurers by Kay Lousberg (KayKit), which lie in no folder of ours. None was refused and nothing was left behind. Its
  knight (6,952 triangles, 41 joints, 76 takes) has the clips of its maker's own GLB, stands within 0.002 mm of it and moves within 5.5 mm of it. The 5.5 mm are in the FBX: who wrote it
  left out keys that lie nearly on a line. Baku reads the same file as we do to 0.001 mm.
- **Against damage**: broken files give an answer or a refusal, and ask for no more memory than they may.

## What it costs

An Apple M3, Blood 0.0.26, built for release, the machine quiet (`tools/quiet.sh`), 29 December 2026; the middle of seven runs.

| | Time | Most memory |
|---|---|---|
| The knight, 20.7 MB with 76 takes, to a GLB of 2.1 MB | 0.10 s | 87 MB |
| A crossbow, 47 KB | under 0.01 s | 3 MB |
| `look-at` on the knight's FBX, and on its maker's GLB | 0.16 s, 0.09 s | 111 MB, 64 MB |

A finished game has none of this reader. The same small game before this work and after it: an app of 11,631,835 bytes both times, a page of 7,080,679 and 7,084,885 (what
grew is `glb`, which now reads what a file's maker said of it). With its cart as FBX in place of GLB both are 512 bytes larger, which is the file.

## What it does not do well

- A clip holds still past its last key; a curve that is told to go on in circles does not.
- Where a parent is stretched unevenly and its child is told not to inherit that, the child is only near.
- Vertex colours are taken for those of a screen, as Baku and Blender write them; a file that means linear light comes out too dark. The file does not say which it is.
- A file made to do harm is bounded in memory and in steps, and still may take long: a level is made while nobody plays.
- Files from Mixamo, Cinema 4D and Houdini were not tried.
