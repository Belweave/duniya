# 11 — The agent interface

How Duniya is driven. This is the part of the engine that has no counterpart in the engines it learns
from, and the part most of the other chapters lean on. Sections 3 to 5 begin with the whole design and end
with what is built; [the status page](../status.md) has the short list.

## 1. The premise

An agent cannot see, hear or feel a game. Almost every false "done" comes from that: the tests pass while
the room looks like cardboard, or a bot "climbs" for two days while standing still. So the interface has
two jobs.

- Turn every **sense** into data that a command returns and a check can fail on.
- Turn every **action** into a command whose result carries its own proof.

## 2. One program

`duniya` is one file: command line, daemon, MCP server, viewer, guide. No installer, no runtime
to fetch. As built it is the command line, the daemon, the MCP server and the guide in one file of 16 MB,
and the only library it links is the system's own (release build, macOS on Apple silicon, December 2026).
There is no viewer in it.

```
duniya <verb> [args] [--session NAME] [--json] [--host NAME]
```

- Without `--json` the answer is one screen of text, written to be read by a model: dense, no
  decoration, and it always says how many rows were left out.
- With `--json` it is the receipt (section 5).
- `--host` is to reach a daemon on another machine. Not built: the program refuses it with `host_not_built`.
- Without `--session` a command is answered in the session `main`.

## 3. One typed definition per command (D-118)

A command is a Blood struct for its arguments and a function. The form, with a richer `look` than the one
that is built ([pkg/cmd](../../pkg/cmd/README.md) is the reference):

```blood
pub type Scale = f32 where self > 0.0 && self <= 1.0     // the range, written once

@derive(cmd.Arg, Copy, Eq)
pub enum Aov { Colour, Depth, Normals }

/// Take a picture of the world as a camera sees it.
@derive(cmd.Command)
@cmd.Command(area: .Look,
    when: "you changed something that can be seen",
    when_not: "you want to know what a thing is: use show",
    next: "judge pick",
    example: "look --aov depth --scale 0.25",
    errors: "no_camera: no camera has that name; busy (retry): the renderer is mid-frame")
pub struct Look {
    /// The camera to look through.
    camera: EntityRef = .Active,         // a type with a text form of its own
    /// The moment to look at.
    at: Moment = .Now,
    /// What to draw for each pixel.
    aov: Aov = .Colour,
    /// Several moments on one sheet, so that motion is judged in motion.
    @cmd.Command(most: 12)
    sheet: Vec<Moment>,                  // a list: the flag once for each item
    /// How much smaller than the full picture.
    @cmd.Command(unit: "fraction of full size")
    scale: Scale = 0.5f32,
}

/// The picture that was taken.
pub struct Looked { /// Where the picture is.
                    picture: str, /// Its width in pixels.
                    width: u32 }

@derive(cmd.Run, cmd.List)
pub fn look(a: Look) -> cmd.Did<Looked> needs { Gpu, Fs } fails { cmd.Refusal } { .. }

/// The registry that runs: one function. Its `needs` row is every command's together.
pub fn commands(mut t: cmd.Turn) needs { Gpu, Fs, World } {
    Run_for_look(mut t)
    Run_for_step(mut t)
}

/// The registry that only describes: the same commands, and it needs nothing.
pub fn listing(mut t: cmd.Turn) {
    List_for_look(mut t)
    List_for_step(mut t)
}
```

Why it has this form (each point was tried on Blood 0.0.24):

- **Two derives, one definition.** A derive on the struct sees doc comments, defaults, attributes
  and refinement rules. A derive on the function sees its `needs` row. Neither sees both, and a
  function takes no attribute with arguments. So the header sits on the struct and the function
  adds only its reach.
- **The registry is a function, not a list**, because a stored function cannot carry its own
  `needs` row. Each command keeps its row; the compiler refuses a registry that leaves a service out.
- **`next` and `errors` are one string each**: an attribute cannot hold a list. They are checked
  by a test (`Registry.faults()`), and an undeclared code reaches the caller as `undeclared_code`.
- **Hints need one small table per program** saying which services write. Which command holds
  which service still comes only from the `needs` rows; a service missing from the table is refused.
