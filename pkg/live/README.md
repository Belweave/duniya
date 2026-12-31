# live

The host's side of hot swap ([D-126](../../docs/decisions.md)). It builds a game image from `game/` and `pkg/api`, loads
it, rehearses it in a second process, and swaps it in at a tick boundary: the state kept in
place when its type did not change, carried over as text when it did. Any failure leaves the
old image and the old state running and says why, in a `Receipt`.

The host never names the game's state type. It holds an `Image` (a door's address and its
card) and the number of a `std.hot` box.

## Prove it

```sh
BLOOD_NO_VERDICT_CACHE=1 blood test pkg/api pkg/live   # read the counts line
pkg/live/tools/try.sh                # every case end to end, then the times; about a minute
pkg/live/tools/try.sh --plant NAME   # one fault in; exactly the case named for it must be RED
python3 pkg/live/tools/plant.py      # every fault, each caught by its test or its case
```

`try.sh` prints one `key: claim: yes` or `: NO   <-- what was found` line per case and ends
`GREEN: every case held` or `RED: did not hold: keys`. Plants that name a case:
`wrong-tick` (constant), `no-rows` (column), `no-names` (name), `no-rehearsal` (trap),
`half` (snapshot), `shape` (wire), `no-shapes` (definition). Its scratch is outside the
checkout, under the system's temporary folder, and is removed at the end.

## What it may reach, and why

`package.blood`: `caps: [.Fs, .Process, .Clock, .Stdio, .Env]`, `ffi` symbols
`dlopen`, `dlsym`, `@indirect`, `live_*`; the dependency `api` with `allow_ffi: true`.

| | reason |
|---|---|
| `.Fs` | copy the sources into the image's own package; write the copy of the state a rehearsal runs on; read what the compiler and the rehearsal said |
| `.Process` | run the compiler and the rehearsal as second processes, and stop them; a program's own path, to rehearse with itself |
| `.Clock` | only `live.standin.main` and the tests read the clock or sleep. No function of the library does: each takes the time as a value (`now: u64`) or the caller's clock as a closure. The gate forbids `std.perf` under `pkg/`, and nothing here needs it |
| `.Stdio` | a rehearsal says its verdict on its standard output; the stand-in host prints its run |
| `.Env` | `provide { std.sys.Host }` in the stand-in host's `main` and in tests includes the environment, and the tests read `TMPDIR` for their scratch. The library reads no variable |
| `dlopen`, `dlsym` | load an image and find its door. There is no `dlclose`: an image is never unloaded |
| `@indirect` | call the door by its address (`api.Ask`) |
| `live_*` | the C functions of the stand-in host (`live_standin_world`) and of the tests' doors |
| `allow_ffi` on `api` | `api` holds the call by address between host and image |
| `program/`, a package of its own | the stand-in host. Its `main` opens `std.Unsafe`, which only a program's `main` may, and a package that others depend on holds no program (Blood 0.0.26) |

## The tick loop a host writes

`program/src/standin.blood` is the whole pattern in one file. In short:

```blood
let reload = live.Reload.new(live.Plan {
    sources: live.Sources { api: "pkg/api/src", game: "game/src", scratch, toolchain: "0.0.26" },
    rehearser: [std.sys.Process.self_path()?],      // this program, see "The rehearsal"
    rehearse_ticks: 30,
})
let built = reload.first { => std.sys.Clock.now() }?         // the first image, waited for
let l = live.start(live.open(built.image)?, seed, live.offer([api.World_shape()]), hands)?
while running {
    // ---- tick boundary
    if sources_changed { reload.edited(l, edited_at, now) }            // starts the compiler
    if reload.poll(l, now) { => pack_host_half() } is .Some(r) { say(r.line()) }  // refused
    if reload.ready() {
        let r = reload.swap(mut l, now) { => std.sys.Clock.now() }     // THE swap
        if r.taken() { pending = .Some(r) } else { say(r.line()) }
    }
    // ---- the tick
    l.run()                   // the game's first systems, in order: api.GO, or the code that stopped the tick
    step_host_half()          // physics and everything that reaches outside
    l.run_after()             // the game's systems after physics
    if pending is .Some(r) { r.live(now); say(r.line()) }    // stall and edit-to-live
}
reload.close()
```

