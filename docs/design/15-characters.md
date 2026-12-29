# 15 — Characters: animation, AI, camera, cinematics, sound, player mechanics

What a character needs, from its feet to its voice. Built: a figure that walks by motion matching, and a
camera behind it. The rest is design, and each section says so. Measurements are of December 2026. The
sources are in section 8.

## 1. Animation

### The stack

```
 Motion Model (simulation: where the root should go)
      │
 motion matching ── picks clip and frame for locomotion
      │
 layers ── full-body action slot · upper-body partial · additive aim and lean
      │
 procedural pass ── steer to trajectory · time scale · foot and hand IK · look-at
      │
 secondary ── spring bones for hair and straps (presentation only)
```

### Motion matching (D-115)

Every tick, for each character, find the frame in the clip library whose pose and future
trajectory best match what the Motion Model wants. Naughty Dog's recipe for Part II:

- **Features**: both ankles and the top of the spine (position and velocity), a facing axis.
- **Trajectory**: three samples up to 1.8 s ahead, one up to 0.7 s behind.
- **Normalised** features, with weights in a pose group and a goal group.
- **Biases** toward the next frame of the current clip, and toward core loops under steady input.
- **Layers**: clip subsets (stairs, wading) hidden behind a large cost that gameplay removes.
- **Cost**: 0.5 to 1.0 ms per character on a PS4.

The search is a dot product over a struct-of-arrays matrix: Blood's SIMD and `std.SoA`, one task
per character. For a set of some minutes it is brute force.

**As a first trial ran it** (the same run hash on a Haswell and an M3, so the matcher's choices are the same
bits on both):

- **The search does not run every tick.** It runs every 6 ticks, and at once when the input
  changes; the characters' searches are spread over ticks. A jump to another frame is taken
  only when it costs under 0.9 of playing on.
- **Features as run**: 27 floats a frame. Where the root will be and face in 20, 40 and 60
  frames; both feet's place and speed; the pelvis's speed. No sample of the past.
- **Cost.** One search over a 15-minute set (30,628 rows): 146 µs at the median on the M3 at a load
  of 4 to 9, 185 µs on the Haswell. It is 7 ns a row, so brute force holds for a set of this size; an hour of data would be about 1.5 ms on the Haswell (arithmetic). Eight characters, with
  their poses and the pass below: 201 µs a tick at the median and 645 µs at the 99th percentile
  on the M3, on one thread. All eight searching in one tick would be about 1.5 ms: the
  spreading is part of the design. The tails were taken on a busy machine.
- **Memory.** Poses 21.3 MB unpacked (393 bytes a frame), features 5.8 MB (108 bytes a frame).
- **The procedural pass is what makes it stand.** Without it, feet the data plants slid at
  23 cm/s and the character drifted a mean of 32 cm from its Motion Model. Three parts: root
  motion blended across a jump by a decaying offset; a hold that pulls the root to the model
  and never leaves it further than 15 cm or 45°; feet locked by two-bone IK, the hips dropping
  by up to 8 cm. With all three: 3.1 cm/s, where the data's own figure is 2.9, and a mean of
  6 cm from the model. The blend and the hold each make sliding worse alone; the lock removes
  it. Steering and time scaling were not tried.

**As `pkg/anim` runs it** ([its README](../../pkg/anim/README.md); used in the grey room of
[`pkg/walk`](../../pkg/walk/README.md)). What the room taught beyond the trial:

- **The pace is a person's, and the push is what legs can give (D-160).** The room's walker went at 2.6 m/s, which is the pace of a jog, and
  stood or was round in 0.2 s, which is 2 to 5 g: no clip can be true to that. Now it walks at 1.5 m/s and runs at 4.0. It is pushed no
  harder than 3 m/s² and 1.5 more for each metre a second it goes: 5 at a walk, 9 at a run. The first push is still in the tick the
  stick moves. So a start, a stop and a turn right about are all slowed by the one rule. A clip is played up to 1.2 times as quick and its strides
  up to 1.25 times as long, and the root may be 30 cm from the capsule. Between a wall and the capsule there is less room, and it is told.
