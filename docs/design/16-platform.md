# 16 — Platform: graphics back end, window, input, sound device, machines

## 1. The purity line, restated

Engine code is Blood. Below it, in order of preference:

1. Blood's standard library and first-party packages.
2. The pure-Blood libraries **bgpu** and **bbox3d**.
3. The operating system's own APIs, called through Blood FFI from one small package per concern.

Nothing else is linked into what ships. At build time, Baku, Bloodshot, Blood itself and the OS
vendor's shader tools may run as separate programs (D-123).

On a page the browser stands where the operating system does, and the only way to it is JavaScript: bgpu's file and one of ours (section 11).

Each package that uses FFI is small, named for what it reaches, and holds no engine logic. Only
those packages may `provide { std.Unsafe }`.

## 2. bgpu

Duniya's `Gpu` service is implemented on bgpu, a pure-Blood graphics library in the shape of wgpu. Metal is
used every day; Vulkan has only drawn in software, on Linux; Direct3D 12 has not been run.

| System | Back end |
|---|---|
| macOS | Metal |
| Linux | Vulkan |
| Windows | Direct3D 12 |
| A browser | WebGPU, through bgpu's own JavaScript |

What we rely on, and how sure we are (bgpu v0.1.3, December 2026; "measured" is on a MacBook Air M3):