`poll` and `ready` never wait: the compiler and the rehearsal run beside the loop.

## Names

### Building (`make.blood`, `job.blood`)

| name | what it is | example |
|---|---|---|
| `live.Sources` | where an image comes from and where it is made: `api`, `game`, `scratch`, `toolchain`, `entry = "game.door"`, `blood = "blood"` | `live.Sources { api, game, scratch, toolchain: "0.0.26" }` |
| `live.told(toolchain, argv)` | the words that start the compiler with its version in `BLOOD_TOOLCHAIN`, so that a newer default on the machine does not refuse the game; what somebody has set there stays | `Build.start` and `Build.to` use it: a host need not |
| `Sources.package()`, `Sources.image(k)` | the copy's folder; the file of generation `k` (a new file every time) | `s.image(2) == "<scratch>/gen-2.dylib"` (`.so` on Linux) |
| `Sources.kept`, `Sources.id()`, `Sources.target(k)` | with `kept` naming a folder, every image is built to `<kept>/<id><suffix>` instead, where the id is a hash of everything the image is assembled from (manifest, entry, every source file by name and bytes): the same on every machine, and sources built before are not built again | `s.id()? == "92f6f840903a5e70"` |
| `live.image_suffix()`, `live.kept_file(folder, id)`, `live.id_of(path)` | `.dylib` or `.so` by the system; the file of a kept image; the id in a kept file's name | `live.open(live.kept_file(kept, id))?` |
| `Sources.beside` | the engine packages the game uses besides `api`, each with its name and the folder of its sources: copied to `src/NAME` of the image and counted in its id. Only packages that are granted nothing, and all of what they depend on. Empty: the id is what it was before this field was there | `beside: [live.Beside { name: "script", from: "pkg/script/src" }]` |
| `Sources.named(message)` | a message about the copy with the copy's paths turned back into the real folders | `src/game/game.blood:90` becomes `<game>/game.blood:90` |
| `live.assemble(s)` | copies the non-test sources into the image's package and writes its manifest; answers how many files changed | `live.assemble(s)?` |
| `live.manifest(toolchain)` | the manifest of the image's package: no dependency, `caps: []` | |
| `live.Build` | a build on its way: `Build.start(s, k, now)`, `.done()`, `.end(now) -> Built`, `.wait(clock) -> Built`, `.stop()` | `blood build game.door --release --emit dylib -o gen-k.dylib`; `--dev --opt 2` for a swap, no `--state-type` |
| `live.Built` | `ok`, `image`, `message` (the compiler's words), `ns` | a failed build: `ok == false`, the old image runs on |
| `live.Job` | a second process that is never waited for: `Job.start(argv, cwd, log)`, `.done()`, `.end() -> Ended`, `.stop()` | its output goes to the file `log` |
| `live.Ended`, `live.SIGNALLED` | exit code and words; `SIGNALLED + n` for signal `n`; 101 is a Blood trap | |
| `live.Failed` | why a step that reaches outside could not be done | `Failed { why: "blood could not be started: .." }` |

`scratch` must not lie inside a member of the engine workspace: Blood loads every `.blood`
file under a member's folder as that member's source. The image's package is safe there (a
folder with its own `package.blood` is skipped) but loose copies are not.

### Loading and running (`image.blood`, `swap.blood`)