- **A jog as slow as a walk hides among the walks.** The search asks where to be, not how: at 1.5 m/s it took frames of a jog, arms bent, for
  a walk. The jog has the tag of the runs now, and the take that goes from one to the other is cut where the arms go up and come down.
- **Heel and ball touch apart**: held by the heel, then the ball, flat when both are down.
- **A foot that must be let go is lifted and set down**, never drawn over the ground. That alone took an about-turn from 94 cm/s of
  mean slide to 0.3.
- **One who stands is asked to be still.** Asked for the pose it has, it can go on stepping for ever. After a quarter of a second it
  puts its feet together, one after the other.
- **The ground is looked for ahead by distance, less the slope it stands on**; else every slope is taken for a step.
- **Which clips may be chosen counts for more than the weights.** A style called "rushed" gave every start a crouching lunge; with
  it gone the start was good with no number changed. Runs have a tag of their own, for one who runs or did a moment ago.
- **One who is sent back needs a clip of that, played out, once.** Two real takes were found (CMU 143_42 and 141_25). Among the everyday
  clips the matcher took them for steady walking too, and in a turn it left them half way. So they have tags of their own, the
  room names those for one who is sent back, and the engine plays the clip to its end and widens its turn to end where the figure
  was sent. A take ends where its actor is back at speed: with the braking behind it still in, that was chosen.
- **What made both feet leave the ground in a turn at a run was the capsule, and then the rules of the feet.** The capsule was round
  in 0.28 s; it now slows, comes round and goes in 0.57 s, as the actor of the take does. And a foot that is twisted too far turns on its spot, where it was let
  go; one that stands alone is pulled further before it is let go; one that steps is set down sooner when nothing else carries;
  one left behind rises on its ball (as in the engine Bones), and only then does the body come down, by 5 cm at most on level ground.
- **It looks at things** (`src/look.blood`, the way of it from the engine Bones). A place in the world is asked for with the tick; the head
  goes all the way to it, the neck six tenths, the chest a fifth, within 69° to a side and 34° up or down, and not at what is behind the back.
  In the room it looks at the gate while the scene opens it, and one who stands looks where the camera looks. It lies between the blend and
  the feet and moves no leg. Actors work with the head joint bent forward by some 20° against their rest pose: the skeleton says by how
  much (`nod`), or a level look tips the head back. Head and
  chest put ahead of the hips in a turn, as Bones has it, were tried in pictures and left out: the clips turn the head first of themselves, and
  with more of it the head swung past the new way. Aiming, hands and eyes are not built; what they ask for has its place beside `look`.

| Measured in the room, M3 | Stick to first movement: capsule, hips | To the speed, nine tenths: capsule, hips | Capsule to standing | Hips to standing | Root from the capsule: mean, most | Foot slide, mean |
|---|---|---|---|---|---|---|
| Walk before, 2.6 m/s | 1 tick, 2 | 0.15 s, 0.23 | 0.20 s, 0.20 m | 0.47 s, 0.37 m | 7 cm, 20 | 0.16 cm/s |
| Walk now, 1.5 m/s | 1 tick, 4 | 0.27 s, 0.37 | 0.35 s, 0.24 m | 0.42 s, 0.38 m | 4 cm, 11 | 0.07 cm/s |
| Run before, 5.2 m/s | 1 tick, 2 | 0.15 s, 0.20 | 0.28 s, 0.44 m | 0.38 s, 0.76 m | 10 cm, 30 | 0.63 cm/s |
| Run now, 4.0 m/s | 1 tick, 4 | 0.42 s, 0.40 | 0.70 s, 1.15 m | 0.83 s, 1.33 m | 7 cm, 20 | 0.07 cm/s |

