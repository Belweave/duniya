# duniya: the program

One program is the command line, the daemon and the MCP server. All three are thin loops over
the ONE registry of commands in `src/registry.blood` (decisions [D-118 and D-119](../../docs/decisions.md),
[chapter 11](../../docs/design/11-agent-interface.md)). The registry is written as two lists of the same commands: `duniya.commands`
runs them and needs every service; `duniya.listed` describes them and needs none, so the
guide, `describe`, the MCP tool list and `lint` are made in a shell with no daemon and no
layer provided. `lint` holds the two lists equal.

```
blood build --release --export-rt duniya.main -o bin/duniya
    # --release: a debug tick costs about 90 times a release tick
    # --export-rt: the program hosts the game's image, and the image finds Blood's runtime in the
    #              program that loaded it. Without it `load` and `swap` are refused in a project
    #              with a game (`game_refused`, stage load); everything else works.

duniya <command> [arguments] [--session NAME] [--json] [--host NAME]
duniya                      a short page: the first commands in order, and where the rest is
duniya <command> --help     that command's usage and arguments
duniya daemon               be the project's daemon, in this terminal
duniya mcp [--session NAME] be the project's MCP server, on standard input and output
```

The project is the nearest folder, from the current one upward, that holds a file named
`duniya.project`; with none, the folder the program is run in. `status` says which. Without
`--json` the answer is the receipt's text form, one screen; with it, the receipt as JSON. The
exit status is 0 when the command was done and 1 when it was refused. `--host` is not built:
it is refused with `host_not_built` and nothing is run here instead.

`--session` and `--host` are options every command takes, defined once as `daemon.Everywhere`
and put on every command's help, page and schema. The command line's own table of options is
generated from that struct's fields, plus `--json`, which only the command line has.

A command whose name has two parts may be typed as two words: `tape save FILE` is
`tape-save FILE`, `session new a` is `session-new a`. The two words win when together they name a command
unless the first is a process mode like `daemon`. `run FILE` runs a file of command lines; a saved tape is
replayed with `tape-run`.

**Help.** `duniya`, `duniya --help`, `duniya -h` and `duniya help` print one short page.
`duniya NAME --help`, `duniya NAME -h` and `duniya help NAME` print what
`duniya describe NAME --usage` prints. None of them starts a daemon, writes anything or needs
a project. No front answers help by itself: `duniya.helped` turns such a line into the line of
a command (`guide help`, or `describe NAME --usage`) before anything else reads it, so the
answer is that command's own receipt, with `--json` too. The words that ask are one table,
`duniya.help_words()`. A flag counts anywhere before a bare `--`, so `step 600 --help` is help
on `step` and steps nothing; to hand `-h` to a command as a value, write `--why=-h`. In a file
for `run` and over MCP these words mean nothing and are refused as they were.

A command's page is `duniya describe NAME` (the same text as `duniya guide NAME`), and its
definition as data is `duniya describe NAME --full`. A word that is no command is refused with
`unknown_command` and the up to three names nearest to it (`cmd`'s `Registry.nearest`).

**The repository's root is a project.** `duniya.project` stands there, so a command run
anywhere in the repository that needs a session starts a daemon for the repository itself,
with the game under `game/`, and writes under `.duniya/` at the root (git ignores it).
`guide`, `describe`, `status`, `lint` and `session-list` start nothing. The driving scripts
never work there: each makes a project of its own in a scratch folder and refuses to run if
that folder lies inside a project.

`caps: [.Fs, .Net, .Clock, .Env, .Process, .Stdio, .Scheduler]` and `ffi: Ffi {}`. The
first six because `main` needs them: the port file, the lock, tapes, pictures and metrics; the
Unix socket; the stamp on a receipt, the quiet limit, `probe` and `measure`; the machine's
name, `XDG_RUNTIME_DIR`, `DUNIYA_HOST` and `DUNIYA_QUIET_S`; starting the daemon, the
compiler and the rehearsal of a swap; the answer. `.Scheduler` is passed down to `phys` and
used by nothing here. `ffi` because `main` provides the loader of a game's image (`live`,
`api`) and the graphics device (`gfx`), which are foreign calls; the grants each dependency
gets are written out in `package.blood` and listed in `pkg/daemon/README.md`. This is the
only package that provides the host, and besides tests `main` is the only place that writes
`provide`.

