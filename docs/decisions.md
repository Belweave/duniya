# Decisions

One row for each decision that shapes the engine: what was decided, why, and what evidence would reopen it. The numbers are names; code and chapters use them. A row that says "not built" describes a design with no code behind it. [The status page](status.md) says what works today.

To reopen a decision, bring the evidence in its last column.

## The simulation

| ID | Decision | Why | Reopen with |
|---|---|---|---|
| D-101 | The simulation is deterministic: a fixed tick, sixty a second, input from a tape, replay and rewind everywhere. | An agent can only learn from a change if the same tape gives the same world. The gate holds the state hashes of recorded tapes on an Apple M3 and on x86-64 Linux; they are equal. | A measured cost that a game cannot afford. |
| D-102 | Simulation and presentation are separate. Simulation: input, physics, motion selection and root motion, AI, logical sound, scripts, the choice of an aim target. Presentation: foot placement, faces, cloth and hair, camera smoothing, sound processing, particles, drawing. | What decides the world must be the same everywhere. What only shows it may run at any rate and differ by chip. | A feature that cannot be placed on one side. |
| D-145 | The game's code is called twice a tick: once before physics, once after. Both calls run under a budget of no memory allocation. | Before physics the game says what is to be done. After it the game sees what came of it. The price is a second call across the line, 67 ns on a MacBook Air M3. | A phase after physics that must write to the physics world before the frame is taken. |
| D-133 | A mover is carried by the body it stands on. Lifts, boats and doors are kinematic bodies on a path, placed along it by a variable of the script. | With physics stepped before the walker moves, a walker stays within 0.001 mm of a lift's floor. In the other order it was 20 mm inside to 98 mm above. | A lift that turns and fails the same line. |
| D-128 | Water is a volume in the simulation: a box, and a level that a script sets. How deep each walker stands comes from it. Drawing the surface is presentation. The volume and the depths are built; the surface is not drawn. | A game needs to know the depth on the tick. The look can wait for the frame. | A game that needs water to move by itself. |
| D-132 | A surge is authored, not simulated: an animated mesh, a level set by script, and bodies turned dynamic on a tick. Not built. | A big wave in a story must come the same way every time. Turning 150 bodies dynamic on one tick gives the same bits on three chips. | A surge that needs more awake bodies than one thread can step. |
| D-135 | Damage is a `Health` part with `Damaged` and `Staggered` events at once. Stagger and the moments when nothing can hurt you are windows in ticks. Not built. | Ticks can be replayed and tested. | |
| D-137 | A carried thing is a `Carryable` part. A throw makes a body. An impact raises a logical sound and damage. A `Breakable` has two states and no fracture. The physics under it is built; the parts are not. | Bodies made with a velocity and removed again agree on three chips, also across a rewind. | Contact events that differ between chips, or cannot be had without allocating. |

## The game's code, its data and its scripts