| name | what it is | example |
|---|---|---|
| `live.Loader` | `dlopen` and `dlsym`; the program's `main` provides it | `provide { live.Loader, api.Ask } { .. }` |
| `live.open(path)` | loads an image and reads its card; refuses a wrong door version first | `live.open(built.image)?` |
| `live.Image` | `path`, `door`, `card`; `Image.at(door, path)` for a door that is no file (tests); `.call(name, state, arg, hands)` looks the name up every time; `.at_slot(..)` | `im.call("probe.bodies", l.state, 3, l.hands)?` |
| `live.offer(services)` | what a host offers and asks: its services' shapes and the eleven `game.*` entries | `live.offer([api.World_shape()])` |
| `live.start(im, seed, offer, hands)` | a fresh game on an image | `-> Live` |
| `live.start_from(im, text, rows, offer, hands)` | a game from a state written as text, with the checks of a swap; what a rehearsal does | |
| `live.Live` | a running game half: `image`, `state` (its box), `offer`, `hands`, `generation` | |
| `Live.run()` | a tick's first call, before physics: the systems in order until one stops. `api.GO`, a game's own stop code, or `api.STOP_NOT_RUN` | `let code = l.run()` |
| `Live.run_after()` | its second call, after physics: the systems of `api.Half.after`, under the same rules | `let code = l.run_after()` |
| `Live.phase()` | both, one after the other, as a yes or no: for a host with no physics between them | `if !l.phase() { .. }` |
| `Live.systems()`, `Live.systems_after()`, `Live.system(i)` | the systems' names before and after physics; one of those before, for a host that times each | |
| `Live.hash()`, `Live.rows()` | the hash and the rows of the game's half | |
| `Live.text()` | the game's half written as text, fields by name | `let text = l.text()?` |
| `Live.pack()`, `Live.restore(bytes)` | the game's half packed to bytes, and put back from them; unchanged on failure | `let bytes = l.pack()?` ... `l.restore(bytes)?` |
| `Live.take(next, clock)` | THE swap, at a tick boundary: `-> Receipt` | `l.take(move next) { => std.sys.Clock.now() }` |
| `live.Snapshot` | both halves at one tick boundary: `game`, `host` (bytes) | |
| `Live.snapshot(host_half)` | takes both | `let s = l.snapshot(pack_host_half())?` |
| `Live.back(s, host)` | restores both; if the host's half cannot go back the game's is put back as it was | `l.back(s) { bytes => restore_host_half(bytes) }?` |