## The first commands

| command | what it is | answered |
|---|---|---|
| `guide [TOPIC or WORDS]` | how to work here; every page is made from the commands' definitions. With words that are no topic: the page of [`docs/how`](../../docs/how/README.md), or the part of a reference, that answers them (`src/how.blood`): `duniya guide a door that needs a key` | here |
| `describe [COMMAND] [--usage] [--full] [--errors]` | one command's page, its short help, its definition as data, or every code | here |
| `status` | what runs for this project and why; starts nothing | by the daemon if one runs, else here |
| `session-new NAME`, `session-list`, `session-drop NAME` | the named sessions; a name that does not fit its grammar is refused with `bad_text` | by the daemon (`session-list` starts none) |
| `load`, `list`, `show`, `game-state`, `move`, `push`, `step`, `rewind`, `look`, `swap`, `tape-save`, `tape-run`, `probe`, `measure` | a session's world; each is described in `pkg/daemon/README.md` | by the daemon (`list` and `show` start one too: a session kept by an earlier daemon wakes on first use) |
| `doctor` | Check the pinned compiler, clang and starter files. Report the optional WebAssembly linker for pages. | here |
| `new FOLDER [--bare] [--like NAME] [--git]`, `new --list` | a folder with a small game of one's own: the yard of [`pkg/kit/starter`](../kit/README.md), or one of [`starters/`](../../starters/README.md); it writes over nothing | here |
| `play [--quiet] [--unseen FILE]` | that game in a window, a process of its own that takes edits; or the same loop with no window and no sound | here |
| `film [FILE] [--ticks N]`, `listen [--ticks N]` | the last ticks of a game's own place once more, as an .mp4 and as what they sound like | by the daemon |
| `app [--tape FILE]` | the game as an `.app` ([`pkg/ship`](../ship/README.md)), tried in an empty home | here |
| `run FILE [--rollback] [--outside]` | a file of command lines in one session, all of them or none | by the daemon |
| `count [--by N]` | TEST BOX: a counter in the session, to show sessions are separate | by the daemon |
| `lint` | the program held against its own rules | here |
| `call NAME ARGS` | any command by name, with its arguments as one JSON object (the object itself or its text); `daemon` and `mcp` are refused with `mode_only` | where NAME is |
| `daemon-stop [--why TEXT]` | ask the daemon to end | by the daemon if one runs, else here |
| `daemon`, `mcp` | the two ways of starting the program; calling one is refused with `mode_only` | here |

Each is one `pkg/cmd` definition, and nothing about it is written a second time: the verb, its
flags and help, the guide page, the MCP tool entry and the receipt all come from it.

## What starts a daemon

Where a command is answered follows from its `needs` row and the one table `duniya.places()`.
A command that needs only `duniya.Book` is answered in the process that was asked. One that
needs `daemon.Watch` or `daemon.Helm` is answered by the daemon when one runs and here when
none does. Only a command that needs a session's state (`daemon.Sessions`, `daemon.Counter`,
`daemon.WorldRead`, `daemon.Worlds`) starts a daemon, and the daemon's `status` then says
which command, which session and which front that was. So `guide`, `describe`, `status`,
`lint` and `session-list` never start one. `daemon.Files` and `std.sys.Clock` are placed
"here": by themselves they start nothing.

The first receipt a new daemon answers carries a note: that this call started it, its pid,
why, and that `daemon-stop` ends it. The guide's first page says the same in one paragraph.

## run

