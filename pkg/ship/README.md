# ship

A finished game as one macOS `.app` that needs nothing of ours on the Mac it runs on ([D-148](../../docs/decisions.md)): no Duniya, no Blood, no checkout. The
game half that is a hot image while the game is made is linked into the program, under the same door and the same checks (D-126).
macOS on Apple silicon only.

```sh
python3 pkg/ship/tools/ship.py APP.json              # makes out/NAME.app and holds it to the rules below
python3 pkg/ship/tools/alone.py NAME.app FILE.tape   # plays a tape in it, in a sandbox, against the development build's FILE.log
tools/quiet.sh run python3 pkg/ship/tools/start.py NAME.app     # cold and warm starts, off screen
python3 pkg/ship/tools/plant.py [--bundle NAME.app]  # planted faults: in the sources, or in copies of a finished bundle
```

A game made by `duniya new` brings no program of its own: `duniya app` calls the tool on its `app.json`, and the engine's program for such games is built
([`pkg/stage/app`](../stage/app/src/app.blood)). Then `replay=` takes a tape file as `duniya tape-save` writes it and holds it to the hash in it.

The first user was the grey room: `pkg/walk/tools/ship.sh` runs all of it, and `pkg/walk/app/` is what a game has to bring.

## What a game brings

A folder with `app.json` (its keys are explained at the top of `tools/ship.py`), an icon, the credits of its packs, and a small
package whose `main` is the shipped program. That program is the game's own loop without what only making it needs. It

- depends on `game` (the tool puts the sources of `half` there) and on `ship`, and provides `ship.Linked`;
- finds `built.APP`, a `ship.Built` that the tool writes: name, identifier, version, and the id of the half's sources;
- starts its half with `play.start_on(setup, ship.half(built.APP)?)`: no file is loaded, and nothing can be swapped.

**Models** ([`props`](../props/README.md)): `"models": {"list": "models.txt", "credits": ["credits.txt"]}` names a list of a level's lines, whose GLB files lie beside it. The tool
puts the list and each file into the bundle and refuses one that is missing; `built.APP.models` is then true, and the program gives the list to its level, as `pkg/walk/app` does.

A game of one's own (`duniya new`) names its models in its level (`kit.model`), and nothing in `app.json`: the program that was built is asked for them (its word `models`), and each goes into the bundle under the path it has in the game's
folder. `credits.txt` beside a model must say whose it is, or no app is made.

**A game brings its own `identifier`**, under a domain that its maker owns, the other way round: `com.example.my-game`. The one in
`pkg/walk/app/app.json` is the grey room's and nobody else's. macOS knows a program by it: the player's folder, its shaders and what it was
allowed are kept under it, so two games with one identifier share them, and one that changes it leaves its players' files behind.
Its last part is the name of the program in the bundle.

**The icon** is one drawing of 1024 dots, made small. `icon_small`, if there is one, is the drawing for 32 dots and 16: fewer things, larger,
with its straight edges on multiples of 64. Look at both sizes: a line of 5 dots in 1024 is a tenth of a dot at 16.

| Name | What it is |
|---|---|
| `ship.half(b)` | the linked half as a `live.Image`; its id is the one the hot image of the same sources has |
| `ship.here(b)`, `ship.place(b, program, home)` | `Place`: `packs`, in the bundle; `saves`, the player's folder |
| `Place.pack(name)` | a pack, whole. One that is missing stops the program: nothing is put in its place |
| `Place.keep(name, bytes)` | writes a file of the player's, whole or not at all |
| `Journal.keep_session(..)` | `NAME.tape` and `NAME.log`, in the form `pkg/walk` writes and plays; `Journal.room`, set by the game, names the place it began in |
| `Journal.new(place)`, `say(line)` | what the program says: to the terminal, and to `run.txt`, for a double click has no terminal |
| `ship.asked(args)` | the words of a proof: `replay=TAPE`, `pictures=T,T`, `pad=FILE`, `first`. None opens a window. A double click gives none |

## Where a session goes

`~/Library/Application Support/IDENTIFIER/`: `session.tape` and `session.log` every 30 seconds and at the end, `run.txt` for the last
run. The nine plays before are kept beside it, `session-1` the latest and `session-9` the oldest (`PLAYS_KEPT`): a play moves them on when it writes for the
first time, so one that ends before that, or in which no tick was made, moves nothing. Never beside the program: a bundle is signed, and one that is written into is broken. With no `HOME` nothing is kept, and
`run.txt`'s absence is the only sign. To play a player's session where the game is made:

```sh
pkg/walk/tools/walk.sh --replay "$HOME/Library/Application Support/com.belweave.duniya.grey-room/session.tape"
```

## How it is built, and what it is held to

The tool copies the packages the program depends on, and no others, into a workspace in the temporary folder, without tests, and
builds there with `--release`. What was not copied cannot be linked, and it refuses to copy `daemon`, `cli`, `cmd`, `mcp`, `jsonrpc`,
`headless` and `sense`. Then a bundle is held to these rules, and one that breaks any is not left behind:

