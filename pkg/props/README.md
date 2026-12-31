# props

A model somebody brings becomes a thing in a level: what the frame draws of it, what the world bumps into, and one line that puts
it there. It joins [`glb`](../glb/README.md), which reads the file, with [`gfx`](../gfx/README.md) and [`phys`](../phys/README.md), which know nothing of files.

## Bring a model

**In a game of your own** (`duniya new`) this is one line of its level: `kit.model("props/barrel.glb", kit.at(2.0, 0.0, 1.0)).loose(25.0)`. `duniya guide models` has the words and
[what comes well out of a model maker](../cli/src/models.blood). The rest here is for whoever builds a room by code.

1. **Look at the file.** `pkg/glb/tools/look-at.sh FILE.glb --picture OUT.png` (or `FILE.fbx`), and open the picture. It is what a level will show. The words beside it say how large the
   thing is, what is wrong with it, what is not shown, and what it would be to bump into and weigh.
2. **Stand before it.** `pkg/walk/tools/walk.sh --with FILE.glb` opens a window: the model is in the light, and you can push it. With no window:
   `walk.sh --with FILE.glb --script pkg/walk/tapes/look/walk.pad --shots 60`, and look at `pkg/walk/out/script-60.png`.
3. **Put it into your level.** Once, where the level is made, with a service that says where files are:

```blood
let shelf = props.Shelf.new()                                    // with a budget; the defaults do for one room
provide { props.Files.Folder("assets") } {
    let _ = shelf.put(mut world.physics, "table.glb", props.Put { at: phys.Vec3.new(2.0, 0.0, 1.0) })?                 // stands for good
    let crate = shelf.put(mut world.physics, "crate.glb", props.Put { at: phys.Vec3.new(2.0, 0.8, 1.0), loose: true })?   // can be pushed
}
```

   `at` is the place on the ground that the **middle of its foot** stands on, whatever the file's own origin is. Or have a list of lines as text and give each to `props.line_of`:
   `crate.glb at=2,0.8,1 turned=0.5 loose density=90`.
4. **Draw it.** `shelf.stock(mut store)` puts every file's meshes, pictures and materials behind your own, once, and gives the pieces of each file; `shelf.room(sizes)` makes room for them on the
   chip. Each frame, a `gfx.Thing` for each piece of each of `shelf.things`, at its body's place. [`pkg/walk/src/with.blood`](../walk/src/with.blood) does all of it in twenty lines.
5. **Let it move**, if the file has clips: `clip: "walk"` in its line, by a clip's name or a part of it, and each frame `shelf.stands(i, tick)` in `Frame.poses`, which its things name. `shelf.play(i, "wave", tick)` goes over to another
   clip in twelve ticks. To see one with no window: `look-at.sh FILE.glb --picture OUT.png --clip walk`.
6. **Name the level by its models.** Where you hash the level for its tapes, take `shelf.mark(hash)`.

**An `.fbx`** goes the same way once [`bring.Fbx`](../bring/README.md) lies over the folder: `provide { props.Files.Folder("assets"), bring.Fbx } { .. }`. `duniya`, `walk` and `look-at` have it. A finished game
has not, and needs none: what packs it puts the GLB there under the same name.

What goes wrong is a `props.Refused`: `file`, `code`, `what`, `next`. Print `text()`; `next` says what to do. Nothing in a file can make it trap.

| Code | What to do |
|---|---|
| `no_file` | The name is looked for in the folder that `Files` was given |
| `wrong_size` | The file is in another unit: `scale: 0.01` is for centimetres. If it is meant to be so large: `any_size: true` |
| `over_budget` | Fewer triangles, materials or pictures, or a larger `Budget` |
| `no_clip` | `next` lists the clips there are |
| `no_shape` | Another `shape`: triangles never move, a thin thing wants a box |
| `bad_line` | The form of a line is in `next` |
| any other | The reader's own (`glb.Refusal`): `not_glb`, `cut_short`, `compressed`, .. |

## Try it

```sh
blood test pkg/props                             # on models made in code (src/made.blood): nobody's is needed
python3 pkg/props/tools/plant.py                 # planted faults, each of which a test must catch (in a copy)
blood build --release props.maker.main -o made && ./made DIR 1024      # twelve GLB files to play with: crate, barrel, lantern, plant, table, a figure, a cart, ..
```

## What the frame is given

