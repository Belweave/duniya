# 14 — Assets, cooking and streaming

The packs, the cooker and the streamer are not built: for them this chapter is a design. What exists is small. A level takes GLB files as they are,
while it is made (section 2a, [`pkg/props`](../../pkg/props/README.md)); the grey room's clips are made into one pack by a tool ([`tools/motion`](../../tools/motion/README.md)),
and a finished app reads its packs from disk ([`pkg/ship`](../../pkg/ship/README.md)).

## 1. Three forms of everything

| Form | Where | Who writes it |
|---|---|---|
| **Source** | `assets/` and `world/` in Git | Agents and people, through Baku and commands |
| **Cooked** | A content-addressed store outside Git | `cook`, `bake` |
| **Packed** | One pack per streaming chunk | `pack` |

The game reads only packs. A development build can patch a pack in place when one source changes.

## 2. Sources

- **Models, rigs, clips**: GLB from Blender through Baku. The recipe script that made a model is
  kept beside it, so every asset can be rebuilt from text.
- **What glTF cannot carry** goes in a sidecar file written by the same recipe: lightmap density,
  LOD chain, capsule rig, material layers, cover and edge markup, chunk membership. glTF is an
  interchange format into the cooker and never a runtime format.
- **Placement**: `world/<chunk>/<thing>` text files, one thing per file, validated against the
  part's schema (chapter 10, section 5).
- **Definitions**: Blood, in the game image.
- **Textures, sound**: ordinary files with a small text sidecar for cook settings.
- **Where a file came from (D-144).** Every sidecar has a `source` block: the tool or person that made the file, the recipe,
  prompt or take it came from, and its licence as a person read it (D-125). `lint` fails an
  asset without one. The cooker reads files, never a tool's service.
- **Files from outside (D-147)**: motion, models and sound that people buy, generate or find come in
  through `bring` ([chapter 17](17-bringing-your-own.md)).
- **Captures (D-144).** A face take (52 curves as CSV or JSON), a filmed move and a
  scan are sources under `assets/capture/`, kept raw. The face take is cooked to a `FaceTrack` by
  a step in Blood. A filmed move goes through `mocap` and a scan through `scan` (chapter 11,
  section 4), both ending in a GLB from Baku with its recipe. A raw take of a real person
  does not belong in a public repository.

Every asset has a stable id assigned at creation. Nothing is looked up by path at run time. Santa
Monica bolted an asset database on late and paid for it; their advice was "plan to ship your
interim solution".

## 2a. A model with no cooker (D-167)

*Built in `pkg/props`.* Until there is a cooker, a level reads the GLB files it names while it is made, and never in a tick: the service that
reads is not there for one. Each file is read, judged and made ready once, however many things are of it.

- **A budget in place of a cooked size**: triangles, materials and bytes of pictures, each with a refusal that has the number in it.
- **Pictures are held unpacked**, at one of two sizes, so a level has room for some fifty of 1024 x 1024 in 256 MB. Block formats (section 3) would hold four times as many.
- **The file's hash is part of the level's name**, so a tape refuses to play on another model.
- **A game's own level names a file by its path in the game's folder** (`kit.model`). The level stays a constant of the game's image: whoever asks the image for it reads the files then, before there
  is a world, so a level is still plain values and a tick still has nothing to read with. A finished app asks its own level what to carry, and is not made while nobody says whose a model is.
- **What it costs** is the start: every picture is decoded, made square and copied smaller each time a program begins. A cooker would do this once.

## 2b. Ground, sea and places by the thousand (D-201)

*Built in `pkg/land`, `kit.land_part` and `Level.sown`.* A constant of the game's image has narrow limits, and a coast does not fit through them. So a tool of the game's own makes it beforehand from a drawing in
code and writes one `.land` file: meshes by name, cut in pieces that a camera can leave out, and places by the form that stands there. The level says in a line what each is made of.

- **`pkg/land` has what any such tool needs**: heights with rain and slides that wear them, a square cut smaller where a rule wants it (`Square.cut`), a mesh from elsewhere cut in pieces (`parted`), the file. What the land
  looks like is the game's drawing; the engine has none.
- **There is no hole**, for a large cell takes the corners of the small ones beside it; and nothing jumps, for no mesh is ever another. That holds where one goes about in known places, along a road. A camera that goes
  anywhere wants ground that follows it, and that is not built.
