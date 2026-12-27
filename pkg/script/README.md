# script

What happens, in what order, and what it waits for: written as one table, run a tick at a time. A door with a lock, a guard's round, a
scene. It knows nothing of cameras, figures or physics: a game gives its own actions. It depends on nothing and is granted
nothing (`caps: []`), and its sources go into the game's image, so a table can be edited while it runs.

```sh
blood test pkg/script && python3 pkg/script/tools/plant.py
```

## One script

Five enums of the game's own, so a misspelt name is a compile error where it is misspelt. This one is held by a test
(`src/readme_tests.blood`).

```blood
@derive(Copy, Eq, Show, std.Enum) enum Lift { Waits, Goes, Up }           // states
@derive(Copy, Eq, Show, std.Enum) enum Tells { Lit }                      // signals between tracks
@derive(Copy, Eq, Show, std.Enum) enum Counts { Calls }                   // whole numbers it keeps
@derive(Copy, Eq, Show, std.Enum) enum Does { Light, Start, Bell }        // actions
@derive(Copy, Eq, Show, std.Enum) enum Happens { Called, Arrived }        // events: ONE enum for all scripts of the game

fn lift() -> script.Script<Lift, Tells, Counts, Does, Happens> {
    .{
        name: "lift", start: .Waits, hears: [.Called, .Arrived], limit: 1200
        states: [
            .{ name: .Waits, on: [.Event(.Called, .Owner, [[.Do(.Light), .Go(.Goes)]])] },
            .{ name: .Goes, on: [.Enter([
                [.Wait(.Ticks(30)), .Raise(.Lit)],
                [.Do(.Start), .Wait(.All([.Signal(.Lit), .Any([.Event(.Arrived, .Owner), .Ticks(600)])])), .Do(.Bell), .Go(.Up)],
            ])] },
            .{ name: .Up, last: true },
        ]
    }
}

const BOOK: script.Book = script.book([script.compile(lift())])           // made by the compiler, and checked by it
```

Read it so: it *waits* until its owner is called, then *goes*. In `Goes` two **tracks** run side by side: one lights up after half
a second, the other starts the lift and waits for the light and for the arrival, or for ten seconds. Then it is *up*, and over.

In the game: a field in the state, and one system.

```blood
scripts: script.Scripts = script.Scripts {}                                // in the state: goes into the snapshot by std.Json
h = api.mix(h, g.scripts.hash())                                           // and into its hash

let id = g.scripts.spawn(BOOK, "lift", 7)                                  // 7: its owner, any number of the game's
g.scripts.post(script.event(Happens.Called, 7))                            // something happened, about 7
g.scripts.tick(BOOK, tick) { c => match c.script.clone() { "lift" => does(mut c, ..), _ => {} } }      // once a tick

fn does(mut c: script.Ctx, ..) { match Does.of(c.action) { .Light => c.add(Counts.Calls, 1), .Start => .., .Bell => .. } }
```

An action runs at once and to its end, with whatever the closure has at hand, `api.World` too. **It cannot wait.** Every wait and every
way out is a step, so it can be read in the table, and checked.

## The words

| | |
|---|---|
| `Enter([..])` `Update([..])` `Event(e, who, [..])` `Exit([..])` | Blocks of a state: when it is entered, every tick, each time the event comes, when it is left. Each inner list is a track. |
| `Wait(w)` | Sleep until `w`: `Ticks(n)`, `Signal(g)`, `Event(e, who)`, `All([..])`, `Any([..])`. They nest. |
| `Go(s)` `If(v, cmp, k, s)` | To another state, in this tick. All tracks of this one stop. |
| `Raise(g)` `Do(a)` | A signal to the other tracks of this state; an action. |
| `Owner` `Anyone` `Id(n)` | Whom an event must be about. |
| `inputs` `hears` | The signals and the events that come from outside. |
| `limit` | The most ticks it may run. **Give one to every script that takes something away from the player.** |
| `Scripts.runs(id)` `drop(id)` `send(id, g)` `text(BOOK)` | Whether it goes on, end it, raise a signal from outside, what each track is at. |

An event is heard at the next tick, by those who wait for it then. A signal stays up until the state is left. One that has
ended is forgotten; one that was stopped stays, with its reason, until `drop`.

## What a wrong one answers

**A wait for an event nobody sends** (`hears: [.Called]` above) is not built. The compiler says `assertion_failed (…BOOK)`, and this says where:

```blood
test "the scripts are sound" { for f in script.faults([script.compile(lift())]) { let _ = dbg(f) } }
// script lift, state goes, enter/1 step 1: nobody posts the event arrived: it is not in `hears`
```

So are: a signal that no track of the state raises, a state that nothing leads to or that has no way out, no last state, a last state
that never runs out, a ring of `Go`s with no wait, steps behind a `Go`, a wait in an `Exit` block, two scripts of one name.

**A track that never ends** cannot be proved wrong: the event may still come, only about somebody else. Its `limit` stops it, and
`text` says what it waited for:

```
#1 lift owner=7 state=goes STOPPED: it ran longer than its limit of 1200 ticks calls=1
  enter/0 2/3 waits 1198 ticks for event arrived #99
```

A loop that slipped through is stopped after 512 steps in a tick, an action may stop its script with a number of the game's
(`c.refuse(3)`), and a saved state that does not fit the book is stopped and not run. The other scripts go on in every case.

## An edit while it runs

At the first tick under another book each instance is brought over, by the text of its steps (`src/reload.blood`): an edit ahead of
where it is changes nothing; the wait it sleeps on is taken anew; an edit of what it has done enters the state again, with
its variables; states, signals and variables go by name. What was not simply carried on is in `Scripts.notes`, and in `text`.
**An edit inside an action is not seen:** it holds from the next time the action runs.
