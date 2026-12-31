# walk

TEST BOX: a grey room to walk about in. What is general of it, the loop that plays it, the figure, the frame and the sounds, is the package
[`stage`](../stage/README.md); here are the room, its lamps, its words and the program. The engine's packages are joined here: `host` (window, gamepad), `sim` and `phys` (the world), `play` (the game half as a hot
image), `camera`, `anim` (the figure) and `gfx`. The room, the figure, its clips and every number are test content; none of it is engine.

```sh
pkg/walk/tools/clips.sh                         # once: makes the figure's clips from open motion data (about 30 MB fetched if it is not here)
pkg/walk/tools/walk.sh                          # builds, OPENS A WINDOW and plays; Escape opens the menu, which can end it. --quiet: no sound
pkg/walk/tools/walk.sh --listen FILE.tape       # what a tape sounds like, with no device: a WAV, a picture and what is wrong with it
pkg/walk/tools/walk.sh --replay --shots 300     # plays your last session again with no window, holds every tick, draws tick 300
pkg/walk/tools/walk.sh --with FILE.glb          # with a model somebody brings, in the light before you: walk round it, push it
pkg/walk/tools/try.sh                           # all that can be shown with no window: tours, tapes, an edit while it runs
pkg/walk/tools/scene.sh                         # the grey scene with no window: both hand-overs, skips, hashes; --plants for its faults
pkg/walk/tools/walk.sh --pace FILE.tape         # no window: a tape's frames at sixty a second, what each part took, how many came late
pkg/walk/tools/film.sh                          # twenty seconds from the player's camera: out/film.mp4
pkg/walk/tools/page.sh                          # the room as a page for a browser: out/page, proved with no window; --look serves it here
blood test pkg/walk                             # and python3 pkg/walk/tools/plant.py for the planted faults
```

| | Gamepad | Keyboard and mouse |
|---|---|---|
| Walk | left stick | W A S D |
| Look | right stick | mouse, or the arrows |
| Run | right trigger, or a click of the left stick until it is let go | Shift |
| Keep facing where the camera looks: step back and aside, slowly | left trigger | Q |
| Jump | the lower button (A, cross) | Space |
| End a scene that runs | the right button (B, circle) | Enter |
| The torch, on and off | a click of the right stick | F |
| The figure or the bare capsule | the upper button (Y, triangle) | C |
| Let the mouse go, take it again | | Tab |
| The pause menu | the menu button | Escape |
| In it: up, down, take, go back | the cross or the left stick, the lower button, the right button | arrows or W S, Enter or Space, Escape |
| End | *Leave* in the menu | the same, or close the window |

**Change how it walks while it runs.** Edit a number at the top of `game/src/game.blood` and save. The terminal says when the new
code runs, or why it was not taken; the old code goes on until then, and you stay where you are. `src/` is the host: a change there
needs a new start.

**Change how the figure moves while it runs**, in the same way, in `game/src/figure.blood`: any number of `anim.Tuning` by its name.

## The light

TEST BOX: all of it is there to judge light by (`src/lamps.blood`). It is night and the hall has no roof. A warm lamp hangs beside the
pillar and a cool one over the stairs, a low one grazes the floor behind the crates, one hangs over the pool, and one in the closet,
whose light comes out when the gate goes up. The low room has no lamp: it is there to be dark, and for the torch. Every lamp has a
shadow, so none shines through a wall, and an even fill keeps the dark from being black.

Where a shoe meets the floor a lamp and the torch are darkened by what stands close (`TOUCH`), a hung lamp's shadow is sharp at the foot
and softer further off (`GLASS`), and corners get less of the fill. Each of the three is one number in `lamps.blood`.

The torch is held before the chest and lights what the middle of the picture shows, but no further round than an arm goes. It is no
part of the world: the tape has the button, so a replay shows it as it was, and no hash moves.

The window is drawn by the deferred frame of [`gfx`](../gfx/README.md) (`Frames`), which wants a chip with Metal, or a browser. Where it cannot be
had, or stops, the terminal says why and the small renderer goes on in the same window from the same tick. `--frame small` asks for that one.
It has none of these lamps; the tools whose pictures are held byte by byte use it.

`pkg/stage/src/lit.blood` makes the frame out of a `Run` and changes nothing in it: `Stage.new` makes every mesh, picture and material once,
`Stage.frame` says where each thing is and where it was in the picture before. A jump of the eye is a cut, and then nothing is kept of the
pictures before. `tapes/look/light.pad` goes past every lamp, and into the low room with the torch.