- **Field types**: `bool`, `str`, integers, `f32`, `f64`, enums without fields, `Option`, refined
  numbers, lists (`Vec<T>`), and any type with a text form of its own. Such a type (an entity, a
  moment) is written by hand in three functions; its own `from_text` is the only parser, JSON
  carries it as a string, and a text it refuses is `bad_text` with its grammar line on every surface.
- **A list is the flag once for each item** on the command line and an array in JSON; there is no
  comma form. How many it takes is an attribute (`least`, `most`), not part of the type, because
  0.0.24 refuses a refined `Vec`. So a call from Blood is not held to the count.
- **A result is typed.** A command returns `cmd.Did<R>`; the guide page, `describe` and an MCP
  `outputSchema` show `R`'s fields.
- **Describing needs no service.** `guide` and `describe` must work in a cold shell with no
  daemon and no GPU, and a function that calls every `Run_for_*` needs every service. So a
  second derive, `cmd.List`, writes a twin that records the same spec and calls nothing, and
  the program keeps two lists. One derive cannot write both for a function. **The two lists can
  drift, so `Registry.differences` must be empty: `lint` and the gate fail when it is not.**

From that one definition the derive produces:

| Surface | What is generated |
|---|---|
| Command line | Flags, help, completions |
| MCP | The tool or `call` entry, its JSON schema with ranges and units, and its read-only or destructive hints |
| A console for people (section 8, not built) | The same command, and a form with the right widgets |
| Blood API | `look(Look { .. })`: the function itself, used by scripts and tests |
| Guide | The command's page, its example, and its place in the menu |
| Tests | The example is run word for word; a guide that does not build fails the check |

The function's `needs` row is the command's permission list. `look` holds `Gpu` and `Fs` and so
cannot reach the network; nobody has to promise that, the compiler does. The MCP hints are
derived from the same row, so they cannot drift.

A definition also says `when`, `when_not`, `next`, `undo`, and `takes` (a measured duration with machine and
version, or the word "guess"). The same parameters, results and error codes stand on every surface, and
`describe --errors` lists the codes.

## 4. The loop

Commands are grouped by where they sit in the loop an agent actually runs. The tables show the whole design;
the last part of this section says which of it exists.

### Know

| Command | Answers |
|---|---|
| `guide [topic]` | How to work here. The first thing an agent reads. |
| `describe CMD [--full]` | Signature, units, defaults, result, one example. `--errors` lists every error code. |
| `status` | What is running, in which session, on which machine and version. |
| `list`, `find` | What is in the world; things matching a query. |
| `show THING` | Every value, its revision, and where it came from. |
| `kinds` | Every part and what fields it has. |
| `probe` | Limits and budgets, measured on this machine. |
| `why X` | The chain behind a pixel, a sound, a frame time or a value: this pixel ← this draw ← this mesh ← this GLB ← this Baku recipe. |

### Change

| Command | Does |
|---|---|
| `set`, `add`, `remove`, `move` | One change to placement. |
| `apply FILE` | A batch of changes, all or none. |
| `run FILE.blood` | A Blood script with the command API. Atomic; `--rollback` measures without keeping. |
| `undo`, `redo`, `snapshot`, `restore` | |

Every change is a numbered revision of the thing it touched. A change names the revision it
expects, and a stale one is refused with the current values. Two agents cannot silently overwrite
each other.

### Run

| Command | Does |
|---|---|
| `play` | The game in a window, for a person. |
| `sim --tape T --until MOMENT` | Headless, fixed step, faster than real time. |
| `step N`, `rewind N` | |
| `tape record`, `tape cut`, `tape splice` | Input as an editable asset. |
| `bot POLICY` | A scripted player. It reports what it did, in the simulation's own terms. |

A **moment** is a named point: a script signal, a task boundary, a labelled tick. Tests and
commands address moments by name, never by seconds, because the scene will grow.

### Look, listen, feel

