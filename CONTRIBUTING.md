# Working on Duniya

You need a Mac with Apple silicon and the Xcode Command Line Tools, or x86-64 Linux with `clang` and a Vulkan driver (Mesa's software one will do). Both need `git`, `curl` and Python 3. On Linux the Bare starter runs in an X11 window with Mesa llvmpipe. Building an app requires macOS.

## Build

```sh
git clone https://github.com/Belweave/duniya
cd duniya
sh tools/install/install.sh --dir .
export PATH="$PWD/bin:$HOME/.blood/bin:$PATH"
```

[The script](tools/install/install.sh) gets the two libraries under `vendor/`, gets the version of Blood that `workspace.blood` names if you do not have it, and builds `bin/duniya`. After a change, build it again:

```sh
blood build --release --export-rt duniya.main -o bin/duniya
```

## Test

```sh
blood test pkg/cmd           # one package
tools/check.sh --quick       # types, and the tests of the packages your change can have broken
tools/check.sh               # the gate: everything that must hold before a change goes in
```

The gate ends with a line that begins with `GREEN` or `RED`, names what it left out, and lists any step that printed `NOT RUN`. Independent steps run side by side through `tools/gate`, sharing a warmed starter image cache and one graphics lock (`DUNIYA_DRAW_LOCK`). `--only NAME` runs one step. The top of [the script](tools/check.sh) lists them all.

A change to what decides the world (`core`, `phys`, `sim`, `world`) needs the gate on an arm64 Mac **and** on x86-64 Linux. If you have only one of them, say so.

## Write

- [AGENTS.md](AGENTS.md) holds the rules. They are the same for people and for agents.
- Everything in the engine is Blood. Scripts around it are plain `sh` and Python without packages.
- Each package in [`pkg/`](pkg/) has a README that says what it does and how to run it.
- Words are short and plain. Many readers do not have English as their first language, and some are programs.

## Send

Open an issue before a large change, so that nobody works for nothing. Then open a pull request. Say what changed, the command that proves it and on which machine you ran it, and what you did not check. A new check comes with the fault you planted to see it fail.

A fault report is best as commands that anybody can run. [`tools/repros/`](tools/repros/) has examples: small programs that show a fault in Blood, bgpu or bbox3d and nothing else.

By sending a change you agree that it is under the [MIT licence](LICENSE).