| Need | State |
|---|---|
| Windows, surfaces, key and mouse events | Used by the grey test room (`pkg/walk`) on macOS |
| Render and compute passes, bindless-style binding arrays | Measured: 72 textures in one binding array, timestamp queries at pass boundaries. `gfx` draws through it on Metal and on Vulkan (llvmpipe, x86-64 Linux) |
| WGSL to Metal, HLSL and SPIR-V | bnaga, byte-identical to naga on naga's tests |
| Ray queries on Metal | Measured: 660 to 800 million rays a second, cool |
| Pipelines made ahead of time | Not through v0.1.3: its Metal back end has no pipeline cache and takes neither an archive nor a pipeline state made elsewhere ([bgpu#10](https://github.com/Joseluk/bgpu/issues/10)) |
| Mesh shaders on Metal | Untested on real hardware |
| A vertex stage that reads a buffer by vertex number (morph targets, animated-vertex meshes) | Measured: 100,000 triangles from frames in a buffer |
| A compute pass that writes a 3D texture (fog) | Used by `gfx` |
| Call traces that replay | `bgpu-player`; not tried |

What is missing goes through the side door or upstream, by section 3's rules.

Risks: bgpu is young, has one author, and its Metal back end is the least
tested. We vendor it at a tag, read its source, report faults upstream, and keep our use of it
behind our own `Gpu` service so a second implementation remains possible.

## 3. The Metal side door

A small part of `pkg/gfx`, in pure Blood, for what a wgpu-shaped API does not offer. Of the table below only
MetalFX's temporal upscaling is built (everywhere else our own upscale over time does it, `pkg/gfx/src/upscale.blood`, D-164); game controllers are read in `pkg/host`. It reuses
bgpu's generated Metal bindings and bgpu's interop functions to wrap raw Metal objects as bgpu ones.

| Feature | Why we want it |
|---|---|
| MetalFX temporal upscaling | The 1280×832 → 2560×1664 plan depends on it: 2.9 ms on the M3 |
| MetalFX denoising upscaler | The ray-traced tier |
| Binary archives of compiled pipelines | No hitches (D-110). An archive is not enough without the shader libraries compiled ahead beside it, and bgpu v0.1.3 builds its pipeline states inside itself, so this door cannot hand it one. The way in is bgpu taking both; until then the list is compiled at load |
| Memoryless attachments and tile-memory lighting | The single-pass deferred win. bgpu does not express it: WGSL cannot read an attachment in the pass that wrote it |
| Fast resource loading and residency sets | Streaming without copies |
| Game controllers, haptics | Input |
| Frame pacing and display timing | Latency measurement for `feel` |

Rules for the door:

- It implements parts of the same services as everything else. Game code never knows it exists.
- Every feature behind it has a plain fallback through bgpu, so Linux and Windows are not second-class by accident.
- Anything of general use is offered upstream to bgpu first.

## 4. Window and input

- Window, keyboard and mouse: `bgpu-window`. As built, `pkg/host` holds a copy of that package
  with one line changed, because Blood 0.0.24 refuses the vendored one ([bgpu#8](https://github.com/Joseluk/bgpu/issues/8));
  `pkg/host/src/bgpu_window/COPIED.md` says how to drop the copy.
- Controllers: Apple's GameController framework on macOS, the browser's own on a page. Nothing on Linux and Windows.
- Each pad is told by itself, and the time a press came with it, on macOS. Letters come from the key alone: dead keys and input methods need an `NSTextInputClient`, which is not built.
- Input is sampled into the tape once per tick. Raw look deltas are also given to presentation for late latching.

## 5. Sound device

Built, for macOS. Making the samples and handing them to a device are two things that know nothing of each other (D-157):

| Where | What it is |
|---|---|
| [`pkg/sound`](../../pkg/sound/README.md) | The mixer: a plain function from what plays to samples. No device, no file, no clock, no thread, and `caps: []`. The judge of a sound is here too |
| `pkg/host/src/sound.blood` | `Speakers`, the service a game asks for, with the machine's own sound and a layer for tests that keeps every sample. And `keep_fed`, which mixes a little ahead on a thread of its own |
| `pkg/host/src/sound_ring.blood`, `sound_mac.blood` | The ring between that thread and the system's, and CoreAudio |

**The way of a sample.** The feeding thread holds the mixer for 128 frames at a time, so the game waits for one such block at most when it
wants to change something. It keeps 1,024 frames (21 ms) ready in a ring of 4,096. CoreAudio's thread calls a C function of ours
(`@c_fn`), which copies out of the ring. It takes no lock and asks for no memory, held by `@budget(max_heap_allocs: 0)`. What is not there in time is
silence, and is counted (`SoundState.missed`). A block with 64 placed voices takes 99 us of the 2,667 it lasts, on a quiet MacBook Air M3. The two sides share two counters, each written by one of them, and nothing else.

**Proved without a sound**: the ring and the callback are called as the system calls them, through the C address, also with two threads at
once. The real output was opened with zeros only. **Not proved**: that it sounds right on a loudspeaker, that 21 ms are enough while a
game runs and the machine is warm, and what happens when headphones are plugged in while it plays.

| System | API | State |
|---|---|---|
| macOS | CoreAudio's default output unit, found at run time | Built |
| Linux | PipeWire, with ALSA as the fallback | Not built. `Speakers.System` fails with words, and a game goes on without sound |
| Windows | WASAPI | Not built |
| A browser | An `AudioContext` with a worklet that takes what each frame mixed, begun by the first click or key | Built: `Speakers.Page`. A page has no thread that could feed it, so the game's frame does, and 60 ms are kept ready, more after a miss |

**`Speakers.IfAny`** is what a game asks for: the machine's sound if it can be had, and nothing if not, with the reason in words, for a game goes on without it. It can
also open the device and give it zeros whatever is played, which is how the grey room was tried on a machine that has to stay silent: in 25
seconds of play at a load of 12 the output missed no frame (Apple M4). It does miss some if the mixer is held for long, so a game makes its sounds before it opens the device.

**The grey room uses it** (D-165, [`pkg/walk`](../../pkg/walk/README.md#what-is-heard)). It looks at the run after each tick and starts, moves and stops voices, all of them made in code.
A pause fades the whole out in a quarter of a second, holds the voices and lets them go on from there. Twenty seconds of a tape take a quarter of a second of one core of an M4, everything counted, which
is at most 33 us of the 2,667 that a block lasts.

**Files.** WAV is read and written. Streams are not built: a clip is whole in memory, 23 MB a minute in stereo. Which kind of file long music and
speech are to have is open. *FLAC* has a reader in Blood's own `flac` package (early in 0.0.25) and loses nothing, at about half the size of a
WAV. *Ogg Vorbis* is about a tenth of the size and loses a little; Blood has no reader for it, but Bones has one in Blood (MIT), which could be ported as the
mixer was. What decides is the size of a chapter's music and speech, and the time to decode several streams at once. Neither has been measured.

## 6. The director's console

Not built. The console may use Blood's `ui` package, even though it carries C and Objective-C for its hosts. It is a tool, not part of a shipped game. If it proves
awkward to host inside the game's window, the alternative is a small immediate-mode UI drawn by
our own renderer.

## 7. The machines

| Machine | What it is for |
|---|---|
| MacBook Air M3, 24 GB, macOS 27 | The **weakest target**. Every "it runs at 60" is measured here, warmed up. It has no fan |
| An Apple M4 | Some measurements in these chapters, and the check that two Apple chips draw the same bytes |
| x86-64 Linux: a Haswell i7-4700MQ, 16 GB, Intel HD 4600 | The other half of "the same bits": builds, tests, the world's hashes, pictures drawn in software. Never a target for speed or look |

What these cannot show:

- **Windows.** Nothing has been built or run there.
- **Linux graphics on a modern GPU.** HD 4600 offers Vulkan 1.2 through an old Mesa driver.
  Graphics correctness on Linux is tested with software rendering: `gfx` and `sense` draw through
  Vulkan on llvmpipe, and what `sense` reports as seen is held equal with Metal's by one hash. The
  pictures' own bytes differ between llvmpipe and Metal, and are the same on the M3 and the M4.
- **A pipeline archive for a chip that does not cook it.** An archive holds code for the GPU family it was
  cooked on and a minimum OS. Making one for another Apple chip (`metal-tt`) is untried.
- **Intel Macs and Apple chips before M1.** Not targets.

## 8. Cross-platform determinism

The simulation must give the same bits on Apple silicon and on x86-64. Three steps of the gate hold it
(`bits`, `world`, `play`): the tapes of `sim`, of the daemon and of the game image, each against the
recorded hashes of both kinds of machine, `hashes-macos-arm64.txt` and `hashes-linux-x86_64.txt`. So one
machine is enough to see that a change broke the bits, and both are needed to record new ones. The rules
that keep the bits equal are in [chapter 12, section 1](12-simulation-and-scripts.md).

## 9. What runs where

- **macOS on Apple silicon**: everything there is.
- **x86-64 Linux**: the simulation, the daemon, the MCP server, and pictures drawn off screen. Bare also runs in an X11 window with Mesa llvmpipe and `play --quiet`.
- **A browser**: the grey room, played (section 11). Run in one kind of browser only, on the M3.
- **Windows**: nothing yet.

## 10. A game that stands alone (`ship`)

Built for macOS as `pkg/ship` (D-148), with the grey room as its first user; how to use it, its rules and its
weak places are in [its README](../../pkg/ship/README.md).

- **One program and its packs.** The game half is linked in through the door it has as a hot image (`duniya_image`, D-126) and goes
  through the same checks; only the loading is gone. The half keeps the id of its sources, so a player's session can be played by the
  development build, and it does: same hashes, both ways.
- **What is left out is not there to be linked.** The program is built in a workspace put together of the packages it depends on. The
  daemon, the MCP server and the command line are refused by name.
- **A pack that is missing stops the program.** Nothing stands in for what was shipped.
- **A player's files** are in `~/Library/Application Support/IDENTIFIER` and nowhere else.
- **Proof without a window.** A shipped program can be asked to play a tape and to draw ticks of it. In a sandbox that refuses the
  checkout, `~/.blood`, other programs and the network, five tapes of the grey room (2,922 ticks) gave the development build's
  hashes, and two pictures its bytes (MacBook Air M3).
- **It is quit as every program of the Mac is.** Command-Q, the Dock and a log-out leave a note that the loop reads as a closed window
  (`pkg/host`), so the session is kept. The system never ends the program itself, and a key with Command never reaches the game.
- **Small, and not slower for it (D-155).** Data is packed, and the receipt gives the size by part. The grey room is 9.9 MB, 5.2 as a zip: 8.5 of program and 1.2 of clips. What is left to win is in the program: the graphics back
  ends of other systems, about a quarter of its code, which bgpu links because it picks one while the program runs; and the shader compiler, which prepared shaders would let stay out.
- **Not here:** prepared shaders (D-110), a signature that names its maker and Apple's notarisation,
  Windows and Linux.

## 11. A game in a browser (`page`)

Built as `pkg/page` (D-164), with the grey room as its first user; its rules, its weak places and which browsers can are in
[its README](../../pkg/page/README.md).

- **The same program.** What a game, its loop, its simulation and its renderers are made of is not changed for a page. Below them lie other layers:
  files in memory that were fetched, the page's clock, its console, and a canvas where `host` has a window. The game half is linked in, as in an app.
- **The same result.** The six tapes of the grey room, 5,804 ticks, end in the page with the native hashes, tick for tick, also those of the figure. So
  WebAssembly is a third kind of machine that gives the same bits. A session played in the page plays natively, too.
- **The same picture**, nearly. At 1920×1200 the page's deferred frame and the native one with the same upscale differ in 0.5 of 100 dots, nearly all by one
  of 255; 885 dots of 2.3 million by more than two at the worst of the two ticks that were compared.
- **JavaScript** is two files: bgpu's, and 173 lines of ours. The browser is told to refuse every other server.
- **A wait gives the turn back.** In a browser nothing can wait for the graphics chip and keep the turn. JSPI lets the program stand still meanwhile. A canvas's
  texture is gone after any wait, so a frame waits first and takes the texture last. This was the one fault of the port that a picture showed.
- **An error of the chip comes late**, some frames after what was wrong, and not to who asked. The page counts them, and the program looks at the count each frame.
- **bgpu 0.1.3 lets go of no frame that was shown** on a page, so each left a small object behind; `page.js` lets go of it when the next one comes.
- **Our own upscale** is what a page, and later Linux, has for MetalFX: one pass, history over time. [`gfx`](../../pkg/gfx/README.md) has its numbers.
- **Not here**: saving, and a phone that somebody held. A page was never seen by a person in a window: all of this was run with none.