| Command | Returns |
|---|---|
| `look` | A picture. Colour, depth, normals, ids, overdraw, lightmap density, motion vectors. `--sheet` puts several moments on one sheet so motion is judged in motion. `--around THING` is a turntable: front, side, behind. Built: a game's own place as the player sees it, lit, small, with full-size cuts (`--cut`) and what was counted of its light; a plain picture, a marked one with a numbered box round each thing, and a report that needs no eyes (below). Not built: normals, overdraw, lightmap density, motion vectors, `--sheet`, `--around`. |
| `pick X,Y` | The entity, mesh, material, triangle and texel under a pixel. Not built as a command. In `pkg/sense` a dot is answered with the thing's number and name, metres ahead and the colour (`seen.at(x, y)`), and no mesh, material, triangle or texel. |
| `listen` | Loudness (LUFS), true peak, gaps, a spectrogram picture, and the list of sound events with time, place and level at the listener. |
| `feel` | What the last ticks were in the player's hands: how strong at each side, each hum and knock by its name, the triggers, a picture against time. Not built, and to have another name: input-to-picture latency, camera response to a stick step, foot slide, time spent in hit stop. |
| `trace` | One frame taken apart: time per pass, draws, memory, late frames. |

Pictures come back with the file's path beside them. `listen` is to state each time that nobody has listened.

**What a look can tell without eyes** ([`pkg/sense`](../../pkg/sense/README.md); one hash of what is seen holds on Metal on an M3 and an M4, and on
llvmpipe, the software renderer, on x86-64 Linux):

- **For each named thing, one of six states**: `seen`, `partly-hidden`, `hidden`, `outside`,
  `too-small`, `not-drawn`. With it: how many dots show it, how many it would cover if it stood
  alone, its box and middle on the picture, how far it is, and for a covered thing up to three
  things that hide it.
- **For the picture, a verdict**: `ok`, `black`, `empty` or `flat`.
- **"Hidden by" names what is seen on the covered dots**: at each dot, the nearest thing.
  Something that stands between the two and is itself covered there is not named.
- **`not-drawn` is a fault to show.** The sums say a thing is in the open and the picture has
  none of it.
- **Not told**, and the report's `not_told` says so each time: which part of a thing is hidden;
  whether what is left can be made out (a grey thing before a grey wall is `seen`); the part
  outside the picture; cover by anything nearer than a centimetre and a five-hundredth of the
  distance; edges, to the dot. Exactly at the line between seen and partly hidden two chips may
  differ. Nobody has looked at the picture, and the first line of `not_told` always says that.
- **Views**: fit, above, front, side, from a place, behind a thing, an exact camera. A report's
  own camera text takes the same look again.
- **Cost** at 960 by 600 on a MacBook Air M3: 19 to 21 ms to make the device, 27 to 30 ms for the first
  look, 21 to 22 ms for each later one, of which 18 ms is reading the picture into the report
  and 2 to 4 ms is the chip. So the device is made once and kept. On llvmpipe a later look
  costs 124 ms and the first 254. With no chip at all, rays on the CPU give
  the same report in 65 to 67 ms, with a flat picture.

### Judge

| Command | Checks |
|---|---|
| `check` | It compiles; assets validate; scripts pass the model checker. |
| `lint` | Budgets (triangles, texture memory, lights, lightmap density), naming, anything missing. A missing value looks wrong on purpose. |
| `test` | Scenarios by named moment. `--plant` runs each check against a planted fault first and fails if the fault survives. |
| `measure` | Performance by protocol: the named machine, warmed to its throttled state, old and new interleaved, several rounds. Appends one line to `metrics/`. |
| `judge` | A picture against a reference: a path-traced frame of the same scene from Bloodshot, or an earlier approved picture. Returns difference numbers and a side-by-side for a looker. What Bloodshot 0.1.1 can be a reference for is in chapter 13, section 6: geometry, camera, base colour and roughness, but not brightness. |
| `qa` | Photosensitivity and picture health, and audio QA, through Bloodshot. |

### Keep

| Command | Does |
|---|---|
| `cook`, `bake`, `pack` | Sources to packs; lighting; a shippable set. |
| `bring FILE` | Takes in a file from anywhere (motion, model, sound, picture): copies it, reads it in Blood, says what is wrong with it, mends it by a recipe, records its source and licence (D-147, [chapter 17](17-bringing-your-own.md)). |
| `mocap FILM` | A film of one person to a clip on our skeleton: body points from the system's own Vision framework, a fit, feet planted and root cleaned, then the cooker. Keeps the film, the recipe and the `source` block (chapter 14, section 2). |
| `scan FILE` | A scanned object or surface (USDZ, OBJ) to a model: remesh, decimate, bake maps, export GLB through Baku, with its recipe and `source` block (D-144). |
| `export` | A signed application. Asks the person first. |
| `task` | A ledger of work: add, ready, claim, done. |
| `note` | The page of facts, each marked proved, read or guess. |