- **One body**, one name and one surface for all pieces of a part; a wheel and a foot meet the very triangles that are seen. A piece the file has as only seen has no body.
- **A piece may be in a layer** (`.in_layers(2)`): a smooth unseen edge that holds cars, with a gap for nobody and people walking through it, for `api.Gait.stops_at` leaves that layer out. A body of the file may be met and not seen (`Part.seen`).
- **One place, several forms**: `kit.sown(..).shown_as(form).seen_from(40.0).seen_to(110.0)`; where one ends the next begins, and there is always one and never both. Rows that stand on the same places, are worn alike and begin where the last ends are told to the chip as one thing with further meshes (`gfx.Thing.then`), streamed or not: one record for each place and not one for each form, and every form stands on the same point, so nothing moves when it changes. A meadow of 200 000 places in three forms is 200 000 records, a wood or a field of stones likewise. A form that lacks a surface the others have ends the chain and is told apart.
- **An app carries the file by itself**, as it does a model: `Said.files` names it, and `credits.txt` must lie beside it.
- **What is sown** is told to the chip once, with what stands (D-190), each kind seen to its own distance (`seen_to`), and is a picture only. With `ragged` each place has distances a little of its own, so a meadow thins out without a ring. Leaves that wear the normals of their crown say so (`kit.Wearing.whole`). A picture that several files have is on the chip once.
- **People who walk by themselves do not know such ground yet**: no mesh of ways is made of it.

## 2c. Pages and their keeper

*Built in [`pkg/stream`](../../pkg/stream/README.md): the file, the keeper, a carrier from a file, the cutter for lands ([`pkg/cells`](../../pkg/cells/README.md), `duniya cells`), the thread, and the picture of a game whose light says `kit.Streams`. Not built: pictures and models as pages, bodies by the cell, pages from the web, and a floor for several cells together.*
Beside the level graph of section 5, which is for a string of rooms, this is for open ground: everything has a floor that never leaves, and what is finer comes by what the picture would lose without it.

## 3. Cooking

- **Deterministic**: the same source bytes, cooker version and settings give the same output
  bytes, on Apple silicon and on x86-64. That is to be checked, and it makes the cache correct.
- **Content-addressed**: a blob's name is the hash of its inputs. Incremental builds fall out.
- **Command-line and plain**: `duniya cook THING`. Naughty Dog's lesson from Uncharted 1 was that
  clever tools arrived before anyone could run a level; they went back to simple builders over text files.
- **Budgets are inputs**: a chunk declares its memory budget; cooking into it and going over is a failure with the numbers.

What the cooker must contain, all in Blood:

| Step | The least that will do | Better |
|---|---|---|
| Meshes | Quantised vertices, cache-optimised indices, LODs made in Blender | Meshlets, automatic LODs |
| Textures | A small set of block formats (BC1, BC4, BC5, BC7 in one mode, an HDR format for lightmaps) | Full BC7 and BC6H, ASTC for Apple-only memory savings |
| Animation | Uniform samples, quantised. Unpacked, a pose is 393 bytes a frame, 21 MB for 15 minutes; 16-bit rotations are guessed to bring a frame under 160 bytes | Variable bit rate per track with error measured on skin |
| Collision | Hulls and triangle meshes for bbox3d. A mesh has one side, so a wall met from both sides needs both; and on a mesh bbox3d's mover allocates on every call | |
| Navigation | A navmesh baked from collision, cover edges and ledges detected | Traversal links |
| Lighting | Lightmaps and probes from `bake`, with probe occlusion, which chapter 13, section 3 counts on | Bent cones |
| Pipelines | The list, from materials × passes × layouts. On Metal also the shader libraries and a binary archive for each GPU family, each with its hash: about 2.5 MB for 208 pipelines. The cook needs Apple's `metal` compiler, which D-123 allows | Archives for other chips than the one that cooks (`metal-tt`, untried) |
| Morph targets (D-134) | Sparse deltas per head, from glTF | |
| Animated-vertex meshes (D-132) | Positions and normals per frame, quantised, from a Baku bake. One fed by a rule and not by a bake took 403,608 bytes a frame for 50,451 points, 37 MB for six seconds. It needs one fixed grid of points through the clip, which a fluid bake may not give | Compression between frames |
| Face tracks (D-134) | Weight curves per spoken line, from phoneme times or a capture take | |
| Sound (D-143) | Loudness set with `audio`; streams to FLAC, short sounds to PCM; a line's length in ticks; radio filtering | A smaller codec, written in Blood |
| Type (D-139) | A mesh or a distance-field texture per line, made by Baku | A glyph atlas |