| ID | Decision | Why | Reopen with |
|---|---|---|---|
| D-104 | Entities are handles. Their parts are Blood structs in struct-of-arrays tables. One system owns one table and updates it in a declared phase. This is not a general entity-component system. | It is always clear who may write what, and when. | A feature that the phase rule cannot express. |
| D-105 | Placement is data, definition is Blood. What stands where is text that tools write. What a thing is and does is Blood source. Placement files are not built. | A tool can move a chair without touching code, and a program is never hidden in a data file. | Agents failing to edit either reliably. |
| D-107 | Memory is freed by lifetime (frame, chunk, session), never by pointer. Pools declare budgets. References that outlive a frame are handles that can go stale. Nothing is moved in memory. | A stale handle is a refusal. A stale pointer is a crash somewhere else. | Fragmentation measured in a long run. |
| D-126 | Hot swap: the game's code is a small image of its own, built apart from the engine. The host holds the game's state as an opaque box and reaches the code through a table of names. Images are never unloaded. A changed type of state is carried over by field name, with a count of the rows, or refused. A swap is first tried in a second process on a copy of the world. Physics and the tick live in the host. | New code must not cost you the world. A crash in it ends the copy and not the session. From the call to the receipt a swap took 415 to 506 ms at the median on a MacBook Air M3. Text in an unloaded image crashed the next tick, so none is unloaded. | A swap measured over one second on that Mac with a real game. |
| D-103 | Scripts have states, event blocks, parallel tracks, waits and signals. Each step runs to completion, waits are answered by events, and a running script is plain data. A script is a declared table with its own types. Built as [`pkg/script`](../pkg/script/README.md). | A scene can then be saved, rewound and edited while it runs. | The form proving unusable to write. |
| D-141 | What a script may command is a list of services. A number in a script may be tuned from placement data. A check walks the states a scene can reach. Not built. | An agent should hear of a dead end before anybody plays into it. | The search proving too large for one scene. |
| D-124 | Six things are kept open so that a game can run without cuts: a cut is an explicit event; who has control is a number from 0 to 1; a cinematic camera is placed relative to an anchor; loading is driven by the graph of the level; one question answers "can any camera see this"; one service knows what is on screen. | Each is cheap to keep and dear to add afterwards. | |
| D-156 | Who has control is two numbers from 0 to 1 in the simulation, one for the picture and one for the figure. A script takes and gives back each. To skip a scene is to make the rest of it unseen, tick by tick; then the picture cuts to the player. Built ([`pkg/scene`](../pkg/scene/README.md)). | Whoever skips has the world of whoever watches, because the same ticks made it: 35 tapes have equal hashes on both kinds of machine. A skip of the grey scene holds one picture for 82 to 132 ms on a MacBook Air M3, and 611 to 755 ms on a laptop of 2013, both busy. | A skip that takes over a second. |
| D-116 | AI is skills with priorities over a shared stack of behaviour, posts and selectors of posts, and a coordinator that hands out exclusive roles. Not built. | Enemies that take turns read as clever. | |
| D-114 | A game saves at the end of a task. Full snapshots exist for rewind and for finding faults. Saves are not built. | A save at a known place is small and survives a new version. | A game that must save anywhere. |

## Agents and people

| ID | Decision | Why | Reopen with |
|---|---|---|---|
| D-118 | One typed definition of a command generates every surface: the command line, the MCP tools, the guide. Every answer is a receipt. | Two descriptions of one thing come to disagree. `duniya lint` holds the surfaces against the definitions. | Agents measurably doing better with another shape. |
| D-119 | The daemon is the engine with a command port: a socket only its user can open, one daemon for each project, named sessions. A session outlives its daemon as its tape and is made again by replay. | Agents that work side by side need worlds of their own. A crash must not lose one. | |
| D-120 | People get a director's console (play, rewind, pick, edit, point and annotate) before any fuller editor. Not built. | Agents do the typing. People need to see, judge and point. | People asking for more. |
| D-147 | The engine takes in what people bring and knows no shop. `bring FILE` copies it in, reads it with readers written in Blood, mends it by a recipe that is kept, and records where it came from. No service, key or price is in Duniya. Not built ([chapter 17](design/17-bringing-your-own.md)). | You choose where your art comes from. | A clip that no rule can fit to a figure. |

## The frame

