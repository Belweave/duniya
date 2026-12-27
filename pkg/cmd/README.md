# cmd: one typed definition per command

A command is written once, as a struct and a function. The command line parser and help, the
JSON parser and JSON Schema for MCP, the guide page, and the receipt all come from that one
definition ([D-118](../../docs/decisions.md), [chapter 11](../../docs/design/11-agent-interface.md)). `caps: []`: this package reaches nothing.

## Define a command

```blood
/// A fraction of the full picture's size.
pub type Scale = f32 where self > 0.0 && self <= 1.0     // the range, written once

@derive(cmd.Arg, Copy, Eq)
pub enum Aov { Colour, Depth, Normals }                   // spelled colour, depth, normals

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
    camera: str = "active",
    /// What to draw for each pixel.
    aov: Aov = .Colour,
    /// Several moments on one picture.
    sheet: Option<str>,
    /// How much smaller than the full picture.
    @cmd.Command(unit: "fraction of full size")
    scale: Scale = 0.5f32,
}

@derive(cmd.Run)
pub fn look(a: Look) -> cmd.Done needs { Gpu, Fs } fails { cmd.Refusal } {
    if !has_camera(a.camera) {
        fail cmd.Refusal { code: "no_camera", what: "no camera is called `${a.camera}`", next: "list --kind camera" }
    }
    let picture = Gpu.draw(a.scale)
    cmd.Done.new(cmd.Unchecked.of("nobody has looked at this picture"))
        .with_proof("picture", picture.path, picture.hash)
}
```

What each part gives:

| You write | It becomes |
|---|---|
| The struct's name | The command's name: `Look` is `look`, `TapeRecord` is `tape-record` (`name:` overrides) |
| The struct's `///` | What the command does, on every surface. Required |
| `area`, `when`, `when_not`, `example` | Required. The derive refuses a command without them |
| `next`, `undo`, `takes`, `errors` | Optional: `next` is names separated by spaces; `undo` is `.NotNeeded`, `.Undoable` or `.Irreversible`; `takes` defaults to `guess` |
| A field's name and type | `--flag`, the JSON key, the schema type and limits (`u8` is 0 to 255) |
| A field's `///` | Its line in the help, the schema `description` and the guide |
| A field's default | The default everywhere, read back from the struct itself. A field with none is required; an `Option` never is |
| A refined type | The range in help, schema, guide and refusal. The rule is checked by Blood's own predicate |
| `@cmd.Command(unit: "..")` | The unit, everywhere |
| `@cmd.Command(positional: true)` | Also a bare word on the command line (`step 3`), in declaration order |
| `@cmd.Command(least: 1, most: 12)` | On a list: how many items it takes, in the schema (`minItems`, `maxItems`), the help, the guide and the `wrong_count` refusal |
| The function's `needs` row | The command's reach, shown as `reach:` and `needs`, and the source of the MCP hints |
| The function's `fails` | `cmd.Refusal` or nothing. Its codes must be listed in `errors` |

Field types: `bool`, `str`, `u8` `u16` `u32` `u64`, `i32` `i64`, `f32` `f64`, an enum without
fields with `@derive(cmd.Arg)`, any type with a `cmd.Arg` written by hand (below), `Option` or
`Vec` of any of these, and refined types over the numbers as a field's whole type. Not yet:
nested structs, a list of lists, a list of `Option`, a refined type inside `Option` or `Vec`
(the compiler refuses it). A default on a refined float needs its suffix (`0.5f32`): without it Blood
cannot prove that the literal fits the range.
In the schema an `Option` takes `null` beside its type, and an `Option` of an enum has `null`
among its `enum` values too: a client that holds a call against the schema would otherwise
refuse the default the same schema states.

The function is also the Blood API: scripts and tests call `look(Look { scale: Scale(0.25) })`.

## A type with a text form of its own

An entity, a moment, an enum with fields: a type that is written as one text. Give it `cmd.Arg`
by hand. That is three functions, and the two that do the work are the type's own.