One solid a material, whatever the tree of nodes was (but for parts that move), and glTF's own meaning:

| In the file | In the frame |
|---|---|
| Base colour, its picture (sRGB), colours at points | the same, multiplied |
| Roughness and metal, by number and picture | the same, dot by dot. It shares one picture with the normal |
| The normal's picture | the same, mirrored or not; where the file gives no tangents they are found |
| `MASK` | holes, in the shadow too, seen from both sides |
| `BLEND` | with a picture that has holes (leaves are often sent so): cut out at half. Else glass, as clear as its number |
| Transmission | glass |
| Two-sided | a back of its own |
| Repeat, mirror and clamp at a picture's edge; dots as squares | the same |
| Glow, by number and picture | the same, and bright enough it has a glare |
| Light scattered through (leaves, cloth) | `Material.thin` |

**Not shown, and said** (`Look.said`): varnish, sheen, a picture of shade in corners, a second set of coordinates beside the first, morphs.

**Pictures that do not fit**: when a level's pictures are more than `Budget.pictures`, and only then, a small copy (256 dots or fewer in its file) of a larger picture that is there wears that one: forms for afar mostly have
one, and it would take as much room as any. The file says so among its `changed`. A level that fits keeps every picture to the bit. `duniya thing-weigh` counts a level's pictures and says which could go.

**Pictures** come in any size. One no larger than 512 dots is kept at 512 x 512, a larger one at 1024 x 1024 (`Budget.dots`): a smaller one is stretched, a larger one is averaged down, one that is
not square is stretched one way, which changes its sharpness and nothing else. Their smaller copies are made from light and not from bytes; a leaf far off keeps as much of itself as near;
bumps too small to be seen make the surface rougher instead of glittering.

### Fifty things

The grey room, a walk of twenty seconds past all its lamps, 1920 x 1200 enlarged from 1306 x 816, with fifty things of eight files (15 pictures, 76 MB): Apple M4, load 4.0 before and 3.0 after, 28 December 2026.

| Milliseconds by the chip's clock | The room | With fifty things |
|---|---|---|
| The frame, median | 5.25 | 5.91 |
| The 99th of 100 | 6.70 | 7.07 |
| The same with a glare of 0.08, which this room has not: median, 99th | 5.31, 6.94 | 5.90, 7.08 |
| Late at sixty a second, of 1199, in both | 1 | 0 |

Ten figures of 5,760 triangles and eleven bones on the same walk: median 5.49, the 99th of 100 6.90, and 3 of 1199 late (load 3.9 before, 3.3 after). Bending them took 0.01 of it; the rest is their triangles and shadow maps
that are drawn anew in every frame.

The passes lie over one another in time, so a pass by itself says little. An M3 was not measured.

## A figure