| ID | Decision | Why | Reopen with |
|---|---|---|---|
| D-106 | A frame is a value: the simulation hands the renderer a snapshot. The turn of the camera is read as late as can be. | Drawing can never change the world, and a frame can be drawn again. | A measured critical path over the budget. |
| D-108 | Clustered deferred lighting for what is opaque; forward for hair, eyes and glass, on the same clusters of lamps. | Deferred measured 0.3 ms faster than forward on a warm MacBook Air M3. | A game's content measuring forward faster. |
| D-109 | Shaders are WGSL, compiled by bgpu's compiler, which is pure Blood. The layouts of structs are shared with Blood by a derive. | One layout, written once. | A stage that WGSL cannot express on Metal. |
| D-110 | The list of GPU pipelines is an output of preparing the assets, and a finished game compiles nothing while it plays. Today the list is compiled at load. | A pipeline compiled in the middle of play is a stutter. On an M3, 3.6 s of compiling fell to 30 ms with libraries and an archive made ahead. | A real set of shaders costing more than a loading screen can hide. |
| D-130 | At most three spots have shadow maps at once, chosen by priority and size on screen, and faded. | Three fit the frame's budget on an M3. | A measurement that gives another number. |
| D-129 | Fog is a grid in the space of the view, lit through the same clusters of lamps. | Lamps, shadows and fog then agree about where the light is. | |
| D-127 | Wetness is a parameter of the fixed shaders: set by region, scaled by how porous a material is, written as a coat. | Rain must not double the number of shaders. | The extra reads not fitting the frame. |
| D-131 | Particles and rain are presentation: fixed pools, seeded from the frame, fed by events, with no `discard`. | They never touch the world's hash, and their cost has a ceiling. | |
| D-146 | The frame ends in one pass at the output's size: tone curve, colour grade and interface together, in 1.3 ms. The upscale has 3.1 ms; geometry and lighting have 2.0 ms each. The whole frame adds up to 15.5 ms. | A pass over every dot of the screen is dear on a small chip, so there is one. | Real materials taking geometry and lighting over 4.0 ms. |
| D-139 | Type in the world is an asset, a mesh or a distance field, not a font system in the running game. Not built. | A title in a scene is modelled and lit like everything else. | Text that must change while the game runs. |

## Light

[Chapter 18](design/18-light.md) is the design. Of it, only what `pkg/gfx` draws is built.

| ID | Decision | Why | Reopen with |
|---|---|---|---|
| D-111 | Duniya has a baker of its own that traces paths, and it shares the tracing code with the ray-traced tier. Not built. | Baked light is how a room can look finished at 60 frames a second on a small chip. | The baker costing far more than it gives. |
| D-149 | Light has units: lumens, candela, nits, lux and kelvin. Lamps have a size. Exposure and white belong to a camera. One tone curve serves the frame, the reference and `look`. Tried, and not in the engine. | A lamp with a real number can be checked against the world: in a trial it agreed with closed forms to 0.18%. Without a white, a room under warm lamps is orange all over. | |
| D-150 | The look is judged by a reference of our own: one tracing kernel gives the reference, the bake and the preview. It is held to closed forms, to the conservation of energy, and to two ways of integrating. Tried, and not in the engine. | "Looks right" is not a check. In a trial every proof held, and the bake was within 5% of the reference at 95.4% of its dots, in 13.5 s for two rooms. | A reference that fails its closed forms in a larger room. |
| D-151 | The light of a moving spot bounces: points of its own shadow map act as small lamps. Tried, and not in the engine. | A torch in a dark room must light more than its circle. 64 points cost 0.06 ms and give that one bounce to 2.6%, which is 29% of all the bounced light. So it is a part of D-153's mix, and alone it is the way for a machine without hardware rays. | A cost over 0.4 ms on a warm M3. |
| D-152 | The light of a room is baked one layer a lamp, and added up for the game in at most four named parts, with weights that the world holds. Beside its main direction the bake keeps eight coarse ones for the shade of people. Not in the engine. | A lamp can then go out and a door can open on the tape. One main direction for the sum was right to 5% at 61% of dots on a leaning surface, one for each lamp at 63%. | A scene where the sum's one direction is a visible error. |
| D-153 | The light in the hand on a MacBook Air M3 is a mix: its shadow by its map, its first bounce by D-151's points, later bounces, contact and wet floors by rays. Tried, and not in the engine. | All light together was then 3 to 4.4% from the reference. Rays alone gave 3 to 8%, with a shadow edge that crawls while the beam turns; the map alone 13 to 15%. One dot of four asks in a frame, by turns: 1.45 ms with a wet floor, 1.27 without, against a line of 2. | Over 2 ms in a real level, or late frames when the machine is warm: then D-151's way alone. |

## Characters