## A model somebody brings

`--with FILE.glb` puts it to the left of the pillar, under the warm lamp, loose; as often as wanted, up to five. One that has clips stands there for good and plays the first. One larger than there is room for stands in the empty half of the hall, for good.
`--with LIST.txt` has a line for each thing (`barrel.glb at=-2,0,1.5 turned=0.4 loose`), with the files beside the list. The terminal says of each what one bumps into and why, what it weighs, and what of the file is not shown.
All of it is [`props`](../props/README.md); `brought.blood` of [`stage`](../stage/README.md) is the room's part.

The bytes of every model are in the room's mark, so a tape plays again only with the same models: give `--replay` the same words. If they differ it says which are missing. The room as it is has none, and
its tapes are what they were. The small renderer shows a box in place of a model.

## The scene

TEST BOX. Step on the yellow mark: the picture and the figure are taken from you, the figure walks to a plate on the wall, a gate goes up
and stays up, the figure steps back to look at it, and you have everything again, with no cut and no load. It is one table in
`game/src/gate.blood` (package `script`), and who has the picture and the figure is package `scene`. Edit it and save, also while it runs.

You may end it at any moment. Then the ticks that are left of it are made at once and shown to nobody, until the figure is yours again, and
the next picture is your own camera's: the one cut there is, and it was asked for. So whoever skips has the world of whoever watches,
because it is the same ticks that made it. `tools/scene.sh` holds that hash by hash: it plays the tape of one who skipped with the button
taken out (`skip=no`), and from the tick on at which the scene has given everything back no tick differs. In between three things do: the
wish to skip, how much of the picture the scene has, and the buttons of the tick before.

How smooth the hand-overs are is measured from what is shown (`pkg/stage/src/handover.blood`): by how much a step from one tick to the next differs from
the step before it. The bound was written down first; `scene.sh` holds it from five starts, standing, walking and running, with the
sticks held over both. A session recorded before the room had its gate answers "another room" and is not played.

## The words

TEST BOX (`src/words.blood`, packages `text` and `gfx`). Before the shut gate a prompt says how it opens; while the scene has the picture another says for
five seconds how it is skipped, and one line stands on the scene's own ticks. A prompt names the button of the device that was used last. The program does not
know who made a pad, so it says `B / Circle`. What is to be read is worked out from the `Run` after each tick and nothing that decides the world reads it, so
a replay shows it on the same ticks.

**The menu stops the room.** While it is open no tick is made, the look does not turn and nothing goes on the tape: a session with a pause in it plays again as
one without. Whatever button was down when the menu closed is heard by the room only after it has been let go, or Enter would end the scene behind the menu.

```sh
pkg/walk/tools/walk.sh --script pkg/walk/tapes/scene/walk.pad --name words --from 1.6,8.4,-1.5708 --shots 200 --size 2560x1664 --device keys   # and --menu 0
```

## What is heard

TEST BOX, and **nobody has listened to it**: every sound is a stand-in made in code (`pkg/stage/src/made.blood`), from a seed, and what is said of them here is numbers.

| Sound | When |
|---|---|
| A step | The figure puts a foot down (`anim.Figure.down`) that was up for five ticks or more. The faster the walker goes the louder: 0.42 at a walk, 1.25 at a run. Four kinds of ground, four sounds of each: stone; wood, on a crate; metal, on the moving floor; water, in the pool. The capsule has no feet and makes none |
| A landing | The world says that the walker came down faster than 1.5 m/s |
| The gate | It moves: louder and higher the faster it goes |
| A hum | At each lamp that asks for one; here all five do |

This room asks for all of it. A game has none of it until its level and its light say so.

`pkg/stage/src/heard.blood` looks at the `Run` after each tick and changes a `sound.Mixer`; it is given the run to read and cannot write to it, so a tape has the same hashes heard or not.
The ears are on the walker's head and turned as the camera is; while a scene has the picture they go with it. A ray from them to each sound finds a wall between. The low room and
the closet ring, the hall has no roof and hardly does. A pause fades all of it out in a quarter of a second and holds it. What the player skips of a scene is not heard.

The loudspeaker is fed by a thread of its own. Without one, or if it does not open, the terminal says so once and the room is silent. `sound=zeros` opens it and gives it zeros
whatever is played, and says at the end how many frames came too late: `out/walk .. live=FILE.pad sound=zeros` tries all of it on a machine that must not make a noise.