The order of a swap: the door (version, entries, services' shapes) → does the state fit? →
if not: the old image writes it as text, the new one reads it, **rows are counted** → every
system's name, of both calls, is looked up in the new image → only then the old state is dropped.

**The game's half as plain calls**, for a host that keeps its own snapshots: run the game
phase of this tick `l.phase() -> bool`; pack `l.pack() -> Vec<u8>`; restore
`l.restore(bytes)`; write as text `l.text() -> str`; read from text
`live.start_from(image, text, rows, offer, hands) -> Live`. Behind each is one entry of the
image, called by name with numbers (`api` README, part 3). Restoring the game's half without
the host's does not repeat the run (`try.sh --plant half`); `Live.snapshot` and `Live.back`
are the form that cannot forget one.

### Receipts (`receipt.blood`)

| name | what it is | example |
|---|---|---|
| `live.Receipt` | `outcome`, `image`, `generation`, `game_before`, `game_after`, `times` | `r.taken()`, `r.line()` |
| `live.Outcome` | `.Kept`, `.Carried { rows }`, `.Refused { stage, why }` | |
| `live.Stage` | where it was refused: `Assemble`, `Build`, `Load`, `Door`, `Rehearsal`, `Carry`, `Names` | |
| `live.Times` | `build`, `rehearsal`, `carry`, `stall`, `edit_to_live`, in ns by the caller's clock | |
| `Receipt.live(now)` | the first tick on new code ended: fills `stall` and `edit_to_live` | |
| `Receipt.line()` | one line of `key=value`, the reason last | `how=carried rows=96 generation=2 .. stall_us=900 ..` |
| `live.one_line(text)` | a message's lines on one line | |

### The rehearsal (`rehearse.blood`)

Before the host takes an image, a second process loads it and runs it for some ticks on a
copy of both halves. New code that traps ends that process (exit 101), not the host; and the
first load of a new library, which stalls whoever does it, is paid there.

A host is its own rehearser. Its `main` starts with:

```blood
if live.asked(args) is .Some(a) {
    // restore the host's half from the file a.host, then:
    return live.rehearse(a, live.offer([api.World_shape()]), hands) { part => match part {
        .Begin => begin_tick(),         // what a host does before the game's first call
        .Physics => step_host_half(),   // between the two calls
        .End => end_tick(),             // after the second
    } }
}
```

| name | what it is |
|---|---|
| `live.Asked`, `Asked.words()`, `live.asked(args)` | what the second process is told (`rehearse-image=`, `-game=`, `-host=`, `-rows=`, `-ticks=`), and how it reads it |
| `live.rehearse(a, offer, hands, host)` | THE rehearsal, in the second process: whole ticks, the game's two calls between the host's three parts (`live.Part`). `host` answers false when it cannot go on; answers the exit code (0, or `live.UNFIT` with a line `unfit: why`) |
| `live.Rehearsal` | a rehearsal on its way, as the host holds it: `Rehearsal.start(..)`, `.done()`, `.end(now) -> Verdict`, `.wait(clock) -> Verdict`, `.stop()` |
| `live.Verdict`, `live.verdict_why(ended)` | `ok`, `why`, `ns`; the reason from how the process ended |

### The session (`session.blood`)

| name | what it is |
|---|---|
| `live.Plan` | `sources`, `rehearser` (argv; empty or `rehearse_ticks: 0` switches the rehearsal off), `rehearse_ticks` |
| `live.Reload` | one edit on its way; linear: end it with `close()` |
| `Reload.first(clock)` | the first image, built and waited for |
| `Reload.edited(l, edited_at, now)` | the sources changed: copy, start the compiler; an edit still on its way is given up |
| `Reload.poll(l, now, host_half)` | moves the edit along without waiting; answers a receipt only when it ended refused |
| `Reload.wait(l, host_half, clock)` | the same steps for a caller that has nothing else to do: waits for the compiler and the rehearsal, each for as long as it runs, and asks the time only when each has ended. `pkg/play`'s `Session.swap` is built on it |
| `Reload.busy()`, `Reload.ready()` | on its way; an image waits for the next tick boundary |
| `Reload.swap(l, now, clock)` | loads the ready image and takes it (`Live.take`) |
| `Reload.close()` | stops a compiler or a rehearsal still running |

### The stand-in host (`standin.blood`)

`blood build live.standin.main --release --export-rt -o OUT`. Its words are listed at the top
of the file (`api=`, `game=`, `scratch=`, `toolchain=`, `ticks=`, `edit=T:GAME[,API]`,
`watch=DIR`, `pace=1`, `rehearse=N`, `rewind=R:K`, `wire=1`, `bench=N`). It prints
`T tick whole game host` after every tick and `E ...` lines for everything else. Its own half
of the state is a handful of bodies that fall and are pushed; it stands in for physics.

## What is weak


- A rehearsal runs 30 ticks on a copy taken when the build ended. It proves the image loads,
  reads the state and survives those ticks. New code that traps later, or only on a state the
  copy did not reach, still ends the host.
- With `rehearse_ticks: 0` nothing stands between a trap and the host (shown once by `try.sh`).
- One call across the line costs about 200 ns in this stand-in host, three quarters of it the access to its own half in a
  `std.hot` box: `try_with_box` makes the type's key on every call. `pkg/play` keeps the key and pays a third of that.
- The compiler is found on `PATH` (`Sources.blood`); a path with `:` or `,` in it cannot be
  given to the stand-in host's `edit=` word.
- The state the host hands the new image is some ticks newer than the state that was rehearsed.
- `Reload` has no unit test: it needs a compiler. `try.sh` covers its steps. A swap that lands while a newer edit is being
  rehearsed is no case of it.
- An image is never unloaded: every swap leaves the one before mapped.

`try.sh` runs on macOS and Linux; the image's file is `.dylib` or `.so` by `std.os`.

## What it costs

From `try.sh`, by the stand-in host's own clock, on a MacBook Air M3 with Blood 0.0.24. The machine was not quiet.

- **From the edit to the first tick on new code**: about 500 to 900 ms at the median. The compiler is 72 to 91 % of it.
- **The rehearsal takes the stall away.** The first load of a new image stalls whoever does it: 37 to 338 ms when that is the
  host, 0.5 to 1.4 ms when the rehearsal loaded it first. The rehearsal itself is 58 to 85 ms, beside the loop.
- Carrying the state as text (96 rows, 8 columns): under 1 ms. A snapshot of it is 5.8 KB.