```blood
/// A point in the world's time: now, a moment somebody named, or a tick by its number.
@derive(Eq)
pub enum Moment { Now, Named { name: str }, Tick { tick: u64 } }

pub fn Moment.from_text(text: str) -> Option<Moment> {
    if text == "now" { return .Some(.Now) }
    let pair = try { std.text.split_once(text, ":")? } catch {
        std.NotFound { .. } => return .None,
    }
    if pair.before == "moment" && is_name(pair.after) { return .Some(.Named { name: pair.after.clone() }) }
    if pair.before == "tick" {
        let tick = try { std.num.parse_u64(pair.after)? } catch {
            std.Malformed { .. } | std.Overflow { .. } => return .None,
        }
        return .Some(.Tick { tick })
    }
    .None
}

pub fn Moment.to_text(m: Moment) -> str {
    match m { .Now => "now", .Named { name } => "moment:$name", .Tick { tick } => "tick:$tick" }
}

impl cmd.Arg for Moment {
    // The name for help and guide, and one line that says how the text is written.
    fn kind() -> cmd.Kind { cmd.written("moment", "`now`, `moment:NAME` or `tick:N`") }
    fn from_value(v: cmd.Value) -> Option<Moment> { Moment.from_text(v.as_text()?) }
    fn to_value(m: Moment) -> cmd.Value { cmd.Value.from_text(m.to_text()) }
}
```

Now `at: Moment = .Now`, `at: Option<Moment>` and `sheet: Vec<Moment>` are fields like any other.
The command line takes `--at tick:412`; JSON takes the string `"tick:412"` and nothing else (a
number there is `wrong_type`). A text that `from_text` returns `.None` for is refused with
`bad_text` on both surfaces, in the same words, and the refusal carries the grammar line:

    at is yesterday, which does not read as moment: write `now`, `moment:NAME` or `tick:N`

The grammar line is also the `form:` in the help and guide and part of the schema's `description`.
`given` echoes `to_text` of what the struct holds, so `tick:0412` is echoed as `tick:412`.
The whole example, with `EntityRef`, is in `src/design_tests.blood`.

## An argument that is one JSON object

`args: cmd.ObjectText = cmd.ObjectText.of("{}")` takes one JSON object: in JSON as the object
itself or as its text, on the command line as its text in quotes. The command holds the text
(`a.args.text`) and reads it itself; this package does not look inside, and a text that is no
object is for the command to refuse. The schema says `"type":["object","string"]`, the help
says `JSON`. It is what a command that passes arguments on to another (`call`) is written with.

## Lists

`tag: Vec<str>`, `sheet: Vec<Moment>`, `point: Vec<u32>`: a `Vec` of any type a field may have.

| Where | How a list is written |
|---|---|
| Command line | The flag once for each item: `--tag lamp --tag night`. There is no comma form: `--tag a,b` is one item, `a,b` |
| Command line, `positional: true` | Every bare word left: `judge a.png b.png`. So a list is the last bare-word argument |
| JSON | An array: `{"tag":["lamp","night"]}`. One value without brackets is `wrong_type`, and so is `null` |
| Schema | `"type":"array"` with `items`, and `minItems` / `maxItems` when `least` / `most` are set |
| Default | Empty, or what the struct says (`tag: Vec<str> = ["unfiled"]`). `given` echoes it. A list the caller sends replaces the default |

Each item is held like a single value of its type: same codes, same limits. `least` and `most`
are counted on what the struct holds after defaults, and a list outside them is `wrong_count`.
A list with `least: 1` or more and no default is required. Blood 0.0.24 refuses a refined `Vec`
type (`type Sheet = Vec<Moment> where self.len() <= 12`), so the count is an attribute and not
a type. What is lost: a call from Blood (`look(Look { sheet: .. })`) is not held to the count, only one that comes as
words or JSON.

## Answer with a receipt

A command returns `cmd.Done`. It cannot be made without saying what was not checked:
`cmd.Unchecked.of("..")`, more with `.and("..")`, or `cmd.Unchecked.nothing("why")`. Add
`.with_change(thing, from, to)`, `.with_proof(kind, path, hash)`, `.with_result(any std.Json value)`.
To say no, `fail cmd.Refusal { code, what, next }`. A code missing from `errors` reaches the caller
as `undeclared_code`; `retry` is what `errors` says (`code (retry): ..`).

`errors` is `code: meaning; code (retry): meaning`. Codes are in a-z, 0-9 and `_`, and `;` ends a
meaning, so a meaning cannot hold one: the derive refuses that at compile time.