Turns begun at eight moments of the stride, on the M3 (`python3 pkg/anim/tools/turns.py`). Mean, and the worst of the eight, over the 80
ticks after the stick; 60 ticks to a second. In a run straight on no foot is down for 12 ticks at a time, and before for 10:

| | Longest time with no foot down | Root from the capsule, most | Foot slide |
|---|---|---|---|
| Right about at a walk, before | 6.8 ticks, 10 | 65 cm, 73 | 0.3 cm/s, 0.7 |
| Right about at a walk, now | 2.8 ticks, 6 | 16 cm, 18 | 0.3 cm/s, 1.4 |
| Right about at a run, before | 15.3 ticks, 19 | 100 cm, 100 | 4.2 cm/s, 16 |
| Right about at a run, now | 10.1 ticks, 12 | 40 cm, 49 | 0.1 cm/s, 0.3 |
| A quarter at a walk, before | 5.5 ticks, 9 | 26 cm, 29 | 0.7 cm/s, 2.1 |
| A quarter at a walk, now | 4.8 ticks, 10 | 13 cm, 19 | 0.4 cm/s, 1.6 |
| A quarter at a run, before | 17.8 ticks, 20 | 30 cm, 30 | 6.1 cm/s, 16 |
| A quarter at a run, now | 12.1 ticks, 16 | 21 cm, 28 | 0.0 cm/s, 0.1 |

The slide is of the places that carry a foot, in ticks where they carry it. The figure costs about 30 µs a tick (1,500 ticks, load
8), against the 0.8 and 0.6 ms of chapter 10 for all characters.

| Motion | From | How it looks (judged by an agent on sheets of 8 to 12 frames; no person has watched it with care) |
|---|---|---|
| Stand, walk back, walk aside | real clips (100STYLE, CMU) | good; aside the steps are wide |
| Walk at 1.5 m/s | a real walk (100STYLE), played a little quicker and longer | a person walking: heel first, upright, arms hanging and swinging |
| Run, its start and its stop | real clips (CMU) | good; the first step dips deep, the forearms are level |
| Start and stop of a walk | matched out of turning and walking clips | good: it leans, steps off, and ends with a small step that puts the feet together |
| Turn of 90° | the same, and the feet by procedure | good |
| Turn of 180° | real clips of a plant and turn (CMU), one for a walk, one for a run | good at a walk: it brakes over the front foot, comes round upright on both feet and walks off. At a run it sits back over the planted foot, comes round on it and pushes off with a long low first step: a person who turns in earnest |
| Step up, stairs, slope | a level clip; feet, hips by procedure | good up and down; the trunk does not lean into it |
| Wade | a level clip, feet lifted higher | passable |
| Fall, jump, land | a held frame, feet drawn up, hips give way | the running jump good; the standing one stiff, arms hanging |

**Motion matching is a data problem.** Naughty Dog's first version looked wrong, and what fixed it
was the data: short structured clips, transitions cut into their own files, root trajectories
animated by hand to agree with the Motion Model. The deck says the system "relies on large MoCap
stage access". This project has none. So:

- The set comes from open data, and a game brings what that data lacks (chapter 17).
- The fallback is a blend-space state machine with pose-matched transitions. It would close none of the
  gaps below, which are gaps of data, and it needs straight loops, of which the data has even fewer.
- An **analyser** command reports speeds, turn rates and coverage of the library. Naughty Dog
  built one because "we didn't even know what data we have". Not built as a command. All 810 files of
  100STYLE were surveyed once; the table below holds what was found.
- Root trajectories are generated and smoothed by a tool, never left to automatic tangents.

### Where motion comes from (D-125)