`run FILE` takes a file of command lines, written as on the command line without `duniya` and
without `--session`; blank lines and lines starting with `#` are skipped. Before anything
runs, every line is read and held against its command's definition: a line that cannot be
read, names another session or a host, is no command of a session's world, cannot be taken
back, or does not fit its command is `bad_script`, and nothing has run. A file may hold
`list`, `show`, `move`, `push`, `step`, `rewind`, `swap`, `look`, `tape-save`, `probe` and
`measure`; not `load` or `tape-run` (they cannot be taken back), not `count`,
`session-new`, `status` and the like (they are no commands of the world), and not `run`. At
most 500 lines. Then the lines run in order in the call's session. If one is refused,
the world is put back at the tick and in the state it had before the file, the refusal is
`line_refused` with the line's number and its own code, and the tape is as it was. With
`--rollback` the world is put back in any case and the receipt says what the lines did:
the tick and the hash they reached, and each line's own answer under `ran`. Putting back is a
rewind, and the receipt's hash is held against the one from before the file (`hash_differs`
if not, which would be a fault in the engine). A picture `look` wrote stays on disk.

Loops, conditions and values passed from one command to the next are not here: a file is plain
command lines, and a script in Blood over the command API is not built. The guide's page says so.

## A first session

```
duniya session-new a
duniya load gym --session a
duniya list --session a
duniya show gym/crate-1 --session a
duniya move gym/crate-1 --to 0,3,-4.5 --session a
duniya step 600 --session a            # the receipt says what moved, and the state hash at tick 600
duniya look --session a                # what can move, in two pictures under .duniya/looks/, and a report
duniya tape save tapes/a.tape --session a
duniya session-new b
duniya tape run tapes/a.tape --session b    # the same hash at the same tick
duniya rewind --to 150 --session a ; duniya step 150 --session a     # and the same hash again
duniya swap --session a                # in a project with a game: its sources as they are now
```

`tools/drive.sh` does exactly this against the built program and prints the hashes.

## Adding a command

Write it in its own package as `pkg/cmd` describes, with `@derive(cmd.Run, cmd.List)` on its
function, then add two lines here:

```blood
pub fn commands(mut t: cmd.Turn) needs { duniya.Book, daemon.Watch, /* ... */ std.sys.Clock } {
    Run_for_guide(mut t)
    // ...
    world.Run_for_spawn(mut t)      // to run it; the compiler asks for its services in the row above
}

pub fn listed(mut t: cmd.Turn) {
    List_for_guide(mut t)
    // ...
    world.List_for_spawn(mut t)     // to describe it; `duniya lint` refuses the program without this line
}
```

If it needs a service that is new, give the service a row in `places()` and a layer in
`main.blood`.

The MCP tool list is `mcpd.curated()` (`guide`, `describe`, `status`, `call`), then the
commands the guide's first page says to run first (`duniya.first_loop`, read from the `next`
of the page's definition), then `duniya.further_tools()`: `session-new` and `swap`, which a
client may want later and need not see first. The greeting names each command once: the first
ones, the tools for later, and the rest as the `call` that runs each.

