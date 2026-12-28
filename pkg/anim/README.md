# anim

A figure that moves by clips: a Motion Model it follows, motion matching, the joint pose, and the procedural pass that keeps
its feet where they stand. Values in, values out. It opens no file, reads no clock, draws nothing and is granted nothing
(`caps: []`); it depends on `core` only. The skeleton, the clips and every number of how it moves are the caller's.

```sh
blood test pkg/anim          # on a made-up body with made-up clips: nobody's capture is needed
python3 pkg/anim/tools/plant.py    # plants faults in the bytes of a library, the feet and the look, each of which a test must catch
python3 pkg/anim/tools/turns.py    # measures the grey room's figure in 32 turns: do its feet float, slide, does it sink
```

```blood
let m = anim.Matrix.build(library)                                  // once, at load: what a search looks through
let f = anim.Figure.new(library, m, skeleton, tuning, asked)        // it stands, and can be drawn
// each tick, after the world's:
f.tick(library, m, skeleton, tuning, anim.Asked { model, drive, law, footing, tags: 1 }) { at, reach => height_of_the_ground(at, reach) }
draw(f.places, f.turns)                                             // each joint in the world
```

| Name | What it is |
|---|---|
| `Skeleton` | Joints, their parents and offsets, two `Leg`s (hip, knee, ankle, ball, and where heel and ball touch), the joint that bends, and which joint is on the other side. With `chest`, `neck` and `head` named it can look at a place; `nod` is how far the clips bend neck and head forward when one looks straight ahead. `check()` refuses what this could not work on and says why. |
| `Bvh.parse`, `Skeleton.map` | A motion file, and which of its joints drives which of ours. A bone more than a millimetre off is refused: another body wants retargeting first. |
| `Library` | Clips at one frame a tick: `add` a stretch of a file, `mirror` everything, `encode` and `decode` as bytes. The root is made here; `Rooted` says over how many frames, and a clip that turns right about wants a narrower one for the facing. Each frame says for heel and ball apart whether it is down. |
| `Model`, `Drive`, `Law` | Where it should be, what is wanted, and how it gets there. The law is that of `sim`'s walker, so its future is the walker's. |
| `Asked`, `Footing` | What a figure is told in a tick: the model, the drive, on the ground or not, carried how far, landed how fast, how deep in water, how much room a wall leaves, and which clips it may use (`tags`), and which are for one who is sent back where it came from (`about`). `upper` is what head and chest are to do meanwhile. |
| `Upper` | `look`: a place in the world to look at, or none. A place to aim at and places for the hands belong here when something can do them. |
| `Tuning`, `NUMBERS`, `Tuning.set` | The 49 numbers of how it moves, by name, so that they can come from a game's hot half with every tick. |
| `Figure` | One figure. Read: `places`, `turns`, `root`, `facing`, `row`, `jumped`, `slips`, `down`, `sole(side)`, `hash()`, `not_a_number()`. |

## A library as bytes

`encode` packs and `decode` unpacks. A frame of a body of 24 joints takes about 49 bytes, where its numbers take 420: whole numbers, as
the differences of their differences, eight at a time in as many bits as the widest needs. The grey room's 33 clips, 22,972 frames,
are 1.13 MB. No mirrored clip and no ankle is in the file: a game calls `mirror` after `decode`, and the ankles follow from the pose.

What comes back is near what went in, and is then the clip: the same on every machine. A test holds a joint's turn to 0.013 degrees,
and root and pelvis to 0.013 mm. In the grey room's clips that puts heel and ball within 0.41 mm of where they were, 0.13 in the mean.
Bytes that were cut or changed, that are of another form (`FORM`), or that were made for another body, are refused in words. There is no
way to read an old form: clips are made again from their sources.

## What a tick does

1. **Chooses.** Every 6 ticks, or at once when what is wanted changes much, all frames are searched for the one most like this
   pose and this way ahead: 27 numbers a frame, eight frames at a time, with the same bits on every machine. It goes there only if that
   is clearly better than playing on. One who stands and wants nothing is asked to be still.
   **Turning about.** One who goes at `about_speed` or more and is sent, and is to face, more than `about_angle` off its own way
   is given a clip of the tags in `Asked.about`, if there is one: the way ahead is asked as if the model were `about_ease` as quick, and
   the clip is played out, whole, at `about_rate`, until the figure faces the way it was sent (within `about_done`), or is sent
   elsewhere, or leaves the ground. The clip's turn is made up to 1.5 times as wide, or 0.6, so that it ends there. No legs
   turn as fast as a model does, so the root may be `about_radius` from it so long, and no more than `room`; then the hold
   closes again with the half-time `about_half`; until then it does not turn about once more for the same. With `about` at 0 none of
   this happens.
2. **Goes over.** The difference between the old frame and the new dies away; nothing is played twice.
3. **Keeps up.** The root goes by the clip's own step. A clip that is too slow or too fast is played quicker or slower and its
   strides are made longer or shorter, each by half. What is left is made up while it steps, and is never over `hold_radius`, but
   when it turns about.
4. **Looks.** Head, neck and chest turn towards `upper.look`, over whatever the clip does with them: the head all of the way, the neck six tenths,
   the chest a fifth; no further than `look_yaw` and `look_pitch`; and less and less when the place is behind the back. It comes in, follows
   and goes out with the half-time `look_half`. No leg and no hip is touched: a test holds them to the bit. The way of doing it is from
   the engine Bones ([`COPIED.md`](COPIED.md)).
5. **Stands.** A heel or a ball that the clip has down stays where it is in the world; the foot turns about it, and lies flat when both
   are down. The ground is asked for under each, and 0.3 m ahead of a foot on its way, by distance and not by time. Hips come
   down for a foot below, by `hips_drop` at most; on level ground a foot left behind first rises on its ball, and then they come down by
   `hips_level` at most. A foot twisted by more than `foot_twist` turns on its spot. One that is pulled further than `foot_pull`, or half as
   far again if it stands alone, is lifted and set down again: it does not glide.
6. **Makes what no clip shows.** Giving way at a landing, feet drawn up in the air, feet lifted higher in water.

`tick` asks for no memory: a test under `@budget(max_heap_allocs: 0)` holds that through jumps, landings and turns.

## What it is not

- **It does not move anybody.** The model leads, the figure follows, and nothing in it is read back. So a game may keep it out of
  the world's hash (`walk` does). A game that must read a hand's place, or lets a clip carry the player, has to
  make `Figure` part of its simulated state: it is plain values, but it has no snapshot yet.
- One full-body layer, and a look over it. No partial layers, no aiming, no hands, no eyes, no action packs, no hair or cloth ([chapter 15](../../docs/design/15-characters.md) has the design).
- Two legs. A creature with four wants another pass; `Skeleton.legs` is an array of two.
- It is at 60 ticks a second (`core.TICKS_PER_SECOND`), and clips are brought to that when they are added.