| Source | Use | Note |
|---|---|---|
| 100STYLE | Locomotion sets | CC BY 4.0; credit required. The best fit. The files are fetched by a script with their sums and are not in Git ([`tools/motion`](../../tools/motion/README.md)). It carries walking, a jog, backing, strafes and crouched walking. **It lacks**, in all 810 files: a run (nothing over 2.8 m/s; its "run" is a jog), a plant-and-turn, stairs, straight loops, and starts and stops in an upright posture. Its high-knees clips can stand in for wading. |
| CMU | Variety, actions | May ship in a game that is sold; the data may not be resold in any form, so no clip enters the repository (D-125). Quality varies: the capture loses the lower leg of some actors in fast swing, and a check refuses those frames. From it come a run at 3.7 m/s, its starts and its stops. A turn right about at a run (143_42, 3.9 m/s) and one at a walk (141_25, 2.1 m/s) were found by measuring 1,517 of its takes. |
| Brought from outside, through `bring` (chapter 17, not built) | Single actions: vaults, shoves, flinches, handling things | Generated clips are 2 to 10 s and do not agree with each other, so they are not a locomotion set. |
| A film of one person, through `mocap` (not built) | Acted moves | Film to body points by the system's own Vision framework, then a fit, then feet and root cleaned. A trial had 4 to 5 cm mean joint error standing and walking, filmed from a corner or the side with head and feet in the picture; from the front, and running, it was not good enough. No feet are seen, so they are made from contact. |
| Keyframed in Blender through Baku | Short structured clips, transitions, fixes | Reproducible from a recipe. Agents cannot judge weight; a person approves. |
| Mixamo | Action clips in a game | Allowed in a shipped game. **Not** stored in this repository. |
| LAFAN1, AMASS | — | Non-commercial. Not used, and neither are models trained on them. |

### Canned actions and action packs

- An **action pack** is a world-anchored bundle with enter, middle and exit clips: a vault, a
  cover entry, a door, a takedown.
- Leaving a canned action into locomotion is free: mark abort frames and let matching continue.
- Entering one is not: a character arrives on the wrong foot. A small entry system steers speed
  and phase along a spline to the entry frame.
- Traversal packs warp root motion to fit the geometry found.

### Paired and scrubbed action packs (D-136, D-138)

*Not built.*

- **A paired action pack** has two or three actor slots and one locator. The entry system brings
  each actor to its mark and the clips play in step from one tick. A script step or a player's
  action starts it. The locator is an actor (a takedown), found by a probe (a wall in reach, for a
  slam), or carried by a thing (a ladder, a ledge for a boost). One form covers takedown, boost,
  wall-slam, tackle and catch.
- If an actor cannot reach its mark within a tick limit the pack is refused and both stay in
  locomotion. Nothing is warped further than a stated distance.
- A slot may hold the player at an authority below 1 (chapter 14, section 6). "Pinned" is a paired
  pack whose player slot still listens to one input channel.
- **A scrubbed action pack** has a middle whose clip time is driven by an input channel, not by
  ticks: a button held, a stick turned, a button pressed again and again. That channel stays with
  the player; the others are taken. A script may clamp the range (a wheel that jams at half) and
  reads the place as a variable. Hand IK holds the prop's locators. It covers a key, a lever, a wheel.
- Both are simulation: the input is on the tape and the place is in the snapshot.

### Melee