Write every command line and every flag in a text (a doc line, a receipt, a refusal's `next`)
between backticks, as the command line has it: `` `load gym --replace` ``. The MCP side says
it as its client sends it (`pkg/cmd`, "One text, two ways of sending it"), and `lint` refuses
a text that could not be said so.

## lint

`duniya lint` holds the program against its own rules and refuses with `lint_failed`, naming
each fault and its rule.

| rule | a fault is |
|---|---|
| `verbs-from-registry` | a word the command line answers in a way of its own that is no command |
| `tools-from-registry` | an MCP tool with no command of that name, or whose description, schema or hints differ from what the command's definition generates |
| `guide-from-registry` | a guide line marked as generated that no definition produces, or a hand-written line that names a command, a flag, or anything in backticks |
| `registry-sound` | whatever `cmd`'s own `Registry.faults()` finds: an example that does not run, a `next` that names nothing |
| `lists-equal` | a command that only one of the two lists holds, or that the two describe differently (`Registry.differences`) |
| `options-kept-free` | a command with an argument spelled like one of the program's own options |
| `services-placed` | a command that needs a service `places()` does not name |
| `help-from-registry` | a word that asks for help and is also a command or an argument; a request for help that stands for a line no definition takes; a short page whose rows are not the first commands, in the order the MCP tools have them |
| `words-from-definitions` | a source line of a front that compares a value with a command's name or a special verb written out, or matches on one |
| `said-over-mcp` | a text of a definition, a page or a menu that a client sending JSON would still read in the command line's form |
| `lines-between-backticks` | a source line whose text spells a flag outside backticks, which no front could then say another way |
| `tools-made-in-one-place` | `mcp.Tool`, `mcp.Schema`, `mcp.Catalog.new` or `mcpd.Shown {` anywhere but `pkg/mcp/src/server.blood` |
| `how-pages` | a page of `docs/how`, `docs/from` or `docs/choose.md` that is longer than 59 lines, has a command's name, or is not the first that one of its own `Asked as:` words brings |
| `guide-made-in-one-place` | `duniya.Line {` or `duniya.Page {` anywhere but `pkg/cli/src/book.blood` |

How it knows a surface was generated: each front hands over what it really shows, as data.
The command line hands over its table of special verbs, the MCP side the tools read back out
of the very catalog it gives a client, the guide its pages line by line with each line marked
as made from a definition or written by hand, and `main` the registry of what it can run.
`lint` makes each of them again from the registry and compares.

The last four rules read the fronts' sources, when the project holds them (the engine's own
repository does: `pkg/cli/src`, `pkg/mcp/src` and the daemon's `serve.blood` and
`wire.blood`, tests left out). In any other project `lint` says under "not checked" that no
source file was read, and `sources_read` is 0. They are held by reading lines, not by the
compiler, so they have limits, and these are known: a word put together from pieces
(`"ver" + "sion"`), compared through a variable that was given the word on another line, or
found by its length and first letters gets past `words-from-definitions`; a command line
without a flag and without backticks gets past `lines-between-backticks`; and a tool or a
guide line made through a helper function that lives in the allowed file gets past the other
two. What they do stop is the plain case, a command answered in a front by an `if` on its
name, which is how a second definition starts. A front asks for a command's name with
`duniya.name_of<Command>()`.

### one.sh

`tools/one.sh` shows the same from the other side. In a scratch copy of the workspace it adds
one argument with one doc line to one command's struct (`show`, in
`pkg/daemon/src/world_commands.blood`), builds, and holds that the command line's help
(`describe show --usage`), the MCP tool's schema (read through `tools/mcp-client.py`) and the
guide's page all say the new argument with its doc line, that no other command's help, page
or tool changed, and that exactly one file of the copy differs from the repository. The last
line is `GREEN: ...` or `RED: ...`. It builds the program twice, about three minutes here.

## Checks

```
BLOOD_NO_VERDICT_CACHE=1 blood test pkg/cli pkg/daemon pkg/mcp pkg/world pkg/cmd
pkg/cli/tools/drive.sh      # builds, then a real session: a world loaded, changed, stepped, looked at, kept, replayed; run; MCP; a game swapped; stop; pgrep
pkg/cli/tools/same.sh       # builds, then replays a committed tape of 10,000 ticks and holds the hashes against other machines
pkg/cli/tools/rough.sh      # builds, then the port treated roughly; nothing may hang, crash or cross sessions
pkg/cli/tools/one.sh        # one definition changed in one place: the help, the MCP schema and the guide follow
python3 pkg/cli/tools/plant.py      # one planted fault for each rule and test; also pkg/daemon, pkg/mcp, pkg/world, pkg/cmd
```

The scripts work in a scratch folder, never in this repository: under `XDG_CACHE_HOME` when
it is set, else under `TMPDIR`, else under the system's temporary folder; never under
`~/.cache` by themselves. They end by showing that no `duniya` process of theirs is left and
remove the folder. They export `DUNIYA_HOST` as `tools/host.sh` says it, which is the name a
receipt gives the machine. They need Blood and Python's standard library and nothing else. `drive.sh` holds each typed result against the schema
`describe --full` gives for it, with a reader of its own for the few schema keywords these
schemas use; a keyword it does not know is a fault, so nothing passes unread.
`DUNIYA_BIN=path` makes a script drive that program instead of building one; a path that is
not absolute is taken from the folder the script was called in.
`tools/planting.py` is the one runner behind the four `plant.py` files (`pkg/cmd` has its own).
A plant of kind `lint` runs a program the table itself built from the sound sources, once, in
its scratch folder; whatever `bin/duniya` lies in the checkout is never used for it.
`drive.sh` also walks a cold agent's path over MCP: eight calls or fewer, each taken from the
greeting as printed.