The `example` is cut into words by `cmd.words_of`, as a shell would: quotes keep a phrase together
and are dropped. JSON inside an example therefore goes in single quotes: `call step '{"n":2}'`.

A result that is one piece of text (`.with_result(page)` with a `str`) is a page: the text form
shows it as that text under `result:`, the JSON form as a string.

A result too large to read as one line of JSON may be said once more as a screen of text:
`.with_page(text)`. The text form shows the page in place of the JSON; the JSON form carries
both, the text as `result_text`.

A receipt's `next` is the command's own (`next:` in its definition) unless the answer knows
better: `.with_next(["step", "look"])` puts these names in its place, for this answer only.

A front may add to `given` what it settled for the command and no argument of its own says,
such as the session a call was answered in: `receipt.given_also("session", value)` puts it
first. A refusal has no `given` and comes back as it was.

The stamp's `took_us` is the time the command took, in microseconds, as whoever ran it
measured it; the text form says `1.234 ms to run, on MACHINE, VERSION`.

A front that was sent a receipt as JSON reads it back with `cmd.Receipt.from_json(line)` and can
then show `.to_text()`: the wire carries one thing. A front's own remark on a call (it had to make
the session again first, say) goes in `cmd.Stamp { notes: [..] }` and is shown as `note:` lines and
as `"notes"` in JSON; a receipt without notes has no such key.

### A result with a type

A command whose answer has fields names the type: it returns `cmd.Did<R>` and ends with `.answer(..)`.

```blood
/// The picture that was taken.
@derive(std.Json, std.JsonSchema)
pub struct Looked {
    /// Where the picture is.
    picture: str,
    /// Its width in pixels.
    width: u32,
}

@derive(cmd.Run)
pub fn look(a: Look) -> cmd.Did<Looked> needs { Gpu } fails { cmd.Refusal } {
    ..
    cmd.Done.new(cmd.Unchecked.of("nobody has looked at this picture"))
        .with_proof("picture", path, hash)
        .answer(Looked { picture: path, width })
}
```

The receipt carries it under `result`, as before. The guide page gains `result:` with one line
for each field; `registry.describe_json(name)` gains `"result"` (the schema, or `null`);
`registry.result_schema(name)` is the schema alone, `registry.receipt_schema(name)` the schema
of the whole receipt, and `registry.tools_json_with_output(reaches)` is `tools_json` with that as
each tool's `outputSchema`. A server that offers it must send `receipt.to_json()` as the structured
content, for a refusal too. A command that returns `cmd.Done` works as it did; its page says
`result: not described`. A caller in Blood reads `look(..)?.result.width`.

## List the commands, once

```blood
/// The registry. Its `needs` row is every command's together; the compiler keeps it complete.
pub fn commands(mut t: cmd.Turn) needs { Gpu, Fs, World } {
    Run_for_look(mut t)
    Run_for_step(mut t)
}
```

`@derive(cmd.Run)` on `fn look` writes `Run_for_look`, with the same `needs` as `look`. Only `main`
and tests provide the layers. A front is a thin loop over this one function:

```blood
// describe: a listing turn runs no command
let t = cmd.Turn.listing()
commands(mut t)
let registry = cmd.Turn.registry(move t, "duniya")
registry.page("look")?            // guide page      registry.help("look")?     command line help
registry.schema("look")?          // JSON Schema     registry.describe_json("look")?
registry.tools_json(reaches)?     // MCP tools with hints
registry.errors_text()            // describe --errors: every code      registry.menu()
registry.faults()                 // must be empty: assert it in a test

// call: by words or by JSON, same checks, same codes
let t = cmd.Turn.call("look", .Words { words })      // or .Json { text }
commands(mut t)
let receipt = cmd.Turn.receipt(move t, cmd.Stamp { took_us, machine, version })
receipt.to_json()                 // or receipt.to_text(): one screen, says what it left out
```

### Describe without the layers

`commands` needs every service, because it can run every command. A program that only describes
(a help screen, a guide, an MCP tool list before anything is opened) adds a second derive and a
second list, and that list needs nothing:

