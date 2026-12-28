# What was copied here, and from where

From **Bones**, an engine in Blood: <https://github.com/spacemandev-git/bones-games-engine> in the state of commit `60f5df6d`, MIT, copyright (c) 2026
spacemandev. Its licence is [`LICENSE-BONES`](LICENSE-BONES), in full. Everything else in this package is Duniya's own.

| There | Here | What changed |
|---|---|---|
| `engine/anim/ik.blood`: `look_at` | `src/look.blood`: `Figure.look` | Duniya's axes (a figure looks along +z, theirs along -z), rest pose and bits of `core.maths`. The shares of chest and neck, and the fading behind the back, are theirs. New: it comes in, goes out and follows by springs with a state of its own; the chest is asked last and only turned; an eighth of what the gait does with the head stays, as in their `gaze`; the way is counted from where the figure faces and not from the hips, which swing. |
| `engine/anim/ik.blood`: `Grip.tip` | `src/feet.blood`: `tip_for` | The thought alone, that a foot left behind rises on its ball before the hips come down. The code is new. |
| `engine/anim/control_tests.blood`: "the head finds its target and stops at its limit" | `src/anim_tests.blood`: "the head turns to what is looked at ..." | Written anew for this package's bodies, with more places. |

Tried and not taken: `Facing` of `engine/anim/leap.blood`, head and chest ahead of the hips in a turn. A clip of a person who turns has that in it
already; on top of it the head went past the new way and came back.
