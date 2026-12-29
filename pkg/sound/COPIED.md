# What came from Bones

The larger part of this package is a port of `engine/mixer` of [Bones](https://github.com/spacemandev-git/bones-games-engine), commit
`60f5df6d` of 27 December 2026, MIT, copyright (c) 2026 spacemandev. Its notice is in [LICENSE-BONES](LICENSE-BONES). Nothing of Bones was
built or run for it: the code was read, taken over file by file, and is proved by the tests here.

| Here | There | What was changed |
|---|---|---|
| `dsp.blood` | `dsp.blood` | Only the namespace |
| `clip.blood` | `clip.blood` | `padded` and `FP` came from `player.blood` |
| `fx.blood` | `fx.blood` | Only the namespace |
| `head.blood` | `head.blood` | Only the namespace |
| `space.blood` | `space.blood` | Surfaces are an enum of ours and not Bones' numbers; `Ears.toward` came from `corners.blood`; `Ears.is_sane` is new |
| `mixer.blood`, `mix.blood` | `mixer.blood` | Below |
| `wav.blood`, `analyse.blood` | the same | Only the namespace |
| `picture.blood` | `picture.blood` | Its own `Picture`; the PNG is written by whoever has a file to write it to |
| `qoa.blood` | `qoa.blood`, of version 0.9 (commit `f7b737521`) | Read a piece at a time (`Unpacking`), and a piece asks for no memory. A file that is cut short is refused: there one that ended between two frames was a shorter sound. How a clip loops goes with it, behind the last frame. A 16-bit sample goes in as it was; there it was scaled by 32767 and read back by 32768. No Ogg Vorbis |
| `*_tests.blood` | the tests in those files, `mixer_tests.blood`, `head_tests.blood` | Each file's tests lie beside it. Sounds made from words became clips made in the test |

`vec3.blood` and `block_tests.blood` are ours.

**Changed in the mixer**

- Left out: streams, engines, composed music, sounds made from words, sound round corners, more than one pair of ears, `play_once`, the
  spectrum, and all that belonged to a device (`pump`, `work`, and what a mixer does while nobody can hear it).
- A block asks for no memory. In Bones choosing the rooms made a list every eighth block, sorting the voices made one when there
  were more than 64, and the first block of all made the limiter.
- The limiter comes after the last fader. Before, a master fader above 1 could lift the end over full scale.
- A place that is not a number silences its voice. Before, one such sample rang in the rooms for ever.
- A reverb that takes on another room starts at that room's lengths, empty. Before, it glided there while it rang, and the ringing slid in
  pitch for seconds: at the start of every scene, and on entering a room. The spectrogram showed it, no number did.
- What is under -180 dB leaves as 0, so silence is zeros. Before, the filters' guard against slow numbers was let out.
- `muffle` sets what stands before a voice from outside; `occlude` asks a ray function, as in Bones.

**Known, and left as it was:** a clip whose loop ends before the clip does has three samples after its loop's end that belong to the
loop's beginning; played without looping it steps there. A voice is late by its ears, and never by the distance: thunder does not follow lightning.