`walk.sh --listen` gives `out/N.wav`, `out/N.wav.png` (the wave, and below it which pitches when) and `out/N.listen.json`, a receipt as [chapter 11](../../docs/design/11-agent-interface.md)
has it: loudness, true peak, clicks, clipped tops, silences, and every sound that began with its tick, its place and how loud it was at the ears. One that is under -60 dB is named as
not heard. **Not here:** crates that fall or are pushed make no sound, nor does the moving floor.

## The figure

The world has a capsule: it has the place, the speed, the facing and the ground, and it is all that the game reads and all that is
hashed. The figure follows it (`pkg/stage/src/moving.blood`, package `anim`) and nothing reads it back, so the same tape gives the same
world with the figure, without it (`--body capsule`), and without clips. It has a hash of its own a tick, the third word of a line
of the log, and a replay holds that too.

Its clips are in `clips.txt` and `runs.txt`, with where each is from, and in [`tools/motion/SOURCES.md`](../../tools/motion/SOURCES.md). None is in Git, nor anything made of them: `clips.sh` makes
`out/clips.anim`. Without it the capsule is drawn, and the terminal says so. One who is sent back where
they came from turns by a clip of their own, one for a walk and one for a run (tags 4 and 8). **Credit, wherever a picture is shown:** the 100STYLE
dataset by Ian Mason (CC BY 4.0); and mocap.cs.cmu.edu, whose database was created with funding from NSF EIA-0196217.

To look at a motion, and to measure it:

```sh
pkg/walk/tools/walk.sh --script pkg/walk/tapes/look/turn90.pad --name t --from -9,2.2,1.5708 --view front --sheet 112:6:12
python3 pkg/walk/tools/measure.py pkg/walk/out/t.fig      # foot slide, stick to movement, stops, turns
```

A sheet is taken from a fixed side of the world: `side` for one who faces along z, `front` for one who faces along x, `play` from
the player's camera. What each motion is made of and how it looks is in [chapter 15 of the design](../../docs/design/15-characters.md).

## How a picture is made

`pkg/stage/src/hand.blood`, `Hand.frame`, once a refresh of the display. There is one such loop: `program/src/main.blood` takes edits of the game before a
tick of it, and the app of `app/` does not, nor does the page of `app/page`.

1. The pad, the keys and the mouse are read. The look turns by them at once, and this very picture shows it.
2. The ticks that are due are made, 60 a second. One record a tick goes on the tape (`pkg/stage/src/hands.blood`): the stick after its dead
   zone and curve, the triggers, the buttons and where the camera looks, all rounded once. The world is given what is read back
   from the tape, so there is nothing it got that the tape does not hold.
3. Everything is drawn between the last two ticks. The camera asks the real physics how far a ball gets. `Hand.frame_lit` answers a
   frame for the deferred path and `Hand.frame` a scene for the small one; the ticks and the camera are the same.

The walker is therefore seen up to a tick late, and the look is not. Neither the camera nor the picture's rate reaches the world, nor do the words and the sounds.

## What is written

By the room as it is built here, `walk.sh`; the finished app and the page keep nothing of a play ([D-194](../../docs/decisions.md)). `out/session.tape` and `out/session.log`, every 30 seconds and at the end. The log has the mark of the room it was made in (a hash
of the world as it is built, before anybody has moved in it), the image the game half began on, a line
`swap TICK ID` for each edit that was taken, and the hash of both halves after every tick. The images are kept in `out/kept` by the
id of their sources, so a session with edits in it plays again too. On a machine without those images the sources as they are now
play the tape, and the program says so.

A session of another room cannot play here. `--replay` says "this session was made in another room" before the first tick, plays
nothing, and ends with 3. A change of the room changes its mark, and so does a change of how the engine keeps its state. A log
without a mark, from an older version, is played, and the program says that it may have been made in another room.

A tour (`tapes/*.pad`) is what a pad does, as text: see `host.PadScript`.

## Grants

`Scheduler`: `phys`. `Fs`: the tape, the log, the pictures, the game's sources. `Process`: the compiler, and the rehearsal, which is
this program again. `Scheduler` also: the thread that feeds the loudspeaker. `Clock`: the pace of a run by hand; a script and a tape read it only to say how long a build took. `Stdio`: what
it says. `Env`: `gfx` finding its chip. `level.blood`, `lamps.blood`, and `run.blood`, `hands.blood`, `draw.blood` and `lit.blood` of `stage` need none of them.