### What the program answers today

The tables above are the design; this is what exists (December 2026). `duniya guide` prints the same list,
made from the program itself. A command of two parts may be typed as two words (`tape save`, `session new`).

| In the tables above | What exists | How it differs |
|---|---|---|
| `guide`, `describe`, `status` | the same | `describe --full` gives the result's schema, `describe --errors` the codes. Answered without a daemon; they start none |
| `list`, `find`, `kinds` | `list` | names and places. `find` and `kinds` are not built |
| `show THING` | `show` | what it is, where, how it is turned, how fast it moves, and what the game's systems did to it in the last step. Not where a value came from |
| `probe` | `probe` | not limits and budgets: how fast the world steps in one short run that is then taken back, a snapshot's size, bodies awake |
| `set`, `add`, `remove`, `move` | `move`, `push` | an edit to the session's world, done at once and written into the tape with the next tick; a sleeping body is woken. Not a numbered revision of placement |
| `apply FILE`, `run FILE.blood` | `run FILE` | a file of command lines, all or nothing in one session. There is no form in Blood |
| `undo`, `redo`, `snapshot`, `restore` | `rewind` | `rewind N` or `--to TICK` goes back, and `step` comes forward along the kept tape. The four are not built |
| `sim --tape T --until MOMENT` | `tape-run FILE --until TICK --every N` | by tick, with state hashes; `--anew` plays the inputs on the game as it is now. Moments are not built |
| `step N`, `rewind N` | the same | `step` takes `--walk`, `--turn`, `--jump` and more as the player's input for those ticks, `--to` a place to walk to, and `--fresh` to leave the tape's future. It says what the game did apart from what physics did: which systems, to which things, how much |
| `tape record`, `tape cut`, `tape splice` | `tape-save FILE` | a session always records; `tape-save` writes it. Cut and splice are not built |
| `look` | `look` | above |
| not in the tables | `new FOLDER` | a folder with a small game of one's own, from `pkg/kit/starter`: its level, its light and what happens, which the engine asks its image for. Nothing is written over, and nothing of the engine is copied |
| `play` | `play` | the project's game in a window, in a process of its own; edits are taken while it is open. `--unseen FILE` goes through the same loop with no window and no sound |
| `look --sheet` for motion | `film FILE` | the last ticks again as an .mp4 with ffmpeg, and twelve of its pictures on one sheet. It also says what a frame of them takes the chip, and `TOO MUCH` when that is more than 60 a second have |
| `export` | `app` | an `.app` of the project's game, tried in an empty home; with `--tape` it must play it to the same hash. It is not signed for other Macs |
| not in the tables | `page` | the project's game as a folder for any web server, tried in a browser with no window before the answer says it plays; `--untried` where there is none. The size, the browser, how to look at it here |
| not in the tables | `words [NAME]` | what a game's own code can say (`pkg/kit`), read from its sources: all in a line each, or one with every field and its unit |
| `pick` | in `sense`, no command | above |
| `lint` | `lint` | holds the program against its own rules: every surface made from the registry, the two lists equal. No budgets |
| `measure` | `measure` | how fast the world steps: one round to warm, 3 to 15 measured, median and worst, one line under `metrics/`. Not the frame, a throttled machine, or old against new |
| `listen` | `listen --ticks N` | the last ticks of a game's own place again: loudness, true peak, what is wrong, a picture, and each sound that began with its tick and its level at the ears. The grey room has the same as `pkg/walk/tools/walk.sh --listen FILE.tape` |
| `feel` | `feel --ticks N` | the last ticks again, mixed as the window mixes them: mean, peak and the share over 0.2 of each side, a line for each name, what wears on a hand, a picture. No pad is asked and nobody has felt it, and it says so |
| `bot`, `trace`, `why`, `check`, `test`, `judge`, `qa`, `cook`, `bake`, `pack`, `bring`, `mocap`, `scan`, `task`, `note` | not built | the gate is the script `tools/check.sh` |
| sessions (section 6) | `session-new`, `session-list`, `session-drop`, `daemon-stop`, `daemon`, `mcp` | three commands, not one with sub-verbs |
| not in the tables | `load [LEVEL]` | with no name the place of the project's own game, a plain value in its code (`pkg/kit`); `gym` is the engine's test room, a Blood function in `pkg/world`. `--without-game` leaves the project's game out of that world |
| not in the tables | `call NAME ARGS` | any command by name, its arguments as one JSON object |
| not in the tables | `swap` | new game code into the running world (chapter 10, section 9). A changed light, shader, picture or sound is taken with it, and the answer names each part as new or the same. A changed level cannot be: the place is begun anew with the player where they stood, and the answer says so |
| not in the tables | `count` | a test box, and its help says so |

