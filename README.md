<div align="center">

<img src="site/brand/basin.svg" alt="A landscape under a yellow sun, inside a drop of blood" width="104">

# duniya

**A game engine your agent can drive.**

For all kinds of games. 100% Blood 🩸

[Get started](#get-started) · [Drive it](#drive-it) · [What works today](docs/status.md) · [Docs](docs/README.md)

</div>

<img src="site/card.png" alt="The word duniya in marigold on blood red, over a small painted garden with a great red drop at its centre">

<p align="center"><sub>The garden is drawn for the website. <a href="#what-it-looks-like-today">What the engine draws today</a> is further down.</sub></p>

> [!WARNING]
> **Duniya is early pre-alpha.** Start with one of the small games below. The tools and file formats can still change.

Duniya is a game engine written entirely in [Blood](https://blood-lang.org). AI agents work it, through one program, and a few people direct them. *Duniya* (दुनिया, دنیا) is the everyday word for *world* in Hindi and Urdu.

- **Time is a tape.** The world steps sixty times a second, the same way every time. Rewind it, step forward again, and the state hash is the same. One tape of 10,000 ticks gave the same 100 of 100 hashes on an Apple M3 and on an Intel Linux machine.
- **Change the rule, keep the world.** `duniya swap` puts new game code into the running world and keeps its state. It took 505 ms at the median and 793 ms at worst on a MacBook Air M3 with other builds running. An overloaded machine took 1.0 to 1.4 seconds. ([How it was measured](docs/status.md).)
- **It can see what it did.** `duniya look` gives an agent a picture and a report counted from that picture's dots: what is seen, what is hidden, and behind what.
- **Every answer is a receipt.** It says what changed, what proves it, and what nobody has checked.
- **Said once.** Each command has one definition. The command line, the MCP tool and the guide are made from it.

## Get started
### Download a release

A [release](https://github.com/Belweave/duniya/releases) is ready to run on a Mac with Apple silicon and on Linux x86-64. The compiler for your games is in it (about 160 MB). On a Mac it wants the Xcode Command Line Tools, on Linux `clang`.

```sh
mkdir duniya-kit && cd duniya-kit
from=https://github.com/Belweave/duniya/releases/latest/download
kit=duniya-$(uname -s)-$(uname -m).tar.gz
curl -fL -O $from/$kit -O $from/$kit.sha256 -O $from/install.sh && sh install.sh
export PATH="$HOME/.duniya/bin:$PATH"
duniya doctor
duniya new my-game --like hop
cd my-game
./duniya load && ./duniya look
```

What is new in each: [CHANGELOG.md](CHANGELOG.md). A download is held against its checksum before anything is installed.

The installer leaves an existing `~/.duniya` alone. To remove the kit, move that folder to the trash. Your games stay in their own folders. To make a kit on the machine it will run on, run `tools/install/package.sh` in a [working checkout](CONTRIBUTING.md). The files appear in `out/ready`. The installer below builds from source, and gets what is newest.

### Build from source


Paste this into your coding agent:

```text
Set up Duniya from https://github.com/Belweave/duniya and read its skill.
```

Or run this in a terminal. [The script](tools/install/install.sh) is short, asks for no password, and is safe to run twice.

```sh
curl -fsSLO https://github.com/Belweave/duniya/raw/HEAD/tools/install/install.sh &&
  sh install.sh
```

| Platform | What works |
|---|---|
| macOS on Apple silicon | Everything there is. Needs the Xcode Command Line Tools |
| Linux x86-64 | The world, a game's rules, the daemon and the MCP server. Plain pictures by default. Set `DUNIYA_SLOW_LIGHT=1` before load for slow lighting. Bare runs in an X11 window with Mesa llvmpipe and `play --quiet`. No packaged app |

The installer fetches Blood 0.0.26 if you do not have it.

## Make a game of your own

```sh
cd duniya
bin/duniya new --list                # see the choices, including hop and bare
bin/duniya new ../my-game            # a yard at night: a walker, three lamps, a gate that opens
cd ../my-game
./duniya load && ./duniya look       # what the player sees, as a picture
./duniya play                        # and in a window, on a Mac: W A S D and the mouse, E at the gate
```

Try `bin/duniya new ../sky --like hop` to jump between islands, or `bin/duniya new ../one --bare` for one box and one key. The game lives in `game/src/`. Change one, then `./duniya swap`: the engine is not
built again, so a changed lamp is on a picture about a second later (0.9 s on an Apple M4). `./duniya app` makes an `.app` that needs none of this.
The folder's own `AGENTS.md` leads an agent, or you, from there: a door that opens, a lamp that flickers, a line of words, a sound.

## Drive it

```sh
cd duniya && export PATH="$PWD/bin:$PATH"

duniya load gym                      # a room, a ramp, five crates, a ball, a walker
duniya step 600                      # ten seconds
duniya look                          # open the picture it names
duniya rewind --to 300
duniya step 300                      # "same_as_first":true
```

The crates float toward the middle. That is the sample game, in [`game/src/game.blood`](game/src/game.blood). Change `FLOAT_AT` from `1.5` to `4.0`, then:

```sh
duniya swap
duniya step 600
duniya look
```

They now hang above the walls, and the world was never restarted.

**From an agent.** Give it the same commands over MCP, then ask for something in your own words.

```sh
claude mcp add duniya -- "$PWD/bin/duniya" mcp
```

[The five-minute drive](docs/drive.md) goes further, and [the skill](skills/duniya/SKILL.md) is what your agent reads.

## What it looks like today

<img src="site/engine/gym-1200-swapped.png" alt="A plain grey-walled room with a blue capsule on the floor. Crates and a ball hang in the air above the walls." width="560">

This is the engine's own picture of its test room, after the swap above.

**And what an agent can make with it.** This one had never used Duniya. It had one page of instructions and took 34 minutes; it was redrawn since with the engine's newer light. Every shape and texture is made in code, and the picture is the engine's own.

<img src="examples/ramen/ramen.jpg" alt="A small ramen stall at night, built like a model on a wooden table: paper lanterns under a striped awning, a lit sign, stools, a bicycle, and all of it mirrored in the wet street." width="800">

It is [`examples/ramen`](examples/ramen/). `examples/ramen/draw.sh` draws it again on a Mac, and a copy of the folder is a good start for a scene of your own. [Look round it in a browser](https://duniya.belweave.com/demos/), with a small whole game, [`examples/pump-house`](examples/pump-house/), and two other places.

**The engine's own test room to walk in**, on a Mac: `pkg/walk/tools/walk.sh` opens a window with a grey room, for keys and mouse or a gamepad. [Its page](pkg/walk/README.md) has the controls. It is a test box too.

## What is not there yet

Recorded sound, music and speech: what a game has is made by rule. A story: there is one grey scene, to show that play and scene join with no cut. Aiming, cover, and other people. Faces. Baked light. Motion of your own for the player's figure. Saves. Windows. [The whole list](docs/status.md#what-does-not) is with what works, each with the command that shows it.

Duniya is made for third-person story games, and not for open worlds. Multiplayer is not built yet; the engine is being kept ready for it.

## The repository

| Folder | What is in it |
|---|---|
| [`pkg/`](pkg/) | The engine, one package for each job |
| [`game/`](game/) | The sample game |
| [`examples/`](examples/) | A picture and a film with no game in them, the ramen stall; and three small whole games that share an engine and nothing else: the Pump House, seen over a shoulder on a night of rain; [Marble](examples/marble/), a glass ball on tables in the air at noon, with nobody in it; and [Ways](examples/ways/), a boat down a river that nobody drew. And [Wide](examples/wide/), a bird over 8 by 8 km that do not fit on the chip Four very small ones each show one thing: [Clock](examples/clock/) and [Bridge](examples/bridge/) many moving parts in few calls, [Hills](examples/hills/) and [Globe](examples/globe/) what it costs to remember a world |
| [`docs/`](docs/) | [What works today](docs/status.md), [decisions](docs/decisions.md), [design](docs/design/), [lessons](docs/lessons.md) |
| [`skills/duniya/`](skills/duniya/SKILL.md) | What an agent reads to set Duniya up and drive it |
| [`tools/`](tools/) | The gate, the installer, and small programs that reproduce faults we reported |
| [`site/`](site/README.md) | The website |
| [`vendor/`](vendor/) | bgpu and bbox3d, pure Blood libraries for the GPU and for physics |

**To work on Duniya**, person or agent, start with [CONTRIBUTING.md](CONTRIBUTING.md) and [AGENTS.md](AGENTS.md). `tools/check.sh` runs every check.

[MIT](LICENSE). Built by [Belweave](https://belweave.com).