A file with a clip is a figure. Every mesh of it goes by bones: one with a skin by its joints, one without by its node, so a door in a tree of nodes moves too. They hang on those joints ([`gfx`](../gfx/README.md#skin)), so any number of
them share one mesh, and light, shade and shadow follow.

**How it stands follows from the clip, the tick it began at, and the tick it is**: `Motion.pose(playing, now, mut pose)`. Nothing is kept from frame to frame, so a replay shows the same. It is only drawn: no tick reads
it, and no hash of the world knows of it. A clip goes round. Between keys a turn goes at an even pace. `Playing.into` blends one clip into the next.

**It stays where its line puts it.** A clip that walks on the spot walks on the spot; to have it go somewhere, move its body (`phys.World.set_target`, with a kinematic one of your own) as fast as its feet go. One whose clip
carries its hips along goes along, and is back at the beginning when the clip is. It holds its feet to no ground: for the player's own figure there is [`anim`](../anim/README.md).

## A part that moves

Whoever puts a model into a level can name parts of it, `parts: ["wheel_fl", "steer"]` in its `Put`, and each frame say how each is away from its place: a `Shift`, a turn and a move. `shelf.places` gives the place of each
piece for `gfx.Thing`, with all that a part hangs on. The turn is about the axes of the model at rest, whatever turns the file's tree has, or about the part's own (`own`); about its origin, or `through` another place. A
name that is not in the file is refused with those that are; `front/wheel` tells two of one name apart.

**What nobody moves costs what it did.** A solid remembers which node each stretch of its triangles is of, and only a thing that names parts has them apart: one solid a material for each part that wears it, shared by all
things that name the same ones. So ten karts are drawn in as many calls as one. In a file with a clip nothing comes apart: the part's bone is moved, after the clip has had its say, and a bone of a skin is a part too.

It is a picture. The shape one bumps into is that of the rest, no tick reads a `Shift` and no hash knows of it.

**Water.** `Look.soaks` says of each material how much rain stays on it and how much it darkens, by how rough and how metal it is; `Look.material_names` what the file calls it. Whoever draws it says how much it rains.

## What it is to bump into

`shape` names it: `.Box`, `.Hull` (tight over all of it, no hollows), `.Hulls` (one for each body that hangs together), `.Triangles` (only for what never moves), `.Post` (an upright capsule), `.Long` (a slab with round ends, for what is longer than tall). `.ByRule` chooses, and `shelf.line(i)` says what and why:

0. What has a skeleton and stands upright is a post, a third as wide as it is tall: arms that are held out stop nobody. What has one and is longer than tall, an animal, is a slab with
   round ends from the ground to its back, as long and as wide as all of its skin but the last three in a hundred at each end: a tail's tip and a snout stop nobody. It is never its
   triangles: those would stay in the pose of its rest.
1. What fills 92 in 100 of its box is a box.
2. One body, or bodies that fill three quarters of the skin over them all, is one hull. But what stands for good and is hollow, or open so that nobody can tell, is its triangles.
3. Else: a hull for each body, sixteen at most, if it is loose; its triangles, 8,000 at most, if it stands.
4. What is too thin for a hull is a box, two centimetres thick at least.

A small part inside a larger one's box, as a hoop on a barrel, is joined to it. What a picture cuts out stops nobody. Triangles are met from their front only, and from both sides where the file says two-sided.

**Weight** is `mass`, if it is given, or `density` times the shape's size. The default of 150 kg/m³ is a wooden thing that is mostly air; a full barrel has 900, stone 2500.

## What it costs

- **Memory on the chip**: a picture of 512 x 512 takes 1.4 MB, one of 1024 x 1024 5.6, with their smaller copies. A material has one for its colour and one for all the rest. 32 bytes a point, 4 a corner.
  Each figure has two more sets of its points, for now and for the frame before, and its mesh 16 bytes a point for its bones.
  `Budget.pictures` is 256 MB. The same file many times costs it once.
- **In a frame**: [fifty things](#fifty-things) took 0.7 ms. A surface with holes is dearer than one without, for the chip cannot sort out early what is hidden.
- **In a tick**: triangles are held in every save of the world, and a save is made each tick to hash it. Hence 8,000 by the rule.

## The names

| Name | What it is |
|---|---|
| `Shelf`, `Budget`, `Put`, `Standing`, `Kept` | The level's models; what they may take; how one stands; one that stands; a file |
| `Shelf.put`; or `.take(file, bytes)` and `.stand(world, file, how)`, which read nothing; `.line(i)`, `.mark(hash)`, `.stock(store)`, `.room(sizes)`, `.images()`, `.picture_bytes()` | above |
| `Shelf.cast(file, how)`, `.mold_places(..)`, `.mold_stands(..)` | A model that is shown anywhere, any number of times, and stands nowhere: no body, no thing on the shelf |
| `Kept.notes()` | A file's faults, what the reader left behind, what is not shown |
| `Files` | The service that reads: `.Folder(root)`, `.Held(files)`; `stamp` is another number when a file was written again. A tick has none, so no tick can read a file |
| `line_of(text)` | A line of a level |
| `Look`, `Dots`, `Wears`, `Piece`, `Store`, `put_on_chip` | A model for the frame, with no level |
| `Motion`, `Playing`, `Pose`, `Shelf.play`, `Shelf.stands` | A figure's bones and clips; what it plays; how it stands |
| `Bulk`, `Form`, `Shape` | A model for the world |
| `props.made` | TEST CONTENT: GLB files made in code |

## What is weak

- Every picture is decoded, made square and copied smaller at each start: there is no cooker yet ([chapter 14](../../docs/design/14-assets-and-streaming.md)). The eight files above took 0.3 s of a start, before the chip has them. They lie unpacked on the chip.
- There are no coarser models for far off: a model of 200,000 triangles costs them all wherever it stands.
- A hull has at most 44 corners, so a round thing that is loose rolls on flats.
- Points whose bones stretch them one way have normals that lean a little wrong.
- A figure's feet slide if it is moved at another speed than its clip walks at.