Every command reports `takes: guess`: no command's own duration has been measured.

## 5. Receipts

Every command, on every surface, answers with the same envelope:

```json
{
  "ok": true,
  "given":   { "camera": "active", "at": "moment:door-open", "aov": "colour" },
  "changed": [ { "thing": "hall/lamp-desk", "from": 14, "to": 15 } ],
  "proof":   [ { "kind": "picture", "path": "out/look/0412.png", "hash": "b3:91c2…" } ],
  "not_checked": [ "nobody has looked at this picture", "sound was not rendered" ],
  "next":    [ "judge", "pick" ],
  "took_us": 212000, "machine": "macos-arm64", "version": "0.1.0+blood0.0.26"
}
```

As built the envelope also names its `command`, and a refusal carries `command`, `took_us`, `machine` and
`version` as well. `machine` is never the machine's network name, which often holds a person's.

A refusal has a code, what was wrong, why, and what to do next:

```json
{ "ok": false, "error": { "code": "stale_revision",
  "what": "hall/lamp-desk is at revision 15, you sent 14",
  "next": "duniya show hall/lamp-desk, then send again", "retry": true } }
```

Three rules make receipts worth having.

- **`given` echoes what the command actually used**, defaults included. A silent default gives pictures that
  look nearly right.
- **`not_checked` is never empty by omission.** If no sense was applied, it says so.
- **`task done` refuses** a task whose kind requires receipts it does not have. A visual task needs
  a `look` and a `judge`. A performance claim needs a `measure` on the weakest machine. A check needs a
  planted-fault run. So the rules of the house stop being a page and become a gate. (Not built.)

## 6. The daemon and sessions (D-119)

The daemon is the engine with its command port open. The window, when there is one, is the same
process. Starting it warms the world and the shaders once; commands after that are milliseconds.
(Measured for a look: 21 ms with the device kept, about 50 ms with one made for it; section 4.)

- **One daemon per project per machine.** `duniya` starts it on first use; `status` says why it is running.
- **Sessions.** `--session NAME` gives an isolated world with a tape of its own, so several agents work on one
  project without touching each other. In the design a session has its own revisions over shared packs, and
  merging one back is `apply`, with conflicts refused; that part is not built.