| ID | Decision | Why | Reopen with |
|---|---|---|---|
| D-115 | Locomotion uses motion matching. | A search costs 146 µs at the median on an M3. With the feet held to the ground, sliding falls from 23 to 3 cm a second. | A person refusing the look for a cause that is the method's and not the data's. |
| D-134 | A face is morph targets on the head, about two dozen, driven by a prepared track. Where the eyes look is simulation. Not built. | A look can be aimed at; a blink cannot. | A person rejecting the look. |
| D-136 | A paired action has two or three places and one locator, is entered through the same system as every other move, and is refused when somebody cannot reach their mark. Not built. | Two people who miss each other by a hand's width break a scene. | |
| D-138 | A scrubbed action: one input drives the time of the clip's middle, and a script may stop it. Not built. | A heavy door should move as the player pushes. | |
| D-140 | A shake of the camera is an event of the simulation and a motion of presentation. It never feeds back. Not built. | What is only seen must not change an aim. | |

## Sound

Nothing here is built. The engine makes no sound.

| ID | Decision | Why |
|---|---|---|
| D-117 | A mixer of our own on Blood's `audio` package and the system's sound device. A logical sound, which enemies hear, lives in the simulation, apart from what comes out of the speaker. | An enemy must hear the same step on every machine, also on one with the sound off. |
| D-143 | Rays decide how much a wall muffles, on the tick. Surfaces have a sound loss. Weather indoors comes from the openings. Music is a set of stems with fades in ticks. | The same muffling for the player and for the enemy who listens. |

## Files, levels and shipping

| ID | Decision | Why | Reopen with |
|---|---|---|---|
| D-112 | One pack for each streamed chunk, with a declared budget of memory: mapped, with offsets and no pointers, named by its content, the same bytes from the same sources. Not built. | A pack loads by being mapped, and two machines can prove they made the same one. | |
| D-113 | A level is a graph of chunks joined by places that hide the loading. What is loaded follows from progress and place, never from a cut. Not built. | A cut in the story should be a choice. | |
| D-125 | Sample content must be free to hand on. The 100STYLE and CMU motion data may be used, with credit, and are fetched by a script with their sums, never committed. | CMU's data may ship inside a game and may not be resold, even converted. An MIT repository cannot hand on such a limit. See [`tools/motion/SOURCES.md`](../tools/motion/SOURCES.md). | A lawyer's reading of the licences. |
| D-144 | The record beside each asset says where its file came from and under what licence. Not built. | A finished game must be able to list its credits. | |
| D-142 | The tick has a budget of time for each phase, and memory a budget for each pool. Going over is a failed command with a number in it. In part built. | A cost is cheapest to mend on the day it appears. | |
| D-148 | A finished game is one native program that needs nothing of ours: on macOS an `.app`. The game's code, an image while the game is made, is linked in by the same contract. The daemon, hot swap and any compiler stay out. Built for the grey room ([`pkg/ship`](../pkg/ship/README.md)). | A player should not know that Duniya exists. | A system that needs a file beside the program. |
| D-155 | A shipped game is small where that is easy, and never slower for it. First, what the target cannot run is not linked. Then the data is packed. Then come those of the compiler's settings that cost no speed. Each shipped game states its size by part. | The grey room is 9.6 MB, 5.1 as a zip (MacBook Air M3, Blood 0.0.25): its clips went from 10.0 to 1.2 MB with a sole at most 0.41 mm off, and load no slower. The program is 8.2 MB. `--opt=s` would save 1.6 and makes tick, pose search and frame list 14 to 26% slower, so it is not used; `--pgo` changes neither size nor speed. About a quarter of the program's code is bgpu's back ends for other systems, which are linked because bgpu picks one while the program runs. | A setting that makes a program both small and as fast. |

## The tools

| ID | Decision | Why | Reopen with |
|---|---|---|---|
| D-121 | The Blood toolchain is pinned in `workspace.blood` and follows Blood's releases. It moves only when the whole gate is green on the new version on both kinds of machine, with every recorded hash unchanged or each change explained. | A compiler can change a bit of the world. | A release that the gate does not pass. |
| D-122 | Dependencies are vendored at a tag. A gap in one is reported to its authors before it is worked around, and the workaround carries the link. | A silent workaround is never removed. | |
| D-123 | The only outside programs used while building are Blood, its sister tools and the system vendor's own shader tools. Nothing foreign is linked into what ships. | One language from top to bottom can be read, patched and swapped while it runs. | |