### What drive.sh shows of `look` and `swap`

`look` on the command line: both pictures are PNG files under `.duniya/looks/`, the report
is a typed result, four looks by one daemon make its graphics device once (the daemon's log
says when), a look taken again from the report's `camera.again` gives the picture's hash
again, and a daemon that never looked made no device. Over MCP the answer holds the marked
picture as image content, and the bytes `tools/mcp-client.py` wrote are the bytes of the file
the receipt names. A second project whose daemon is started with no graphics driver to be
found answers by rays and says so.

A swap across two sessions: in a project that holds a scratch copy of `game/src` and `pkg/api/src`, two sessions
load the gym and step to tick 100, with a hash at every tick from 91, and agree. A constant
of the game is changed in the copy, and one session runs `duniya swap`. The receipt's whole
time is printed with the machine's name and its load, and held under 1,000 ms on the M3 only
(elsewhere the step is counted as not checked). The rows of the game's state are the same
number before and after and the hash of tick 100 is what it was; the hashes of ticks 91 to
100 are those of the session left alone, and every hash from 101 to 110 differs from it.
Then: a rewind to 90 and forward across the swap gives the twenty hashes of the first time;
a swap of sources that do not compile is refused at `build` with exit status 0 and changes
nothing; a swap that changes the state's type is `carried rows=N`; the tape is saved at tick
250; the daemon is stopped and started, and the session is made again to the hash it had;
the ticks across the first swap give the same hashes again; and the saved file, replayed in
a fresh session, ends on the hash it was saved with and on the image the last swap named.

### newer-blood.sh

`pkg/cli/tools/newer-blood.sh` puts a stand-in in front of the real `blood`: a newer one, which refuses an older pin unless `BLOOD_TOOLCHAIN` names
it. A game must load and take an edit all the same, a version that is not installed must be refused with the command that installs it, and what
somebody has set in `BLOOD_TOOLCHAIN` must stay. `BLOOD_TOOLCHAIN=local` uses the Blood that is there, whatever the pin. About ten seconds.

### who-moved.sh

`pkg/cli/tools/who-moved.sh` stacks two crates by the figure and steps two seconds, with nothing but the program's own
commands: with the project's game, where the answers must name the system that pushed them, and with the game left
out, where the stack must stand. It ends GREEN or RED. `DUNIYA_BIN=path` drives a program that is built already;
`DUNIYA_SHOW=1` prints every answer.

### made.sh

`pkg/cli/tools/made.sh` runs a game of its own (`tools/made-game/`) that throws boxes, balls and capsules into the gym and takes the
oldest away: seen by every command, the same after a rewind, from a tape and in the next daemon, swapped for one that keeps
fewer, and refused past the ceiling. The hash at tick 600 is written in it, so it says the same on every machine or is RED.
The two scripts share `answers.sh`.

### same.sh

`tapes/gym-10000.tape` is a recording made through `duniya` itself: 10,000 ticks on the gym
with 11 edits, the walker walked, turned and jumped, and long rests in which bodies fall
asleep. `same.sh` replays it twice, by two daemon processes, with a hash every 100 ticks;
goes back to tick 5000 in a session the second daemon made again from its kept tape; writes
`out/hashes-<host>.txt`; and holds that file against every other `out/hashes-*.txt`. `<host>`
is what `tools/host.sh` says. The last line is `GREEN: <host>` or `RED: ...` with the first
tick that differs. Commit the file it writes: it is what the other machines compare with.
`same.sh --record` makes the tape again from the recipe written in the script; do that only
when the gym changes, and then run it on every machine again.