Not built. Root-motion attacks; hit, cancel and hit-stop windows authored in ticks; attacks that arrive at
the target at a set frame (Santa Monica's "suck to target"); launch directions blended toward the
camera so the fight stays on screen; paired moves aligned to a shared locator.

### Ragdoll

Not built. Death falls straight into bbox3d. The hard part of a powered ragdoll that tracks the animated pose, as
Rockstar found, is getting back to animation, which needs get-up clips chosen by pose.

### Faces

The largest gap against the games it learns from, and no public source offers a shortcut. Not built. The
least that will do is visemes from audio and an authored blink and gaze track.

### The face rig (D-134)

*Not built.*

- **Form.** Morph targets on the head, about two dozen: eight poses (neutral, grief, dread, anger,
  exhaustion, shock, focus, relief), about twelve visemes, blinks, brows. Joints for the jaw and
  the eyes. A head should carry the targets from the start.
- **A `FaceTrack`** is an asset: weight curves over the ticks of one spoken line. It is cooked
  (chapter 14, section 3) from phoneme times kept beside the sound file, or from a capture take
  of 52 curves through one fixed mapping table. With neither, visemes are estimated from the
  sound's loudness in bands.
- **Where a take comes from.** The engine reads one plain table: time, 52 weights, head turn, eye turn.
  It does not know which app wrote it. The curves are those of Apple's ARKit.
- **Who drives it.** Presentation samples the track at the line's time, which comes from the
  snapshot. A sequence or a script may add a pose's weight on a curve. A face decides nothing, so
  it is presentation (D-102).
- **Eyes.** The gaze target is simulation: a script or the AI says "looks at this entity or
  place", and it is in the snapshot, as aim-target choice is. Saccades and the timing of blinks
  are presentation, seeded per character from the frame count.
- How it is drawn: chapter 13, section 4.

### Simulation or presentation?

**What gameplay reads is simulation: hashed, in the snapshot, on the tape.** Today that is the walker of `sim`: its place,
velocity, facing and ground. It *is* the Motion Model.

**The figure is worked out from it and read by nobody.** Selection, the
root's offset, the blend, the foot locks and the pose are a pure step once a tick, outside the world's hash. Why: a clip or a number of the figure can be
changed without breaking a tape, and a machine without clips still agrees about the world. It costs nothing in trust: the
figure has a hash chain of its own, which a replay holds tick for tick, and both processors gave the same one.

**It must move into the snapshot when gameplay reads it**: a hand's place, a hit window by a clip's frame, a vault whose
clip carries the player. `anim.Figure` is plain values and could be packed; that is not built. After a rewind the figure
must be led in again, or stepped from an earlier tick. Faces and secondary motion stay presentation.

## 2. AI (D-116)

Built are the ground under it, [`pkg/nav`](../../pkg/nav/README.md) and [`pkg/mind`](../../pkg/mind/README.md) (D-162), one hunter made of them, and the words
by which a game has people and hunters in its level, [`pkg/kit`](../../pkg/kit/README.md) (D-170). Skills, posts, the coordinator and the companion are design.

### Structure

- A character type is a prioritised list of **skills**. Each is a small state machine. They are
  tested from the top; the first valid one runs; the last is always valid.
- Skills push **behaviours** (move to, take cover, shoot from here) onto a stack. Behaviours own
  pathing and animation and report success or failure.
- No code names a character type. Types differ by skill list and tuning data.
- Replacing the skill layer with a controller is a debugging tool, and gives bots for free.

In Blood, a skill holds only the right to request behaviours and query perception; a behaviour
holds only the right to command its own character. The separation the sources credit for
stability becomes a type.

**As built**, a behaviour tree is the inside of one skill: a table over the skill's own actions, asked again from the top in every tick, so that a plan is dropped the moment something above it is
true. What one character remembers of it is sixteen numbers, and lies in the snapshot. The list of skills above it is still to be made.

### Perception

*Built: the cone with its one ray, suspicion, hearing and a memory of eight others. Not built: sharing what is known, and head or chest by the situation.*

- **Vision**: a cone wide near and narrow far; one ray, to the chest in stealth and the head in
  combat; a seen-timer that rises while visible. Naughty Dog cut a more complex version because
  players could not predict it.
- **Hearing**: logical sound events with radii and occlusion rays, apart from audible sound.
- **Knowledge**: perception creates a timestamped record shared with the group. Unseen, it stays
  at the last known place. Enemies do not cheat on position.
- **Suspicion** rises with how clearly somebody is sensed and falls slowly. A mood begins at a higher level than it
  ends at (alarmed at 1, no longer under 0.45), or it would flicker at the border.
- **What is over at once is not heard as steps are.** Steps have to go on for a while before they are taken for somebody. A thing that falls makes curious in one tick, and is gone and
  looked for; it alarms nobody by itself.
- **Counts, not time**: a hunter casts at most four rays a tick to see, to those who would be clearest, however many players there are.

### Space

- A navmesh baked from collision. *Built.* What moves is not in it: walkers are told to the steering as circles, and gone round as they come. Crates and what else stands about cut the mesh anew where they stand
  (`nav.Moment`, D-173), so a passage that they shut is known to be shut before anybody walks there.
- **The mesh never changes while a game runs**, so all worlds and threads read one. What opens and shuts is a door, a bit in the world's state.
- **It says where to go and moves nobody.** Its answer is a wish: a direction and a push, which a walker takes as it takes a stick. So a hunter has the player's
  legs, steps, slopes and falls, and none that the player has not.
- **How good its ways are is measured**, against the best on a 10 cm grid that physics fills: in the gym at most 1.06 times the best between places on the mesh, and up to
  1.76 times for 188 of 5,136 ways that begin or end on the ramp's very edge, where the mesh lets nobody stand (Apple M4, December 2026).
- **A way back is as long as the way there.** It sounds idle and is the sharpest test of a search: it found the faults in the one we took over.
- **Posts**: cover posts computed offline, open posts generated around the player.
- **Post selectors**: pure functions multiplying criteria in 0..1 over a table of posts. They are
  Blood, hot-swapped, and evaluated continuously. This is where utility scoring lives.
- Left open: exposure maps, search maps, flanking costs.

### Coordination

A coordinator hands out exclusive roles (shooter, flanker, investigator). Santa Monica's
aggression tokens are the same idea with costs: a fixed pool, each enemy type costing a different
number, on-screen and targeted enemies preferred.

### The companion

The cheapest lessons in the sources, taken as rules from the first day:

- Invisible to enemies while the player is in stealth.
- Follows by rating positions around the player every tick.
- Never teleports where it can be seen.
- Shoots by permission; her shots matter when the player will see them or needs them.
- Calls out only what the player can see.
- "A reliable teammate, not a realistic teammate."
- An escorted character is the same companion with a speed cap, moved between marks by a script's
  `Arrived` waits.

### Budgets

Work is gathered on earlier ticks and evaluated cheaply now: a fixed number of path finds, cover
rays and post paths per tick, round-robin. Counts, never time.

## 3. Camera

- An over-the-shoulder rig on critically damped springs, with a sphere-cast boom that pulls in fast and eases out slowly.
- An aim mode: offset, field of view, sensitivity, friction-only aim assist.
- A **priority blend stack of rigs**. A cut is a blend of zero length, raised as an event.
- Cinematic cameras go through the same collision queries. Santa Monica's stated regret was starting camera collision too late.
- Rotation is presentation and latched late. Aim-target selection changes where shots go, so it is simulation.
- A two-shot rig (frames two named entities) and a wide rig (for a sprint) are two more definitions
  on the same stack.

**Built** ([`pkg/camera`](../../pkg/camera/README.md)): the first rig, and the picture between two cameras by who
has control. Two promises are held by tests: the eye is out of every wall, and no look moves it by more than the turn, the
walk and a quarter of a metre. The second needs the rig to feel for walls before they are met, by distance; and the limit comes
last, after every spring. One cut is left, for a thing that comes between with no way round, and it is said. Very near, the
followed one is drawn thinner instead of being hidden.

### Shake (D-140)

*Not built, but for a camera that somebody holds.*

- **The simulation raises `Shake` events** on a tick, with a kind, a strength and a place: a
  script's action, a shot, an impact over a threshold. They are in the snapshot.
- **Presentation makes the motion.** The last stage of the camera stack adds an offset and a roll
  from seeded noise, scaled by distance to the place, dying away over frames. Handheld sway is not
  noise: it is built, of recordings and of the walker's own steps (D-175, [`pkg/grip`](../../pkg/grip/README.md)).
- It never feeds back. The aim point, and what the on-screen service reports, come from the
  unshaken camera. Motion vectors take the shaken one.
- Recoil is a shake event and a kick on the aim. The kick is simulation: it moves the next shot.

## 4. Cinematics

Built: a scene that takes the picture and the figures from the player and gives them back with no cut, which whoever skips it leaves with the same world (D-156); a camera in it that somebody holds (D-175); and a way to a film
studio and back (D-176). Not built: acted clips on a common mark, and what this section says of Baku.

- A **sequence** is tracks of clips per actor, camera, sound, events and visibility, all relative
  to a locator. Authored in Blender through Baku.
- A script step plays it: reserve the actors, move each to its mark through the entry system,
  play, hand each pose back to locomotion.
- Side effects come from sequence events, never from playback, so skipping a cinematic leaves the
  world exactly as watching it does.

## 5. Sound (D-117, D-157)

Built: the mixer, the judge behind `listen` and the way to a Mac's loudspeaker ([`pkg/sound`](../../pkg/sound/README.md), chapter 16, section 5). They stand on code of our own, ported from Bones, and not on Blood's
`audio` package as the text below still plans. Built too: `listen` as a command, steps, gates and lamps that are heard, rooms that ring, walls that muffle, a game's own sounds from files, and what somebody in the game hears, apart from it. Not built: barks, music's states, streaming.

- **Two layers.** Logical sound events are simulation: they are what AI hears. Audible sound is
  presentation. Keeping them apart is why sound designers at Naughty Dog could change audio without changing AI.
- **Mixer**, in Blood, on a real-time callback that takes no locks and allocates nothing: a voice
  pool, streaming decode, 3D panning, buses with volume and low-pass, one reverb send. Blood's
  `audio` package supplies resampling, filters, convolution and the reverb.
- **Occlusion**: two physics rays per audible voice, cast by the simulation in `logical-sound`
  and carried in the snapshot; the mixer only turns the factor into a low-pass (D-143, below).
  The mixer never asks the physics world.
- **Barks**: AI events looked up against a small table of facts, with cooldowns per speaker and overall.
- **Music**: a few states with crossfades.
- **`listen`** uses the `audio` package's loudness and true-peak measurement, so an agent can check
  levels, gaps and clipping. It cannot check whether it sounds right, and says so.

### Occlusion, weather and music (D-143)

*Built otherwise, and only in part: one ray from the ears to each voice when it is heard, outside the tick, and one loss for every wall. The rest is not built.*

- **Occlusion is cast by the simulation.** In the `logical-sound` phase, two rays per audible
  voice from the listener, a fixed count per tick. Each surface a ray crosses adds its material's
  `sound_loss`, a sidecar value: glass passes more than oak. The factor rides the snapshot; the
  mixer turns it into a low-pass cutoff and a gain, eased over a few frames. A door that shuts
  muffles what is behind it on that tick, and the tape replays it.
- **Weather heard indoors is emitters at openings.** A bed of rain has no place to occlude. Each
  door and window that lets the storm in holds an emitter; a shut door blocks its rays.
- **Music.** A state is a set of stems, each with a gain. `Music(state, n)` crossfades over n
  ticks; n of 0 is a hard drop. One state sounds while one fades. Stems stream.
- **Files.** Blood 0.0.24 lists `flac` (early) and no Ogg decoder. Streams are FLAC, short sounds
  PCM. A radio or megaphone voice is filtered at cook with `audio`, not at run time.
- **A spoken line** raises `SoundDone` when it ends (chapter 12, section 5) and may carry a `FaceTrack`.

There is no middleware and so no authoring tool. Sound events and mixes are Blood definitions and
commands. That is the gap to watch.

## 6. Player mechanics

A capsule mover from bbox3d is built. Designed and not built: ledges and cover edges baked from collision and confirmed by
probes at run time; vault and climb-up as action packs; low and high cover; aim, fire, reload; an
interaction prompt that sorts candidates by angle and distance; one stealth takedown;
and, for melee, a three-hit chain, a dodge, hit stop, a lock-on.

Everything here is simulation. Input is on the tape, windows are in ticks.

**The mover.** bbox3d's mover walks a triangle mesh. By itself, steps of 12 cm are climbed because the capsule is round,
not by a step-up rule. A walker that stands on a 7° slope creeps down it, 0.66 m in 10,000
ticks. Unless it is put onto its ground each tick it stands anywhere from 5 mm inside the ground
to 5 cm above it. `phys` mends these: there is a step-up rule and a slope rule, it is
put onto its ground, and a crate resting on it no longer presses it through the floor. The numbers are the game's (`phys.Gait`).

### Water, moving ground, damage and things in the hand (D-128, D-133, D-135, D-137)

*Depth states and moving ground are built. Damage, carrying and breakables are not.*

- **Depth states.** From the depth of chapter 12, section 8. Their names, heights and what is left of the
  speed in each are the game's, up to six (`api.World.set_depth`); one is entered at one height and left at a lower, so it
  does not flicker. The state removes the wading layer's cost in matching (section 1), scales the Motion
  Model's top speed, and picks the radius of footstep logical sounds from a table by state and
  gait: a slow wade is small, a sprint through water is wide.
- **Moving ground.** The mover holds `ground: Option<Body>`, found by its ground ray. Each tick
  it is first moved as its ground moved (shift and turn), then advanced as before. Stepping off
  keeps the ground's velocity. A rig may anchor to the ground's locator so it does not lag a lift.
  Four things are needed, all of them: bbox3d steps before the walker
  moves; the walker is put onto its ground each tick; it is carried by its ground body; its
  velocity is counted from its ground. With all four a standing walker's feet stay within
  0.001 mm of a lift's floor over a 45 s ride and it does not slide. Without them: 20 mm inside the floor to 98 mm above it, and 1.1 m of sliding. bbox3d's mover
  does none of the four by itself. A platform that turns carries too. Only a
  kinematic body carries: a walker on a loose box is not carried.
- **Damage.** A `Health` part; `Damaged` (source, amount, kind) and `Staggered` events, immediate
  (chapter 12, section 3). A stagger is a state with a length in ticks. A dodge pack has a window
  in ticks in which `Damaged` is dropped. Bullets and thrown things need these parts as melee does.
- **Carry and throw.** A `Carryable` part. Picking up attaches it (the attach phase). A throw
  makes a dynamic body at the hand with a velocity from the aim. The arc shown before the throw is
  the same path by formula, cut by rays, sent in the snapshot. A contact over a threshold raises a
  logical sound with a radius by material and `Damaged` on a character it hit. The body goes back
  to its pool when it sleeps. Bodies made with a velocity, removed on the tick after they
  sleep, their places used again, give the same bits on three chips, also across a rewind.
  Making a box makes its hull anew each time (2,176 allocations for 188 throws); a ball or a
  capsule costs none.
- **Breakables.** A `Breakable` part has two states. Breaking swaps the mesh and the collision and
  raises a logical sound and an event for particles. No fracture is simulated.

## 7. What a person must do

The sources are plain that half of AI and most of animation tuning came from watching people
play. Agents can build, measure and regress. Weight, timing, fear and fun are judged by a person
with the game in their hands.

## 8. Sources

- Mach and Zhuravlov, "Motion Matching in The Last of Us Part II", GDC 2021; Clavet, "Motion Matching and The Road to Next-Gen Animation", GDC 2016.
- Botta, "Infected AI in The Last of Us"; McIntosh, "Human Enemy AI in The Last of Us"; Dyckhoff, "Ellie: Buddy AI in The Last of Us", all in *Game AI Pro 2*.
- Collinsworth and Mach, "Bringing Allies to Life in The Last of Us Part II", GDC 2021.
- Sheth, "Evolving Combat in 'God of War' for a New Perspective", GDC 2019.
- Santa Monica Studio, "The No-Cut Camera", *Worlds Collide* podcast.
- Naughty Dog's abstracts of its GDC talks of 2014 and 2017.
