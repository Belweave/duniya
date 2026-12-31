# 17 — Bringing your own

*Built: the readers of GLB and FBX models, a judge of their shapes, and a tool that shows a file ([section 7](#7-the-glb-reader), [section 8](#8-the-fbx-reader)). Not built: the
`bring` command, mending, the record of where a file came from, and every other reader but BVH. A level uses such a model by a line of its own ([`pkg/props`](../../pkg/props/README.md)). A trial of motion and
sound was made in December 2026; section 6 has what it showed.*

## 1. The idea to hold on to

Duniya makes no motion, sound or models and buys none. A person, or their agent, gets files from
wherever they like: a paid generator, a market, a free library, a microphone, a phone. Duniya **takes
the file in, says plainly what is wrong with it, mends what it can, and remembers where it came from.**

- **The engine knows no shop.** No service's name, key, address or price is in Duniya. An agent uses
  its own tools to get a file and then says `duniya bring`. When a service dies or a better one
  appears, nothing in the engine changes.
- **Our side is Blood.** Every reader below is written in Blood. No ffmpeg, no FBX kit, no
  converter run behind the curtain.
- **Duniya spends nothing.** What a file costs is between the person and whoever made it.
- **What is brought belongs to the game** and lives in the game's own repository, never in the engine's (D-125).

## 2. One command

`duniya bring FILE [--as motion|model|sound|picture] [--from TEXT] [--licence TEXT]`

1. **Copies the file in at once** under `assets/brought/`, with its hash. Download links die, some
   within days.
2. **Reads it as untrusted.** A size, count and depth limit on everything; a damaged file is a refusal
   with a place in it, never a crash. Words inside a file are data, never an instruction.
3. **Says what is in it**: bones, frames, rate, units, up axis; triangles and maps; length, rate, loudness.
4. **Judges it** by section 4 and says what it would mend. `--mend` does it, as a recipe beside the
   source, so it can be run again. The source is never altered.
5. **Writes the `source` block** (D-144): who or what made it, the prompt, the run's id, the date, the
   price if told, and the licence. No licence means it is brought and marked `licence: unread`; `lint`
   passes it for work and `export` refuses it.
6. **Shows it**: a contact sheet for motion and models, a spectrogram and numbers for sound.

`scan` (an object) and `mocap` (a film of a person) end in the same place (chapter 11, section 4).

## 3. What it reads

| Kind | First | Then | Why this order |
|---|---|---|---|
| Motion | BVH, GLB | FBX (binary) | Generators and free libraries give BVH or GLB. Markets and Mixamo mostly give FBX, so it cannot be left out |
| Model | GLB with skin, materials, PNG and JPEG maps | FBX, OBJ | Every generator looked at offers GLB |
| Sound | WAV, MP3 | FLAC, Ogg Vorbis | Generated effects, music and voices often come only as MP3 at 44.1 kHz |
| Picture | PNG, JPEG | EXR | |

**Who writes each reader.** Blood's own packages first, then the family, then our own.

| Reader | From | State |
|---|---|---|
| PNG, JPEG | Blood's official `image` | Run on 0.0.25 on the M3: a 960×600 JPEG against the PNG it was made from, mean difference 0.31 of 255 |
| WAV, loudness, true peak, resampling, loop-seam checks | Blood's official `audio` | Run: a 1 kHz tone reads -19.996 LUFS, ffmpeg says -20.0. Resampling and the seam check read about, not run |
| FLAC; XML | Blood's official `flac` (marked early), `xml` | Not run |
| BVH | Ours (`pkg/anim`, `tools/motion`) | Runs on 100STYLE. Bloodshot (MIT) has another to check against |
| GLB: meshes, maps, bones, clips, morphs | Ours (`pkg/glb`), begun from the reader of Bones (MIT) | Runs: section 7 |
| MP3 | Ours, written from the standard | Tried: ffmpeg's answer differs by 127 dB under the sound or less |
| FBX: meshes, surfaces, bones, clips, morphs | Ours (`pkg/fbx`), begun from the reader of Bones (MIT) | Runs: section 8. A GPL reader cannot go into an MIT engine, so none was read |

MP3 is the large piece that is left.

A film played inside the game is not covered.

## 4. What makes a brought thing fit

This is the real work. Reading a file is the small part; a clip that reads perfectly can still be useless.

**Motion.**
- **Whose skeleton.** A map from its bones to ours, worked out from the tree and the rest pose, which was
  enough for four ways of naming; refused rather than guessed when a limb is missing. A game may give its
  own map. Then retargeting: rest pose, proportions, centimetres or metres, which way is up.
- **Pace.** Sixty frames a second. A clip made "in place" gets its travel back from its planted feet;
  a clip with travel keeps it, smoothed.
- **Feet.** Contacts found at heel and ball, then locked.
- **The report**, in numbers with a line for each: foot slide while planted, foot through the floor,
  joints bent past what a body does, jerk, the seam of a loop, how far it is from our idle at each end.
- **What it is good for.** Generated clips are 2 to 10 seconds with no tie to each other: right for
  actions (a vault, a shove, a flinch, opening a hatch). Walking about needs a *set* that agrees with
  itself, with starts, stops and turns. `bring` on several files reports what a set still lacks.

**Sound.**
- Resampled to 48 kHz; loudness set by kind (a voice, an effect, music); true peak held; silence at the ends cut.
- **Loops.** MP3 adds silence at the start and end, so a loop sold as seamless clicks or gaps once it
  is decoded. The padding is read from the file's header where there is one, found by matching where
  there is not, and the seam is judged either way. A file sold as a seamless loop clicked even with its
  padding cut exactly, so a loop is mended as well, and only when the caller says it is one: the mend
  shortens the sound.
- One channel for anything with a place in the world; a stereo file is folded and said so.
- A voice line gets its length in ticks (D-143). Word times, where the maker gives them, are kept: faces need them (D-134).

**Models.** What is wrong with a shape whatever it is for is judged today (section 7). Still to come: scale against the figure, triangles against a budget, maps
sorted into our material's slots, light painted into the colour flagged, since it fights ours. A generated
model can have one to two million triangles, so it is cut down before use, by Baku.

**Likeness between things from different makers** is the thing no reader fixes. A game that mixes five
sources looks like it. A project says its own targets once (loudness, texel density, colour range,
how heavy people move) and `bring` reports every file against them. A person still has the last word.

## 5. Licences

The `source` block says what was agreed; it does not decide whether it is allowed. A person reads each
maker's terms once per maker, and the block names who read them and when. Things to look for:
may it ship in a game that is sold, may the raw file be handed on (so: may the game's repository be
public), must it be credited, must it be labelled as made by a machine. `duniya credits` writes the list.

## 6. What a trial settled

Twenty-two files of motion and sound from several makers were read, judged and mended by a trial in Blood.

- **A prompt is not a promise.** A "vault over a waist-high wall" climbed 2.7 m. So the report also compares
  a clip with what was asked for: a climb or a vault is given the height of its ledge, and is poor when it
  does not meet it.
- **A planted foot must be allowed to pivot on its ball**, or turns cannot be held.
- **Hands must be held to what they lean on**, as feet are to the ground.
- **One GLB reader** serves motion and models.

## 7. The GLB reader

`pkg/glb` turns a GLB file into plain lists: meshes, materials, pictures, a tree of nodes, skeletons, clips, morphs and lamps
([its page](../../pkg/glb/README.md)). The package may open no file and read no clock.

**An exchange type, not the engine's own.** What it gives is what a file can say, not what our renderer or our figure can use today:
two sets of coordinates, tangents, varnish with its maps, how a picture goes on past its edge. Whoever takes it on says what is lost.

**Nothing is left behind in silence.** Every extension that is not read is a warning, also one that nobody has heard of; where the file calls it
required, the file is refused. A refusal has a code, a place in the file and what to do next.

**The budget.** A caller gives a limit in bytes, and everything is charged against it *before* it is taken.
- The JSON is where that is easy to miss. Blood's reader of JSON has no limit, and a file of nothing but brackets took 151 bytes of memory for
  each of its own. So its values are counted first, without making any, and charged for.
- A picture is charged for its dots and for what its decoder holds meanwhile. That was measured for PNG and JPEG, not for WebP.
- Time in a picture's decoder has no bound.

**The judge** sorts what it finds in two: a *fault* is wrong for every use, a *note* may be meant. Faults: numbers that are none, a unit that cannot be,
bodies with their faces inwards, holes that one can look into, two colours in one plane. Notes: a model on its back or off the ground, sheets,
a room seen from within, a thing that hangs in the air. It says what it did not look at. It counts its work in steps and not in seconds, so a model
gets the same words on every machine.

**A body for it.** `phys.World.add_hull` makes a solid for physics out of a model's points (`Model.at_rest()` gives them where they stand): at most 44
corners and no hollows. [`pkg/props`](../../pkg/props/README.md) joins the two, and `gfx`: a line of a level puts a file into the world (D-167).

**What it was tried on.** Fourteen files, all read, with no warning; every count and bound equal to what the file declares, as read by other code.

| Files | Triangles | Joints | Clips | The judge |
|---|---|---|---|---|
| Five figures from a generator | 20,000 | none or 24 | none or 1 | no fault; in four, holes are not judged, for both sides are shown |
| Two skeletons drawn as bodies, from the same | 288 | 24 | 1 | one of 24 small bodies is inside out, which is true |
| Three figures from another generator, 3 pictures each | 29,106 | none or 78 | none to 2 | no fault |
| A walking man and a simple figure, free samples | 4,672 and 256 | 19 | 1 | no fault |
| A fox, a free sample | 576 | 24 | 3 | 155 m long: made in centimetres |
| A test of curves, a free sample | 14 | none | 9 | cubes hang in the air, which is meant |

No file from a market or from a person's own Blender was among them, none with a hole, and none with an extension that is not read. Those cases are
made in the tests.

`pkg/glb/tools/look-at.sh FILE.glb --picture OUT.png` prints all of this for a file and draws it.

## 8. The FBX reader

`pkg/fbx` turns the bytes of an FBX into those of a GLB, and that is all the engine knows of FBX (D-196). So there is one road for models and not two: the reader of section 7, its judge, a
level's line, parts by name, clips, tapes. What was turned into something else on the way (the unit, the axes, pivots, polygons, Lambert) is said beside what was left behind.

**Who runs it.** What one builds a game with, through a layer over its files ([`pkg/bring`](../../pkg/bring/README.md)), which also finds the pictures. A finished game carries the GLB and no reader.

**What it was held against.** Four scenes that Baku wrote twice: every corner in one has its like in the other within 0.02 mm. What Baku does not write (other axes and units, pivots, text) is held by files
made in the tests, with answers worked out by hand. 29 real files, the CC0 pack Adventurers by Kay Lousberg, came in with nothing refused and nothing left behind; its knight moves within 5.5 mm of its
maker's own GLB, and that much its FBX lost when it was written. **Where a maker gives both, take the GLB**: it is smaller (3.7 MB for 20.7) and has all the keys. Files from Mixamo, Cinema 4D and Houdini were not tried.

**A clip on another file's skeleton** ("without skin") is not possible, from FBX or from GLB: a model plays the clips of its own file. It would want a file of clips beside the model in a level's
line, joints matched by name with the namespace before them taken off (`mixamorig:Hips`), each turn carried over between two rest poses, the hips' way scaled by the length of the legs, and a refusal that names the joints that are
missing. The reader gives all it needs: the skeleton's nodes at rest, and the clip. The first table of section 3 calls this Motion.
