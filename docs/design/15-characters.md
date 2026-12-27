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

- **The game's pace leads, and the data must bend to it.** The room's walker is at 2.6 m/s after 0.15 s and stands after
  0.20 s; people take three times as long. So a clip is played up to 1.2 times as quick and its strides up to 1.25 times as long,
  and the root may be 30 cm from the capsule, not 15. Between a wall and the capsule there is less room, and it is told.
- **Heel and ball touch apart**: held by the heel, then the ball, flat when both are down.
- **A foot that must be let go is lifted and set down**, never drawn over the ground. That alone took an about-turn from 94 cm/s of
  mean slide to 0.3.
- **One who stands is asked to be still.** Asked for the pose it has, it can go on stepping for ever. After a quarter of a second it
  puts its feet together, one after the other.
- **The ground is looked for ahead by distance, less the slope it stands on**; else every slope is taken for a step.
- **Which clips may be chosen counts for more than the weights.** A style called "rushed" gave every start a crouching lunge; with
  it gone the start was good with no number changed. Runs have a tag of their own, for one who runs or did a moment ago.
- **One who is sent back needs a clip of that, played out.** Two real takes were found (CMU 143_42 and 141_25). Among the everyday
  clips the matcher took them for steady walking too, and in a turn it left them half way. So they have tags of their own, the
  room names those for one who is sent back, and the engine plays the clip to its end and widens its turn to end where the figure
  was sent. The capsule is round and at full speed in 0.23 s, which is about 2 g at a walk and 4.6 g at a run: nobody does that.
  So the root may lag, by 0.7 m at a walk and 1 m at a run, for half a second.

| Measured in the room, M3 | Stick to first movement of the hips | To the speed, nine tenths | To standing: time, way | Foot slide, mean |
|---|---|---|---|---|
| Walk, 2.6 m/s | 0.03 s | 0.23 s | 0.47 s, 0.32 m | 0.2 cm/s |
| Run, 5.2 m/s | 0.03 s | 0.20 s | 0.38 s, 0.66 m | 0.6 cm/s |
| Turn of 90°, walk; run | | faces it in 0.37 s; 0.40 s | | 0.2; 1.6 cm/s |
| Turn of 180°, walk; run | | faces it in 0.50 s; 0.52 s (before its own clips: 0.43; 0.72) | | 0.4; 1.3 cm/s (before: 0.3; 3.8) |

The turn of 180° begun at eight moments of the stride, on the M3: with only everyday clips to choose from
("before"), and with its own clips ("now"). Mean, and the worst of the eight, over the second after the
stick; 60 ticks to a second:

| | Hips within 30° of the new way | Longest time with no foot down | Both feet more than 25 cm behind the hips | Root from the capsule, most | Foot slide |
|---|---|---|---|---|---|
| Walk, before | 0.50 s, 0.68 | 13.6 ticks, 19 | 5.4 ticks, 8 | 30 cm | 0.6 cm/s, 1.5 |
| Walk, now | 0.41 s, 0.45 | 6.5 ticks, 10 | none | 73 cm | 0.4 cm/s, 0.5 |
| Run, before | 0.56 s, 0.75 | 18.9 ticks, 23 | 7.4 ticks, 13 | 30 cm | 2.2 cm/s, 4.2 |
| Run, now | 0.43 s, 0.47 | 14.5 ticks, 17 | 5.4 ticks, 6 | 100 cm | 2.5 cm/s, 4.6 |

The slide is of the places that carry a foot, in ticks where they carry it. The figure costs about 30 µs a tick (1,500 ticks, load
8), against the 0.8 and 0.6 ms of chapter 10 for all characters.

| Motion | From | How it looks (judged by an agent on sheets of 8 to 12 frames; no person has watched it with care) |
|---|---|---|
| Stand, walk back, walk aside | real clips (100STYLE, CMU) | good; aside the steps are wide |
| Walk at 2.6 m/s | a real clip of a jog, since that is the pace of a jog | a jog and not a walk |
| Run, its start and its stop | real clips (CMU) | good; the first step dips deep, the forearms are level |
| Start and stop of a walk | matched out of turning and walking clips | good |
| Turn of 90° | the same, and the feet by procedure | good |
| Turn of 180° | real clips of a plant and turn (CMU), one for a walk, one for a run | at a walk good: it brakes over the front foot, comes round upright, pushes off; for about a sixth of a second in the middle its feet skim the ground. At a run it plants and brakes well, then both feet are off the ground for a quarter of a second as it comes round: better, **not yet good** |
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

Not built.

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

### Perception

- **Vision**: a cone wide near and narrow far; one ray, to the chest in stealth and the head in
  combat; a seen-timer that rises while visible. Naughty Dog cut a more complex version because
  players could not predict it.
- **Hearing**: logical sound events with radii and occlusion rays, apart from audible sound.
- **Knowledge**: perception creates a timestamped record shared with the group. Unseen, it stays
  at the last known place. Enemies do not cheat on position.

### Space

- A navmesh baked from collision, with a local grid for dynamic blockers.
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

*Not built.*

- **The simulation raises `Shake` events** on a tick, with a kind, a strength and a place: a
  script's action, a shot, an impact over a threshold. They are in the snapshot.
- **Presentation makes the motion.** The last stage of the camera stack adds an offset and a roll
  from seeded noise, scaled by distance to the place, dying away over frames. Handheld sway is the
  same stage at a low steady level set per rig.
- It never feeds back. The aim point, and what the on-screen service reports, come from the
  unshaken camera. Motion vectors take the shaken one.
- Recoil is a shake event and a kick on the aim. The kick is simulation: it moves the next shot.

## 4. Cinematics

Not built.

- A **sequence** is tracks of clips per actor, camera, sound, events and visibility, all relative
  to a locator. Authored in Blender through Baku.
- A script step plays it: reserve the actors, move each to its mark through the entry system,
  play, hand each pose back to locomotion.
- Side effects come from sequence events, never from playback, so skipping a cinematic leaves the
  world exactly as watching it does.

## 5. Sound (D-117)

Not built.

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

*Not built.*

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