BC formats are supported on every Apple silicon Mac we target, so one texture family serves all
three systems. Encoders are the largest piece of new Blood here.

## 4. Packs (D-112)

Modelled on Santa Monica's wads and Sucker Punch's packs (section 8).

- **One pack per chunk**, plus one per character and one for the boot set.
- **Laid out as it will sit in memory**: offsets, not pointers, with a header and a table of
  contents. Loading is a few reads and no fix-up. GPU payloads are separate from CPU metadata so
  they can go straight to GPU memory.
- **Memory-mapped.**
- **A declared budget**, checked at pack time and printed by `probe`.
- **The boot manifest** holds the lowest mips of every texture and the lowest LOD of every mesh,
  so the world can always be drawn, blurry, before its pack arrives.

## 5. The level graph and streaming (D-113)

A linear game is "a long piece of string", sometimes "a star with bits of string". Duniya says so in data.

- **Chunks** are nodes. Each has a pack and a budget.
- **Valves** are edges: a squeeze, a climb, a door, a lift, or a cut to a cinematic. A valve has a
  minimum crossing time and may be one-way. After a one-way valve the chunk behind can be dropped.
- **Hubs** are budgeted as their own pack plus the largest neighbour, not the sum.
- The rule for the string: chunks N−1, N and N+1 fit the budget together. The numbers are in
  chapter 10, section 12.
- **What is seen while crossing a valve is a chunk.** A lift down a wall shows the wall and the
  view from it for its whole ride; that content needs a pack, so the ride is a node of the graph
  and the string rule counts it. A valve with nothing of its own to show (a squeeze) stays an edge.

The **streamer** holds a wanted set and converges on it. Tasks and regions add to and remove from
the set; nothing else loads anything. Loading is therefore declarative and can be replayed from a tape.

Inside a chunk, load order is: collision and gameplay, then low mips and low LODs, then lightmaps
and probes, then high mips. A chunk is playable after the first.

**Required-by distance.** A region that wants a chunk must be far enough ahead that the chunk
arrives in time at the player's top speed and the *measured* read rate of the slowest disk we
support. `lint` computes this and fails a region placed too late.

**Who cuts the chunks?** At Naughty Dog, people do, for every metre. Here a command proposes cuts
from visibility and memory (`chunk suggest`), and `lint` proves the result fits. A person or an
agent adjusts and the proof is rerun.

Two questions must both be asked of any streaming test: was it in time, and was anything missing
in view. A loader test proves nothing until it prints what came and what went.

## 6. Room for no cuts (D-124)

God of War's unbroken camera cost little in camera code and a great deal everywhere else. Six
things are cheap to reserve now and expensive to retrofit:

1. A cut is an explicit event that temporal effects, cloth and sound are told about.
2. Control authority is a number from 0 to 1 per input channel, not "in a cinematic: yes or no".
3. Cinematic cameras are authored relative to an anchor, never in world space.
4. Streaming is driven by the level graph. A cut may be a valve; a cut is never the only way to load.
5. One query answers "is this visible to any active camera now".
6. One on-screen service, used by AI, companions and spawning alike. It takes the simulation's
   camera: what the rig stack gives at the tick, with the window's real aspect and field of view
   and a stated margin, before shake, smoothing and late latching. Presentation's camera is never
   asked, so the answer is on the tape and the simulation reads nothing of presentation (chapter 10, section 2). Santa Monica had three meanings of "on screen" and
   ultrawide monitors broke them.

What we do not pay for in a The Last of Us-style game: acceleration-continuous camera blends, a
camera that never rests, teleports hidden under motion blur, and one continuous authored space.

## 7. Risks particular to this chapter

- Texture and mesh processing in Blood is new work with no library to lean on.
- Lightmap UV quality and light leaks are a long tail of content-specific faults at both studios.
- Streaming tuned on one disk does not survive another. Hence measured read rates.

## 8. Sources

- McAuley and Pettineo, "Maya as Editor: The game development approach of Santa Monica Studio", REAC 2024.
- Santa Monica Studio, "The No-Cut Camera", *Worlds Collide* podcast.
- Adrian Bentley, "Zen of Streaming: Building and Loading 'Ghost of Tsushima'", GDC 2021.
- Elan Ruskin, "Marvel's Spider-Man: A Technical Postmortem", GDC 2019.
- Jason Gregory, "Dogged Determination: Technology and Process at Naughty Dog, Inc.", 2014.