```blood
@derive(cmd.Run, cmd.List)
pub fn look(a: Look) -> cmd.Did<Looked> needs { Gpu } fails { cmd.Refusal } { .. }

pub fn listed(mut t: cmd.Turn) {        // no `needs` row
    List_for_look(mut t)
    List_for_step(mut t)
}
```

`List_for_look` records the same spec as `Run_for_look`, the command's reach included. The two
lists are two places that name the commands, so one test must hold them together:
`assert run.differences(described).is_empty()`. A call that goes through `listed` is refused
with `broken_command`; it never runs.

Why a second list: `Run_for_look` calls `look`, so it carries `look`'s `needs` row, and so does every function that calls
it. A row is fixed when the function is checked, and nothing at run time ("this turn only lists") takes it away. So
describing needs a function that does not call the command, and one derive cannot write both functions for one target.

MCP hints need one table for the whole program, saying what each service lets a command do:
`[cmd.Reach { service: "sim.World", effect: .Writes }, ..]`. A command is read-only when no service
in its `needs` writes, and destructive when one does and its `undo` is `.Irreversible`. A service
missing from the table is a refusal, not a guess.

## One text, two ways of sending it

A definition, a receipt and a refusal are written once, in the command line's form, with every
command line and every flag between backticks: `` `load gym --replace` ``, `` `--replace` ``.
A front whose callers send JSON makes itself a registry that says them that way:

    let spoken = registry.for_tools(cmd.Tools { names: tools, through: "call", never: ways_to_start })
    spoken.say("Start again with `load gym --replace`.")
                       // Start again with `load {"level":"gym","replace":true}`.
    receipt.said_by(spoken)     // the whole receipt: texts, next steps, the JSON's texts

A line is read through the command's own argument table, so what is said is what that command
takes; a command that is no tool becomes `call {"name":"probe","args":{"ticks":60}}`. Its pages,
help and descriptions come out the same way. A caller's own words in a refusal (`say_what`) are
not turned into calls. `registry.unsayable(tools)` lists every text of a definition that could
not be said: a line its definition does not take, a flag outside backticks. Hold it empty in a
test or in the program's own lint.

## Options every command takes

A program whose every command takes the same option (the session, say) defines them once, as a
struct with `@derive(cmd.Command)` whose fields are the options; none may be required or a bare
word:

    let registry = cmd.Turn.registry(move t, "duniya").with_everywhere<daemon.Everywhere>()

Every surface then shows them: the help and the guide under "and, as every command", the schema
as ordinary properties, `describe --json` also as `"every_command": [..]`. A command does not see
them. The front takes them off a call first, from words or from JSON, with the usual codes:

    let lifted = cmd.lift<daemon.Everywhere>(name, input)?     // lifted.options, lifted.rest

A command with an argument of the same name is a fault of the registry.

## Codes

`unknown_command`, `unknown_argument`, `duplicate_argument`, `missing_argument`, `wrong_type`,
`unknown_choice`, `out_of_range`, `bad_text` (a text its own type does not take) and `wrong_count`
(a list with too few or too many items) are the same on the command line and in JSON. `missing_value`
(command line) and `bad_json` (JSON) exist on one surface only. `undeclared_code` and
`broken_command` report a fault in a command. `--help`, `--completions` and the like are
`unknown_argument`: nothing answers that nobody described. A program that wants `--help` turns
the line into one of its own commands before it calls (`duniya` does: `duniya.helped`).

`Registry.nearest(word)` gives the up to three names nearest to a word that is no command:
a name that holds the word, or one at most half the word's letters away. `Registry.spec`'s
`unknown_command` names them, and says nothing of them when none is near.

## Check it

```sh
blood test pkg/cmd                          # executed=46 passed=46
python3 pkg/cmd/tools/plant.py              # plants 112 faults, one at a time; each must be caught
blood build cmd.selfcheck.main -o /tmp/cmd-selfcheck && /tmp/cmd-selfcheck; echo $?   # 0
```

Sources: `value.blood` (values and `cmd.Arg`), `settle.blood` (words and JSON to values),
`spec.blood` (what is known about a command), `turn.blood` (the derives' traits, the turn),
`surface.blood` (help, schema, guide, registry), `receipt.blood`, `derive.blood` (the derivers).
Sample commands live in `sample_tests.blood` and `design_tests.blood` (the design's own `look`,
with an entity, a moment and a list); they are test boxes.