| Rule | Holds |
|---|---|
| `files` | exactly the files that were meant, and no links |
| `paths` | no file in it has `/Users/`, `/home/`, `/.blood`, `/private/`, `/Volumes/`, the checkout or the home in it. Blood keeps the places of its own traps as `pkg/x/src/y.blood:12`: names of our sources, not paths of this Mac |
| `making` | none of three words that are in `bin/duniya`: `--emit` of the compiler, `tools/list` of the MCP server, `.duniya/` of the daemon |
| `libraries` | only `/usr/lib` and `/System/Library`. Metal and AppKit are opened from the system while it runs, so `otool -L` shows only `libSystem` |
| `program`, `signature` | arm64; the ad hoc seal is whole |

`Notices.txt` has the licence of each project that was linked, what those carry inside, Blood's own, and each pack's credits. A
package without a licence or a pack without credits is refused.

`alone.py` runs the program with an empty home, `PATH=/usr/bin:/bin` and a sandbox that refuses every read under `/Users` but of the
bundle, that home and the tape; every write but into that home; every other program; and the network. It first tries that the
sandbox does refuse.

## Size and start

The grey room, Apple M3, macOS 27.0.1, Blood 0.0.25, 27 December 2026. `ship.py` prints the size by part each time:

| | Bytes |
|---|---|
| The program | 8,218,064: code 6,586,288, the tables that say where a stop happened 936,003 |
| The clips | 1,155,324 |
| Icon, notices, seal | 187,823 |
| All of the bundle | 9,561,211; as a zip 5,107,571 |

Since a level can bring models (D-167) the program is 0.9 MB larger, for the reader of GLB files and its decoders of PNG, JPEG and WebP: 10,175,072 on an Apple M4, where it was 9,268,800 the hour before.

`--opt=s` would make the program 1.6 MB smaller, and is not used: it is slower. In cycles, by turns with `--release` on a quiet machine,
medians of four runs, the tick took 15 per cent more, the search for a pose 14 and making a frame's list 26; with `--lto=full` 7, 10 and 4.

About a quarter of the code is what this program never uses: bgpu's back ends for Vulkan, Direct3D 12 and OpenGL and the writers of
their shaders. bgpu chooses its back end by a value while the program runs, in a `match` with an arm for each, so all of them are linked, and nothing `gfx`
can pass it changes that. `tools/repros/bgpu-unused-backends` measures it on the smallest program.

Start, load 3.8, medians of five (worst), first picture drawn off screen at 1440 by 900:

| | |
|---|---|
| Cold: an identifier this Mac has never seen | 611 ms (635) from start to end of the process; the program's own count to the picture 467 (495) |
| Warm: the same again | 87 ms (88); 75 (76) |

So 0.4 s of a cold start is the shaders, and it is not seconds because this room has few: in a trial, 208 pipelines took 3.6 s cold. Shader
libraries and an archive made ahead brought those to 0.03 s, and would make this cold start about as short as the warm one
(a guess). bgpu does not take them yet ([bgpu#10](https://github.com/Joseluk/bgpu/issues/10)). The window adds its own opening and one pass to show the picture: **not measured**. The bytes were in
memory and not read from the disk.

## What is weak

- **Quitting is proved without a window only.** Command-Q, the Dock's Quit and a log-out end the program as closing the window does, and the
  session is kept (`pkg/host`, "Quitting, and the menu"). A force-quit loses what was played since the last 30 seconds.
- **One session is kept**, the last: the next start writes over it.
- `blood check pkg` does not see a game's `app` folder: it is a package of the assembled workspace only. A change in `walk` that breaks it
  is found by `tools/check.sh --only ship`, which is also a step of `tools/check.sh --full`.
- `live` is linked for its `Image` and its `Live`; its compiler and its rehearsals are not in the program (`making`).
- The scratch folder and its build stores stay, for the next build's sake: `ship.py --clean`.
- The sandbox is `sandbox-exec`, which Apple has called deprecated for years. It worked on macOS 27.0.1.

## Giving it to a stranger's Mac

Not done by the tool. The seal is ad hoc: it says the bundle is whole and not who made it. On the Mac that made it, it
opens. A copy that comes to another Mac by the web or by mail is marked, and Gatekeeper refuses it; the person must allow it by hand
in System Settings, Privacy & Security. To open there with a plain double click it needs:

1. membership of the Apple Developer Program, paid by the year, in the name of a person or a company;
2. a Developer ID Application certificate, whose key lies in a keychain and never in the repository;
3. `codesign` with it, `--options runtime --timestamp`. With the hardened runtime and the ad hoc seal the grey room played its tape
   to the same hashes and drew the same two pictures, with no exception asked for; a window under it is not tried;
4. Apple's notarisation of a zip or disk image (`xcrun notarytool submit`, then `xcrun stapler staple`): the program is sent to Apple.

And whatever the way: a bundle identifier under a domain that is yours, and a Mac with another macOS to try it on. The program says
macOS 15.0 at least; it has run on 27.0.1 alone.