- **As built.** `session-new NAME`, `session-list` and `session-drop NAME` are
  three commands, because one command with a sub-verb would have one schema, one set of hints and
  one `undo` for three different things. A command sent to a session that does not exist is
  refused with `no_session` and the list of those that do; none is made on the way. The port is a
  Unix socket, mode 0600, found through `<project>/.duniya/daemon`; one daemon per project is
  kept by a kernel lock, so a stale port file after `kill -9` is reported and replaced.
  `status`, `guide`, `describe` and `lint` are answered without a daemon and never start one:
  where a command is answered follows from its `needs` row. A command's reach is shown in name
  order, because the order the compiler hands the row over in depends on what was built before
  (blood#8538). A session holds a world, its tape and its rewind; every command takes
  `--session`, through MCP and through `call` too.
- **The project** is the nearest folder upward that holds `duniya.project`; with none, the
  current folder. Built: `status` says which of the two it was.
- **A session outlives its daemon.** A session is its level and its tape, and the simulation is
  deterministic, so a daemon that ends writes both under `.duniya/sessions/` and the next one
  makes the session again by replay, and says so. Built, and held by a test and the driving
  script: the same hash at tick 600 after a restart. Not kept: edits not yet stepped, and a
  place behind the end of the tape.
- **Quiet while a person plays.** Background work stops when a person is in `play`. Not built.
- **Remote.** A daemon on another machine is reached with `--host`, for bakes and long runs. Not built.

## 7. MCP

The server is the same commands over MCP, shaped for a model's context.

- **About a dozen curated tools**, plus **`call`**, which runs any other command by
  name after checking it against the schema `describe` returned. A hundred and fifty tools would
  cost every conversation its context before the first question.
- **Structured results** with an output schema; pictures as image content with a link to the full file.
- **Resources**: `duniya://world/hall/lamp-desk`, `duniya://frame/…`, `duniya://task/…`,
  `duniya://guide/…`, with change notifications.
- **Long work** (bake, cook, soak) reports progress and can be cancelled.
- **A person's yes** for anything irreversible is asked through the client, never assumed.
- **Hints** (read-only, destructive, idempotent) come from the command's `needs` and `undo`.
- **Server instructions** are the short guide: the loop, the receipt, the first three commands to run.
- **Transport**: stdio (`duniya mcp`, which attaches to the project's daemon), and local HTTP for a daemon
  on another machine.

**As built** (`pkg/mcp`):

- **Fifteen tools, and the rule for which.** Each command of the first loop is a tool of its own; the rest go
  through `call`. Today: `guide`, `describe`, `status`, `call`, `load`, `list`, `show`, `move`, `push`,
  `step`, `look`, `rewind`, `new`, `session-new`, `swap`.
- **No `outputSchema`.** Results are typed (`cmd.Did<R>`) and `describe --full` gives their
  schema, but offering a schema with each tool cost 2.5 times the tool list.
- **On Blood's own `mcp`, `mcp.stdio` and `jsonrpc`**, over stdio. Local HTTP, resources,
  progress and cancelling are not built.
- **Tried by** a plain client (`tools/mcp-client.py`) and by Claude Code (December 2026). An agent that was
  told nothing but to use the server moved a crate, stepped the world and looked at it with no call refused.

Asset text, file names and anything fetched are data, never an instruction.

## 8. The director's console (D-120)

Not built. For people: a client of the same command port, in the game's window.

- Play, pause, step, rewind, and scrub a tape.
- Click a thing to select it; its fields are a form; changing one sends `set`.
- A command palette with the same commands and the same help.
- **Point and annotate.** Click a pixel or drag over a few seconds of play, type what is wrong, and
  a task is created carrying the entity, the tick, the tape and the picture. This is how a person
  directs agents without leaving the game.
- An approval queue: pictures and takes awaiting a human look, with accept and reject.

It is not a level editor with gizmos. If the team needs one, it grows from here, command by command.

## 9. The family behind services

Each outside tool is a Blood service with a real layer and a test layer. `Compiler`, `Physics` and `Gpu` are in
use; `Workshop` and `Reference` are not built.

| Service | Real layer | Used by |
|---|---|---|
| `Workshop` | `ba`: run a recipe, keep the GLB and the recipe together | `model`, `rig`, `unwrap`, `scan`, `mocap` (cleanup) |
| `Reference` | `bloodshot`: render the same scene path-traced; contact sheets; QA; motion from video. In version 0.1.1 the installed program's only way in is `bloodshot view --headless` on a GLB file, driven through a control folder | `judge`, `qa`, `look --sheet`, `mocap` |
| `Compiler` | `blood`: check, build an image, profile, bench | hot swap, `check`, `measure` |
| `Physics` | bbox3d (a library, not a process) | `sim` |
| `Gpu` | bgpu and the Metal side door | `gfx`, `bake`, `sense` |

Tests provide a stand-in for each, so the whole engine runs with no window and no graphics chip. As built:
`gfx.Gpu.TestBox` is the `Gpu` with no chip, `sense.look_by_rays` reports with none, and on Linux without a
graphics chip real pictures are drawn by llvmpipe.

## 10. What makes this more than a wrapper

Four things here come from Blood and would be hard elsewhere.

1. **Permissions are types.** A command's reach is its `needs` row, checked by the compiler.
2. **Schemas are types.** Refinement types put ranges and units into the JSON schema, the help
   text and the refusal message from one line of source.
3. **The whole engine has a deterministic double.** Clock, input, files, GPU and family tools are
   services with test layers, so a scenario is a pure function of pack and tape.
4. **Scripts can be model-checked.** Because a running script is data with a finite state
   (chapter 12), `check` is to ask whether a task can deadlock or a door can be left locked for good.
