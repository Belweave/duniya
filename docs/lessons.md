# Lessons

Mistakes we made, so that you need not. One line each, for whoever writes Blood, an engine, or checks for one. The numbers were taken in December 2026 with Blood 0.0.24 to 0.0.26.

## Blood

- **An unused field can change every replay.** A motor gained three keys even when nobody asked for a timed clutch or pedal memory. Compare the saved bytes of an old game as well as the motion.

- Metal can move its source archive when saving it elsewhere. Collect from a writable copy and verify the bundle signature again after the first launch.
- A pad can report a successful start and disconnect before its first player is made. Check the stop and reset callbacks and catch a system exception at the message itself.
- **Build and test before you say it works.** A clean `blood check` is not a build. On Blood 0.0.26 it passed four programs that `blood build` refused: a `main` that asks for more than its package may, in a package that others use, and a C symbol that `package.blood` does not name.
- **Read the counts of `blood test`, not its exit code.** It ended with 0 and said `executed=0 refused=362`, because no C compiler was on the path. A run with refused or skipped tests is a failure.
- **Two `blood` commands at once in one checkout can make tests come out as refused.** Run them one after another, or give each a checkout of its own.
- **Blood takes every `.blood` file under a package's folder as its source.** Copies left in an `out/` folder gave `duplicate_definition`. Scratch goes outside the checkout, or into a folder with its own `package.blood`.
- **A member of a workspace must be a real folder inside the checkout.** A path upward and a symbolic link are both refused.
- **A missing `allow_ffi` shows up in the wrong package.** A package that names `Dep { name: "api" }` without `allow_ffi: true` checks clean, and the tests of `api` are refused instead ([blood#2623](https://github.com/anomalyco/blood/issues/2623)).
- **A `@c_symbol` and a provided layer's call do not go in one test.** A test that reads the address of a C symbol in place, and also calls through a layer, was refused by the back end: `multiple definition of local value named 'cfa_0'` ([blood#8580](https://github.com/anomalyco/blood/issues/8580)). Mended in Blood 0.0.26; before it, read the address in a function of its own.
- **A derive on a function sees its signature and its doc comment, never its body.**
- **What a deriver is handed can depend on what the folder built before.** The `needs` row of one function came in two orders from one commit ([blood#8538](https://github.com/anomalyco/blood/issues/8538)). Sort what you write out for a reader. Do not say "it differs by machine" until a fresh folder on the same machine has been tried.
- **To move a linear value out of a field, use `std.mem.replace`.** `move r.step` is refused, and the first message does not say so.
- **A closure given to a world query may not capture a field of the struct that holds the world.** Take the field out with `std.mem.take` first and put it back after.
- **Native Blood has no fibers.** The deterministic task runtime suspends only in the test machine. In a built program a fork runs in place.
- **Closures handed on in a loop of `main` can be refused as `UseUninit`**, in a place that has nothing to do with the last change ([blood#3750](https://github.com/anomalyco/blood/issues/3750)). Put the call with its closures into a function of its own.
- **`f(clock())` asks the clock before `f` waits.** A build that took 1.7 s was reported as 2 ms. Hand the clock over, and ask it when the work is done.
- **"First-party" does not mean pure Blood.** Blood's `ui` package carries C and Objective-C. Read what a package links.
- **A newer compiler can close a gap that an older library leaned on.** Before you call it a compiler's fault, try the smallest form on both versions.
- **A new default Blood can stop finished programs that build with an older one.** Blood 0.0.26 as the machine's default refused every package that pins 0.0.25, so games made the week before would not start. A program that starts `blood` names the version it was made with in `BLOOD_TOOLCHAIN`, unless somebody has set it already.
- **`for i in 0..x.len()` counts once.** A list that gets shorter inside such a loop still gets all its rounds, and `x.len() - 1 - i` is then below nothing, which stops the program. The Pump House broke off so, in the tick somebody was caught. Walk from the end with a number of your own.
- **A check that draws nothing does not see what a picture breaks.** That tick had been played over and over by `step`, which lays out no screen.

## Hot swap

- **Never unload an image.** Text over 23 bytes that an image wrote lives inside it, also after `.clone()`. The next tick after unloading crashed. Another time one variable quietly took another's value ([blood#8481](https://github.com/anomalyco/blood/issues/8481)).
- **Count the rows after you carry a table over.** A struct-of-arrays table that is read back as text with one new column has no rows, and raises no error.
- **Build the game's code from a folder of its own.** The same edit built in 0.34 s alone and in 1.9 s as a member of the large workspace (MacBook Air M3).
- **Two programs that assemble a game in one scratch folder break each other.** Give each its own.

- **What runs and what is seen are two images.** After a rewind over a swap the old image computes the tick, and its light was drawn with it, under a receipt that said ok. Name the image behind every picture, and say of each part of a swap whether it was taken.

## The same bits everywhere

- **Of two numbers that are equal on paper, which is the smaller hangs on the last digit of a sine.** A reader named the one frame here and the next one there. Let numbers that differ by a thousand-millionth be one, and take the first.
- **A NaN has different bits on x86-64 and arm64**, `ffc00000` and `7fc00000`. Two machines that agree on every number still disagree on a hash that holds one.
- **bbox3d and `std` do not agree on `sin` and `atan2`.** Each is the same on every chip, and they differ from each other. Use one, from one module.
- **bbox3d stays on one thread under 256 awake bodies.** A test of its thread pool with a small world tests nothing unless you call `set_work_sizes(WorkSizes.LEAST)`.
- **Time a step at the pace of a game.** Ticks one after the other keep threads awake that in a game have gone to sleep. And look at the 99th beside other work: a thread that is put aside holds up all the others.
- **A state's hash can differ where the world does not.** bbox3d's snapshot holds its own count `sat_cache_hits`, and a world that was loaded counts otherwise with boxes or hulls on uneven triangles. Compare where bodies are before you look for a fault of physics.
- **Text from a script is not text from a tape.** The direction of a look is rounded on its way to the tape, so the same tick drawn from each differs in its picture while every hash agrees. Compare pictures of two replays.

- **A hash that folds two numbers with an exclusive or gives nought for two that are the same.** One crate over the border of two tiles was the same number to both, and what hung on it was taken for unchanged. Stir the first before the second comes in.
- **A move that is cut short is another move.** One that eases into its last mark lands sooner when its end comes sooner, and was up to 0.6 m off. Say how long it is made for, apart from how much of it is seen.
- **A number of a box is no part of a state that is hashed.** A test kept one in its game's half, and had another hash in every run.

## Checks

- **Hold a number to its field.** In the health recipe `# says 1` matched the version `0.1.0` even when the player had died three times. Use `game-state deaths --equals 3` to check the count itself.

- **"It is seen" needs an amount.** A look said that the player was partly hidden and 0.0% of the picture, and the check on the first half passed: the camera stood where the player had been.
- **A check that has never failed is a guess.** Plant a fault, see it caught, take it out.
- **A planted fault can be caught by the wrong rule.** One went red because the shortened `PATH` had lost `grep`. Read why a check went red before you count it as proof.
- **A test that clears a memory before it compares cannot see what the memory gets wrong.** Shapes' numbers were remembered, and the test asked for them anew by clearing them, in every round: the one entry that could be wrong was gone each time. Put it aside and put it back.
- **A planted fault must be as large as the thing it is planted in.** A hole that was found in every road was missed in a river four times as wide: no ray fell there. The fault grows with the width now, and so does the number of rays.
- **A table of planted faults must build the program it judges.** One used a program that was an hour old and lacked the rule under test, so a sound check looked blind.
- **A runner of planted faults that is killed leaves its fault in the tree.** Read `git status` after it. Never `git add -A` while one runs.
- **A line of code that is there twice is a fault that can no longer be planted.** Run a package's planted faults again after you change the package.
- **Ask the truth of somebody else.** Whether there is a way was asked of physics on a lattice and not of the mesh that was on trial. It found doorways that the mesh had shut by where its voxels fell.
- **A word that never says anything looks like one with nothing to say.** `kit.stands_on` was always empty, because bodies are numbered from 1; it stood in a test that only called it.
- **To prove that something is absent, first find it where it is present.** We searched a program for a word that was never in any program, so the rule could not fail.
- **A check that leans on a tool that one machine lacks is a check that machine does not make.** Say `NOT CHECKED`, never pass in silence.
- **A benchmark is not a gate.** One line about time held up 6,310 sound lines on a busy Mac.
- **A limit that ends a hang must be far above what a busy machine takes.** 20 s was too short for a session of 18 s.
- **A script that waits for "tick 180" hangs when a busy machine prints 181.** Wait for that tick or a later one.
- **A check must prove that its subject happened.** The first test of skipping a scene passed, though the scene never began.
- **A walk that loads rooms proves nothing unless it says which came and which went.** One test's player had never left the first two.
- **Two builds of a game that share a scratch folder mix their sources.** The wrong image is then kept under a right id, and a planted fault "survived" by that.
- **A comparison with not-a-number is false.** `d > limit` passed while the thing was nowhere. Ask `!(d < limit)`.
- **Delete the old picture before you draw the new one.** After a failed shader the old file was judged as the new.
- **A picture and its reference come from one run, with one setup, and lie in one folder under one name.** Two rooms once seemed far apart because one had a wet floor and the other another exposure.
- **A field that a copy leaves out is a default nobody asked for.** Two functions made a new `Said` of an old one, field by field, and forgot the new field: every game was for one player, and all 486 tests passed, for each looked at one half. A game for two, played whole, found it in its first run. Copy with `..old`.
- **A program that only a game builds is checked by no `blood check`.** The app and the page are put together when a game is shipped. They had not compiled since the record changed, and everything else was green.
- **A switch that one runner of planted faults knows, another ignores.** `PLANT_STALE=1` was meant to change nothing; that of `pkg/gfx` does not know it, planted, and was killed with a fault in the tree. Run them in a scratch copy, whatever they are asked.
- **Planted faults change the tree that others read.** A game built beside them took one of the faults in and failed for a reason that was not in the code. Nothing else runs in that checkout meanwhile. `PLANT_STALE=1` changes nothing and says which plants no longer find their text.

- **A still proves nothing of motion.** Three looks of a streamed place were the whole one to a thousandth, and in its film trees blinked out for one picture. Film both, and hold them against each other picture by picture: a fault of one picture stands out as a number.
- **What gives way at a distance must measure it from one place.** Each fineness of a tree has its own middle, so one was too far already where the next was still too near.
- **What is out of the picture can be in it by its shadow.**

## Scripts on two systems

- **A script that works on Linux has not worked on macOS until it has run there.** There is no `/proc`, `wc -l` pads its number, and `/bin/sh` is bash 3.2, which broke on an odd backtick inside `$( )`. `/bin/bash -n` finds that in a second.
- **On macOS, a program copied over an existing copy of itself is killed at its next start** ("Code Signature Invalid"). Copy it to a new name and move it into place.
- **zsh does not split a variable into words.** `for v in "check a.json"; do program $v` gave the program one word, which it took for a file and opened a window for. Write such a loop for `bash`, and give a program that has a window a subcommand first, always.
- **In zsh, `$RANDOM` inside `$(...)` repeats.** Do not make a name with it that must be the only one.
- **A script takes its scratch from `TMPDIR` and its caches from `XDG_CACHE_HOME`**, never from a path of its own under the home folder. Another machine has other rules.
- **`pgrep -f WORD` in a script given on the command line finds the script itself**, so a wait for other work never ends.
- **Every `rm` names its folder as `"${X:?}/build"`.** A lost variable once made it `rm -rf /build`.

## A program on macOS

- **Answering "cancel" to `applicationShouldTerminate:` also cancels a log-out.** Take the quit event yourself, answer it with no error, and end the program from its own loop.
- **AppKit can be tested with no window.** Key events made in memory go through the real menu, and a made quit event goes through `dispatchRawAppleEvent:`.
- **An icon needs a second drawing for 32 and 16 dots.** macOS wants those two sizes as `ic05` and `ic04`, in `ARGB`.

## A program on an iPhone

- **A library of Blood that traps gives 0 and says nothing**, and 0 is also what a run that went well gives. Ask `blood_last_trap_msg`, and hold a program by its last line.
- **Apple's simulator calls its chip the second family and draws with the Mac's.** It has fewer limits than any phone in use and more than it says, so what it lacks is not what a phone lacks, and a picture that is right there says nothing of a phone's chip. What it says it lacks may work in one stage and not in another: shadows were right on walls and always dark on rain, whose light is reckoned in the vertex stage.
- **A constant of CoreFoundation is known by its address.** A display link added for a mode spelt `kCFRunLoopCommonModes` went to a new mode of that name, which nobody turns: no error, and no picture. The default mode may be spelt.
- **UIKit ends a program whose scene's delegate has the right methods and not the protocol.** A class made while the program runs takes the protocol by `class_addProtocol`.
- **A Mac reaches phones that are not on its cable.** A tool that takes "the phone that is there" would have put an app on one in somebody's pocket. Ask for its name, and for the cable.

## Measuring

- **Check what repeats with the first frame.** Group resident scenery on the keeper used for play, then upload its groups before the first draw. A copy can group them differently, and a recorded frame carrying all the scenery pays for it every lap.

- **Time a thing by switching it on and off inside one run.** Two runs drift by more than the thing costs.
- **A low load on the processor does not say that the GPU is free.** Wait for the chip's own idle figure too.
- **An idle chip slows its clock until the work nearly fills the frame**, so the GPU times of a paced run hide a saving. Compare costs at full clock, and judge smoothness by late frames.
- **Measure full screen, as the player starts it.** A window had a third fewer dots.
- **Time a mend while it does its work.** One for turning was timed with a still camera, and called free.
- **To compare two builds on a busy machine, count cycles and instructions, and run them by turns.** Instructions a tick stayed within 0.1% where cycles varied by half.
- **Measure the speed before you take a setting for size.** `--opt=s` made the program a fifth smaller and the tick 15% slower.
- **A back end that is chosen by a value while the program runs is linked, used or not.** Only a constant that is known when it is built takes it out.

## Metal

- **A binary archive alone does not stop the stutter.** Three quarters of a cold pipeline's cost is compiling shader source, which an archive does not hold: 3.6 s with nothing, 2.8 s with the archive, 30 ms with libraries and archive (M3).
- **`xcrun metal` without `-mmacosx-version-min` targets the newest system**, and an archive made from those libraries was read 25 times slower.
- **Timestamps resolved in the submission of their own pass are sometimes the frame before's** ([bgpu#9](https://github.com/Joseluk/bgpu/issues/9)). Resolve them in a submission of their own.
- **The time of a frame nobody waits for**: give each its own pair of marks, take them two frames later in a submission of their own, and take the end of the frame before off its beginning. Else two frames that overlap are both told as long.
- **macOS keeps one shader cache for all programs without a bundle identifier.** For a true cold start, use a throwaway `.app` with a new identifier.
- **One `discard` in a shader that covers the picture cost 2.9 of 5.6 ms** (M3). Use a clip distance.

## Pictures

- **Group resident scenery before adding the first frame.** A distant prop can change the bounds of a spatial sort and give every group a new identity. Test a still after a rewind on the same renderer as a recording.

- **Before you hold a picture to the old program's, hold the old program to itself, more than twice.** The ramen stall gave two sums before a change and another after it; the untouched program, run five times more, gave that other one too.
- **Count by the list that makes the thing.** A script beside the renderer counted a frame's bytes and was off as soon as a picture was. Now one table makes the pictures and is what is counted, and a test asks the chip how many it has.
- **What nobody asked for hides where somebody else asks.** Lamps that light nothing still had their shadow maps drawn: whether a map was wanted was asked of the lamp and not of the frame. Draw the emptiest frame there can be with the fullest place in it.
- **Noise against bands is for bytes.** Laid on a picture of half floats it hides nothing, and made its file an eighth larger. Take it out before you pack.
- **ZIP packs noughts and not smallness.** A picture of 6.4 MB rounded to 1024 steps still took 5.1; with each value written as the half float within a quarter step that ends in the most noughts it took 3.4.
- **Ask the drawing which triangle a dot is.** Four guesses at what a spot was, three of them wrong.
- **A check on the whole picture can pass with the lighting gone**, because glass and rain draw over the black. Check the opaque frame by itself.
- **A stand-in that looks like a fault is a fault.** Rain made of equal bars passed its checks and was taken for a failing GPU. A stand-in may be plain; it must still read as what it stands for.
- **Noise that is stretched one way needs its own repeat for each way**, or it becomes a comb.
- **A turn of the camera alone changes yesterday's depth by more than any limit.** Work out what the depth was, never read outside the picture, and give each dot an age.
- **Motion counts everything that carries a thing**, or the last pass smears it.
- **Limit a light as one colour, by its strongest part.** Limited colour by colour, oak turned green.
- **A missing value must look wrong on purpose**, not quietly plain.
- **A wheel in a film can seem to roll backwards and be right.** At thirty pictures a second five spokes at 5 m/s go 68 of their 72 degrees from one to the next. Before you look for a fault, count the degrees a picture; then take fewer spokes or less speed.
- **A field that is said to hold for a thing wants a test that goes through the door.** `Stuff.skin` was documented for models and reached none: the list it was looked for in never had a model in it.
- **Draw once before the first tick.** The first picture of a game crashed, and only the window's own frames showed it.
- **With rays, store the true answer of a shadow even on a face that is turned away.** Its neighbours read it, and an edge got white dots.
- **One normal for the ray and for the sum.** Two gave dark specks.
- **A ray meets what bends as it is drawn**, not as a thinned copy.
- **With rays, one scene can draw to a few different pictures.** Draw it several times, and compare the sets.
- **A picture hangs on who else draws.** `films` was RED twice in some hundred runs, one picture of 285, and GREEN when asked again. What differs first is the surface pass: in a few dots along the edges of triangles, always the same ones and always between the same two values, the colour, the normal and the roughness, while depth and motion are equal to the bit. A shader's slope between two dots (`dpdx`) takes, on an M3 that other programs draw with, now the one triangle's dot and now the next one's. With constants in the slopes' place 0 of 5,400 frames differed, with them 4 of 2,700. MetalFX then carries such a speck as a last bit over the whole picture. It was not: the processor's load, the order of the pictures, a scaler that comes late, its reset, the frame's numbers, memory not cleared, a race. So two pictures are held against each other by how much and how many (`near` in `pkg/cut/tools/try.py`), and the pair is kept (`out/films-red`) whenever they are not the same. The cure would be slopes reckoned from the plane of the triangle; it changes every picture there is.
- **What is changed for one and handed on is the next one's too.** Several views were drawn by one frame that each changed a little; one that said nothing of its mirrors had the mirrors of the view before it. Begin from what was given, each time.
- **What is said of a frame is said again in each of its views.** A look draws one moment sixteen times until its light has settled, and took back the word "cut" for all but the first; the views kept theirs, so a pane that had just come was drawn sixteen times for the first time: raw edges, and slits in a face. Every test held, and at a glance the picture was right. Look at a new kind of picture at the size of its dots, and hold the first look against the second.
- **Two forms that touch are cut at the same places, or they gape.** Road, kerb, deck and ground were each smooth and each cut along the line at a beat of its own; between two cuts one is a chord of the other. All of them are cut from one line now, at one list of places.

## Characters and cameras

- **Choose the clips before the weights.** One style of walking gave every start a crouching lunge. Without it the start was good, with no number changed.
- **A clip for one moment must not sit among the everyday clips.** The matcher takes it for other things and leaves it half way. Give it a tag, ask for it by name, and play it out.
- **Hold cloth against the walk itself, not against poses you made up.** A coat passed five invented poses, and on real stairs the knee came higher than the hip and through it.
- **A foot that must be let go is lifted, not slid.** Sliding in an about-turn fell from 94 to 0.4 cm a second.
- **When a clip must end facing one way, correct its turn at every tick.** The blend at its start eats a part of the turn.
- **Measure a turn at several moments of the stride.** One tape faced its way in 0.85 s, and others never came round.
- **When you feel for the ground ahead, take off the slope you stand on**, or every slope is a step.
- **Look ahead by distance, not by time.** By time you miss thin things at speed.
- **Measure play alone before you set a bound for a hand-over.** 40 mm a tick was written down for the hips, and the figure does 126 with no scene at all.
- **Limit the camera's arm last**, after the smoothing, or the smoothing pushes it through the wall.

## A browser

- **Whatever waits gives the turn back, and the canvas's texture is gone after it.** "Destroyed texture used in a submit" came from a wait for the chip two lines after the texture was taken. Wait first, take it last.
- **An error of WebGPU reaches nobody who asked.** It comes to the page some frames later. Count the errors there and look at the count, or the picture stays black and every call says all is well.
- **On a Mac no browser says that a key went up that was held with Command.** Let go of all keys when Command goes up, and when the focus goes.
- **A scale that the developer tools make up does not reach `devicePixelContentBox`.** Start the browser with `--force-device-scale-factor` to test the canvas's dots.
- **The browser's own words for a key change while it is held**: `a` becomes `A` with Shift. Remember a key by `code`, not by `key`.

- **A page keeps only the last answer of `getEntriesByType` if you put it into a table by name.** A check looked blind for that: a file that was asked for twice counted as asked for late. Keep the first.
- **A layer's own state is made by a call and not by a literal** (Blood 0.0.25: `unsupported construct: layer_step`). Write `Shared.new_mutex<T>(made())`.
- **Whatever a tab is given to play must be cut with a fade before it is judged**, or the judge finds the scissors.

## Sound

- **Return a synthesizer once, when its voice ends.** An idle slot can still have the old number. Freeing that number on reuse let two voices advance the same filters and envelopes. Cancelling a scheduled voice must return it too.

- **A bus turned down to nothing still rings in the room.** Each voice goes into the reverb by itself, past its bus: a stem that was to be silent had the ring of all the others.

## A look

- **A branch that is never taken still moves dots.** A shader's compiler orders its sums otherwise once more code stands beside them. If old pictures must hold to the dot, build the new thing into a second form of the shader and leave the first alone.
- **One slot for two things loses one of them.** A surface of a game's own shader sends its light where a glow's picture goes, so every sign was white under a shader for everything. When a slot is taken over, multiply in what was there.
- **A cone reaches farther at its rim than along its middle.** The ball that says which tiles a lamp touches was as large as its reach, and the light on the ground ended in steps of 64 dots. The numbers were right; only the picture showed it.
- **A thing's middle is the one place of it where no light comes.** It lies in its own body, in the wall it hangs on or in the ground it stands on. Ask for its sides.
- **Count from the picture that is shown.** A lit look's numbers were taken from a second, plain picture in which every piece was the box round it. It said 132 of 255 of a night that was 32, and "wholly behind" of things in plain sight.
- **What cannot be read must not be written over.** A daemon that could not play a session's tape wrote its own 80 bytes in its place when it ended.
- **A mirror's near plane needs a skin.** Cut off exactly at the surface, a pale strip showed at the foot of every wall that stands in it. Four millimetres took it away but for a line one dot high at the flattest angle.
- **An arrow was a hairline on the chip and an arrow in the test.** The software painter and the shader both cut a tail that is wider than its plate, each to another box. A twin only holds what its picture has in it: every new shape goes into the picture that both draw.
- **A judge that reckons with upright boxes finds fault with everything that is turned.** Two rows of a card at three degrees "lay over each other". Ask places of the picture whether they lie in both, and keep the boxes for finding out quickly that nothing touches.
- **What is behind the camera projects upside down.** A mark over a man behind the player was held at the top of the picture, for his head is higher than one's eyes. Behind, only the side counts, and the further behind, the nearer to the middle of the foot.
- **A recipe's constant was a new game's constant.** Every file of a game is one namespace, and a page said `const INK` where the starter's own words file said it too: the recipe no longer built. What a starter's file names, no page may name; `recipes.py` puts every page into a new game and finds it.
- **"It never jumps" was held by a test in which it was never seen to move.** The picture in which a prompt changes sides is blank, and the test forgot at a blank picture what came before: a change made at once passed. The planted fault told. A test of a movement says also that the movement happened.
- **A page asked a game for its files only if it named a model or a picture.** Marble brought letters and nothing else, so its page stopped at the first picture, while the app, the look and the film were well. A new kind of file is tried in every way that a game goes out.
- **An app's picture of itself had no words, and nobody had missed them.** It is drawn beside the window's own way, and what the window learnt it had not. It was seen only because the picture was held beside `look`'s of the same tick.
- **A finger that a point remembered came down as a tap.** The state of a game keeps its fingers, and going back to a point brought back one that had long been lifted: it was told as lifted in one place after two ticks, which is a tap. What a state knows of the world outside is told by which tick it was read in, and a gap makes it lost.
- **A swap said that a form was new, and nothing of it was drawn.** The receipt compared the two images and was right; the room that is drawn had been given the new light and not the new forms, in two places that did the same by hand. All tests began with the new image. What a swap takes is held by a test that swaps, and it is one function now.
- **A body that is held up by a push in every tick falls a little in each.** The push comes at once at the tick's beginning and the weight through all of it, so a kart at rest had a speed of 6 cm/s and drifted aside after a knock. A force that acts through the tick stands still to the last digit.
- **Who flies for you can pull the wing off its air.** The one who keeps a bank and a climb wound up its trim at the stick's end, the wing let go, and nothing answered. It was found by playing with keys, after every band had held: a band is what somebody thought of.
- **A brake in the air needs to know what is under one.** One who hopped on a raft stood still over the sea and the raft went on without them. At rest is as the ground below goes, and not as the world does.
- **A daemon keeps the environment it was started with.** `DUNIYA_SLOW_LIGHT=1 duniya look` drew by day, for an older daemon answered: `duniya daemon-stop` first.
- **A swap that brings a new kind of surface wants its picture.** The pictures were painted anew only when a picture of the game's own had changed; a yard that has every stuff already never showed it. A recipe that begins with an empty field did.
- **A tape plays the image that made it.** A picture looked at over an old tape shows the old words. Load anew after a change of what is only seen.
- **Brave gives a page other samples than it played.** It changes what a page reads of its own sound, against fingerprinting: a plain 0.25 comes back as 0.24987, with none of our code in the page. So `tools/check.sh --only heard` is RED on a machine whose only browser is Brave, on `main` as well. It is held in Chromium (`DUNIYA_BROWSER`).
- **A click aimed by `look`'s report missed, and the page was blamed.** The report's picture is not the size of the plain one: divide by the `width` and `height` that it gives, or say the thing's name (`step --point NAME`).
- **One chip forgives what another draws.** A planted fault read a list past its end, and the software chip answered with noughts, so the picture held. Another takes the last thing there is and shows a ghost. Where a chip's kindness hides a fault, hold the text of the shader.
- **A mirror that nobody looks into proves nothing.** Two tests had a mirror in every frame and nothing polished in its plane, so what was drawn into it was never seen: a planted fault left all of it out and both passed.
- **A look can change the race.** Wet asphalt grips less, so the same race in four looks was four races, seen by a place on the screen that differed. What a surface looks like and what it does come from one stuff: say the road's grip where they must part.
- **A test that fails is not yet the right test.** "Two karts leave each other room" failed on the old code, and for another reason than touching. Only one who holds their place beside a rival showed the 38 cm. Read what the failure says before you mend.
- **A number at an instant says little of what moves.** How deep a boat lies was read at one tick, on a wave; a kart's slide was read when it stood. Take a mean, or only while it goes.
- **An image is one package, an app is several.** What the compiler allows within one package went through in `load`, and `app` refused it.
- **A frame of one view "took" 5,507 ms.** The mark for its beginning sat in a compute pass that did nothing: the driver leaves such a pass out, or does it when it likes. A mark belongs on the first pass whose work is waited for.
- **A price did not move after a change.** The folder's daemon was still the build of before: a running daemon keeps its program. `duniya daemon-stop` after every build that is to be measured.
- **What waits for the chip comes before a window's picture is taken.** On a page a wait gives the turn back to the browser, and the canvas's texture is gone. So a frame of several views has all it needs made first (`prepare_views`), then takes the picture, then draws.
- **A diary for one tool was kept in every game.** The figure wrote a line of itself for each tick, for a tool that measures walking. It was 440 bytes a tick, a megabyte in a minute, in every window that was played, and nobody saw it until 64 hours were played in one go and took 7 GB. What a tool needs, the tool turns on.
- **A limit that skips is a limit that loses.** A tape over 64 MB was not read, and what was not read was cleaned away with what belonged to nobody. A limit says no in words or it is no limit.
- **A thin thing near a wide lamp is found by nobody who looks too near.** The soft shadow asked only up to six sevenths of the way to the lamp, which was right for a cone in its shade. A lantern's own post stands just there, and its shadow on the far wall was as hard as cut paper.
- **A test that a filter leaves out is a test that was not run.** A new test was wrong and was committed: the word it was run by was not in its name, and `ok` was said of the others. Look at the count, or run the package.
- **To read a table of planted faults one must not import it.** Some of those tools run as soon as they are loaded, and one began to plant in a tree where somebody was working. `tools/stale.py` reads them as text.
- **Ending a script does not end what it started.** A killed run of planted faults left its `blood test` behind, which turned for half an hour, held the store's lock and made everybody else's times worthless. Look for the children, by number and folder, before going on.
- **A sine's last bit made a hole in every ball.** The last row of points of a round thing should lie on the first and was off by a ten-millionth of its size, so to whoever thins a mesh out the seam was an open border that must stay. Joined by a step of the mesh's own size, a ball of 480 triangles came down to 36 and not to 88.
- **A shadow is looked at from nearer than its map.** A coarser mesh that was off by less than a dot of the map was right for the map and wrong for the picture, where one dot of the map is five wide. What is measured in one picture's dots must be asked in the dots of the picture that somebody sees.
- **Whoever reads a frame's list reads what moves.** Since what rests is not in it, a check of lanterns that are shut in found nothing shut in. `Stage.told` gives both.
- **A script that counts the world's ticks stops with the world.** `play --unseen` went by ticks, so hands that opened the menu waited for ever for the look that would close it. The check that said it paused never had: its finger slid from the pedal to the menu without being lifted, and was still the pedal's. A check of a pause counts how long the world stood.
- **A made-up finger is not lifted by leaving it out.** In Chromium's own protocol a `touchMove` without it lifts nothing; `touchEnd` with that one finger does. Two checks had passed with a thumb that was still there.
- **A question the page may ask is no name of a browser.** Chrome has `DeviceMotionEvent.requestPermission` as Safari does, but counts the acceleration the other way. A page that took the question for Safari steered every Android phone to the wrong side.
- **What is laid out by shares of a picture runs together when the picture is turned.** STOP lay over GO on an upright phone, and no number said so until a picture was looked at. `look` now says which areas are in each other's way, and controls are placed by millimetres.
- **A phone is one before it is touched.** Controls that come with the first touch come too late: that touch was meant for them.
- **Files made by hand hold what one thought of.** The FBX reader passed all its own tests. The same scene written twice by one program, as FBX and as GLB, found two faults more (takes had other names, and a picture with bytes behind its end was lost), and the first real figure a third: a T-pose moves nothing, so it was dropped without a word. Where two disagree, a third reader says whose fault it is.
- **A judge that names every voice accuses a full scene.** Of eight karts the farthest is under the nearest all the time, and that is a race. A fault is a *sound* that nobody hears in any of its voices; the rest is told in each voice's line.
- **A pulse that is up for a third of its turn pushes the loudspeaker out.** Its middle is not nothing. The judge of the tune found it (`DC OFFSET`) where no single wave had been looked at for long enough.
- **The edges of a square are no clicks.** What finds sudden steps finds a chip tune. It asks now which voices have edges.
- **What a tick works out before it changes the song belongs to the old song.** The first note after the small screen for the delay was lost: the beat was counted, and then the tempo was begun anew.
- **Effects that are heard over the music say nothing about the music.** Each sound of the kart race had been measured against the band and stood well over it; a listener found the music inaudible, and was right: the tune was clear of all the rest in one beat of ten. Ask of each thing that must be heard how much of the TIME it is, over everything else together.
- **Noise that swells and falls once or twice a second is somebody out of breath.** It was meant as posts that go past. The ear knows one thing that sounds so. What is noise is short, or stands still.
- **One race that holds is one race.** The mix passed at 91 of 100 beats in the race that was filmed and failed at 88 in the next. A limit that is only just kept on the example is not kept.
- **A test of a circle must close it where the fault would look away.** The test of two groups that push each other down for ever had one of the two pushes in the first place of its list, where the fault did not reach, so the planted fault lived.
- **Whoever thinks in long steps must look along the whole step.** What stops somebody was asked for the last sixtieth of a second; a mind steps three times as far and went through walls in its thoughts. A number that belongs to the tick is an argument, not a constant.
- **A price that is paid later than a mind sees is no price.** Somebody who saw a second ahead lunged all the time and was worse than a beginner. What is still to be paid belongs into what stands at the end of the thought.
- **A second game finds what the first one never asks.** The parts had raced for days and were tested. The first game that was no race broke two of them in an hour: a way that has an end, and a place where nobody can be.
- **A store that several readers share must hold what all of them need at once.** Parts of eight long sounds fitted; the ninth voice pushed out what the first needed next, that one the second's, and the loop that waited until nobody wanted anything never ended. The test with one and with two voices was green.
- **Call a function where its address is taken.** Across Wasm objects Blood 0.0.26 can emit `@c_symbol` alone as `external global i8`. LLD 21 and 22 then refuse `duniya_image` as both data and a function, even with full LTO. Direct calls in `ship.half` and `play.world_at` give the linker function declarations. Keep the Mac menu out of the page.
- **A silent loop must travel as far as a loud one.** Adding the last rate for a whole block instead of summing the ramp shifted every return from silence. Compare their positions through a rise and a fall.
- **A guard with room for doubt guards nothing.** Drawn and true water were compared at the mesh's points, each with the dot beside it, so 9 cm had to be let pass; a crest a third too blunt went through. Asked at the very place that each dot shows, 12 mm are enough, and the same fault is seen at once.
- **A picture's seconds begin anew after ten minutes.** Whatever goes by them must go a whole number of times into 600 seconds, or it jumps once in every long play, and no short test sees it.
- **Two parts that were each within a chip's promise broke every game together.** A live sky looked at two pictures more, what paints at five; a shader may look at sixteen and had seventeen. Each branch was green alone. After a merge run the whole of `blood test pkg/gfx`, and count what a pass looks at before you bind one more.
- **What is freed is not given back.** The allocator kept every megabyte of a dropped session, and a daemon that had held three stood at 6.5 GB with one. Nothing leaked, so no leak check saw it: ask the system how much the process has (`std.perf.rss_bytes`), and after a large drop call `std.mem.trim_heap`. A test of it needs small lists with something that stays between them, or the end of the heap is given back by itself and the test sees nothing.
- **Count what is the same before you make it smaller.** 744 files of a level each carried their own copy of the same few pictures, 798 MB for what is 195: the chip had each once, so every count that looked at the chip said all was well.
- **A limit in metres between two pictures is a limit of speed.** An eye that went more than 0.8 m was taken for one that had been put elsewhere: at 30 pictures a second whoever went faster than 86 km/h had a cut in every picture, a whole live sky built in each, and 59 ms where 20 are enough. It showed as "slow in places" and looked like too many triangles. When a picture is dear, look first at which pass grew (`film --costs`), and ask of every limit whether it is about a way, a time or a pace.
- **Ask a wave once.** What a wave was a second ago follows from its sine and cosine of now by two numbers that never change. The bay's storm asked all its trains three times over for the foam that lay there from before; asked once, the sea took 17 ms of a picture on a processor where it had taken 101, and nobody can tell the pictures apart.
- **The first picture of a folder pays for its shaders.** Measured with and without the sea by turns, the picture without it was the slower one by 350 ms: it was drawn first, once. Throw one away before you count.
- **Draw the first picture from the app too.** The editor built a frame before uploading the stage. The app uploaded a copy of the scenery first, grouped it again when the frame added its own props and ran out of room. Restore only groups a previous frame has named.
- **The first stride after a checkpoint has two positions.** A curve using the position before the checkpoint drew a different first stride the second time through. Use the chord on both visits.
- **Try the menu from the page as well as the game.** Adding a picture rate between Go on and Leave changed the way out and the arguments of two sample menus. Pass the frame to each menu and check the keys that leave it.
- **Check sound on both sides of the browser’s buffer.** On the M3, Brave 159.1.101.68 returned 0.249852 for a constant 0.25. Read the player’s exact samples on the sound thread and compare the rendered buffer with the same signal sent straight through the browser.
- **Compare a small texture with its full copy across a wrap.** The same four samples that followed llvmpipe's filter when taken in a square blurred an edge on Metal. Match the sampler of the device that will draw the full copy.
- **Share the filter's spread between the two axes.** Giving both the full spread drew blue from the top into the bottom two rows on Boat's llvmpipe, equally on Mesa 25.2.8 and 26.0.3. Check both the distant match and the difference up close.
- **Count elapsed time between settings checks.** Thirty pictures can pass in an eighth of a second. Before the first tick the game still holds its defaults, so even a forced write must wait for that tick.
- **Build for the phone after a change to the pad or the window.** A library named in `package.blood` for a Mac is not linked into a phone's program, and Blood makes no static library of a package that names one. A pad's motors that catch what Objective-C throws passed every test on a Mac, and no phone's program could be linked. The check that builds one had been left out on the machines at hand, and its `NOT RUN` stood under a GREEN.
- **A tab can hide while WebGPU is busy.** Waking the previous frame then does nothing. Remember the event until the game asks for its next frame, since the browser may never draw it.
