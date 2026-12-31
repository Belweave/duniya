# Setting up Duniya

**It needs** a Mac with Apple silicon, Apple's command line tools, `git` and `curl`. The world, the daemon and the MCP server also run on x86-64 Linux. The Bare starter can open an X11 window with Mesa llvmpipe and `play --quiet`. The lit picture is drawn there only when asked for, in some seconds (`DUNIYA_SLOW_LIGHT=1`, set before the first command).

**Ask the person first.** This downloads a compiler into `~/.blood` (if the pinned one is missing) and builds for some minutes. Say where the source will go. Read the script before you run it:

```sh
curl -fsSLO https://github.com/Belweave/duniya/raw/HEAD/tools/install/install.sh
less install.sh
sh install.sh --dir ~/duniya
```

It asks for no password and edits no shell file. Running it again updates a clean copy and leaves a changed one alone.

By hand, in a copy of the source:

```sh
tools/vendor.sh --get                # the two libraries, and our patches on them: without those the build is refused
blood pkg fetch
mkdir -p bin && blood build --release --export-rt duniya.main -o bin/duniya
```

Leave out `--export-rt` and `swap` will not work. The Blood version is the one named in `workspace.blood`. Do not change it.

**Check it**, and show the person the picture:

```sh
cd ~/duniya && export PATH="$PWD/bin:$PATH"
duniya status
duniya load gym && duniya step 600 && duniya look
```

**Then make a game**: `bin/duniya new ../my-game`, and go on in that folder by its `AGENTS.md`.

**Give it to an agent.** Any MCP client can start it with the command `bin/duniya mcp`, run in the project's folder. In Claude Code:

```sh
claude mcp add duniya -- "$PWD/bin/duniya" mcp
```

`claude mcp remove duniya` takes it out. To keep this skill at hand, link its folder into your agent's skills folder:

```sh
mkdir -p ~/.claude/skills && ln -s "$PWD/skills/duniya" ~/.claude/skills/duniya
```
