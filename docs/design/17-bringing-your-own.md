# 17 — Bringing your own

*Not built. A trial of motion and sound was made in December 2026, and what it showed is in section 6.*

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
| GLB: meshes, maps | Ours, with Bloodshot's `gltf3d` (MIT, 675 lines) as the model | Tried: bones and animation. That one reads neither |
| MP3 | Ours, written from the standard | Tried: ffmpeg's answer differs by 127 dB under the sound or less |
| FBX | Ours | Not written. A GPL reader cannot go into an MIT engine, so none is read either |

MP3, FBX and the bones in GLB are the large pieces.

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

**Models.** Scale against the figure, triangles against a budget, holes and loose parts counted, maps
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