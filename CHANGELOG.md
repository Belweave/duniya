# Changes

Every public version of Duniya, the newest first. Downloads are on the [releases page](https://github.com/Belweave/duniya/releases).

**How the numbers go.** Until 1.0 a version is `0.MINOR.PATCH`. The last number goes up when things are mended. The middle number goes up when the engine can do something new, and also when a game may have to change something, when tapes of before no longer play, or when the engine moves to another Blood. `duniya doctor` says which version you have, with the Blood it was built for: `0.2.0+blood0.0.28`.

## 0.2.0, 31 December 2026

Built for Blood 0.0.28.

**What is new**

- **Light that bounces, traced live**, on a Mac whose chip has ray queries: `fine: kit.Fine { bounce: .At60 }` or `.At30`. Off unless a game asks. See [Light](docs/design/18-light.md).
- **The bounce for less time, and mirrors that see the room**: `bounce_half` and `mirrored_room` in `kit.Fine`. Both are off unless a game asks.
- **Two new examples**, in the source and not in the download: [the range](examples/range/README.md), a concrete room to look at light in, and [the wet lane](examples/wet-lane/README.md), a lane at wet dusk and an open workshop to walk through. Its scans and models are CC0, each with its maker's name.
- A cover of a piece may be a JPEG.

**What is mended**

- A large place no longer ends the game when more stands in it than the chip's list holds. What found no room is left out, and its maker is told.
- A world that was taken back with `rewind` wakes at the tick where it stood, also after its daemon went to sleep. Before, it woke at the end of its tape.
- Two `duniya app` at the same moment wait for each other. Before, both could fail.
- `duniya app` and `duniya page` work from the download too. Before, they wanted a checkout.
- The Mac download is signed, and Apple has checked it. The apps that you make with it are not: that wants an account of your own with Apple.

**What is gone**

- The old examples, the grey test room, the starters Marble and Ways, and the packages `script` and `walk`. A game that names `script` in its `package.blood` must do without it. `duniya new --list` has what one begins from.

**Coming from 0.1.0**

- Run `duniya daemon-stop` in each project first. The installer leaves an existing `~/.duniya` alone, so move that folder aside, then install. Load each game again: it is built anew for the new Blood.
- The worlds recorded for the engine's own tests come out with the same hashes as before.

**What to know first.** This is still early pre-alpha.

- Bounced light works only on Metal with ray queries. Elsewhere the ordinary picture is drawn. Narrow gaps stay black, and glass, cut-out leaves and figures throw no light on.
- A daemon that had run for an hour once drew a `look` without the bounce. Run `duniya daemon-stop` before a picture that matters. The cause is not known.
- The wet lane takes 21 to 25 ms a frame at the median on an Apple M4 at 1920 × 1200, and about 40 ms in one frame of a hundred. Nobody has listened to its sound.
- On Linux pictures are plain by default, and there is no packaged app. The iPhone app has run on Apple's simulator and on no phone. There is no Windows.

What works, and how that was checked: [docs/status.md](docs/status.md).

## 0.1.0, 30 December 2026

No longer offered. Use 0.2.0.

The first version with a number. Built for Blood 0.0.26.

- **A finished game becomes a web page on Linux too**, with Ubuntu's own linker (`duniya page`).
- **What a player sets is there in the next play**: loudness by groups of the game's own, preferences and records, in the app and in a browser.
- **[Thirty-four short pages](docs/how/README.md) say how**: a door that needs a key, a boss, a menu, two on one sofa.
- **Six games to begin from**: a yard at night, a bare one, Hop, Cards, Marble and a river (`duniya new --list`).
- Tracks, rivers and streets from a number and a few wishes; somebody who plays against you; motors heard part by part; open water that breaks on a beach; ground and plants larger than the chip; FBX beside GLB; people with faces; things made by small programs; what a hand feels in a pad.

**What to know first.** This is early pre-alpha. On Linux there is no packaged app, and pictures are plain by default. The iPhone app has run on Apple's simulator and on no phone. What works, and how that was checked: [docs/status.md](docs/status.md).
