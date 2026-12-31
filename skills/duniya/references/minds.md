# Somebody who plays against you

Whoever plays against somebody wants to be outwitted by a head and not by a faster pair of legs. The kit has such a head in parts, and it knows of no kart and no football: **it takes what it means to do, tries a few
changes of it in every tick, asks your game's own rule what would come of each, and goes on with the best.** So it does what your game allows, also what you never thought of, and what others do changes its mind at once.
You say two things: what a state becomes when hands do this or that, which is the rule you have anyway, and what a second in a state costs. Whoever has other prices is somebody else.

| What it takes | What it is |
|---|---|
| `kit.Deed { x, y, z, key }` | what hands do for a moment. What each is, is yours: a wheel and a pedal, a stick, a rudder, a jump |
| `next(state, deed, seconds) -> state` | your game's rule for one body, as a plain function. A player's hands go through the same one |
| `pays(state, deed, after) -> f32` | what a second in that state costs, so many seconds from now: danger, cold, being where one is of no use. Below 0 it is worth something |
| `end(state) -> f32` | what is still to come after the last moment it sees: metres left, or seconds from a table (below) |
| `kit.Skill` | how good they are, and all of it is honest: how far they see (`seconds`), how much they try (`tries`), how late they are (`late`), how steady the hands are (`shaky`, `slips`), whether they know the `key` |
| `kit.Mind` | what is in the head from tick to tick. It is in your state, so a tape and a rewind have it |

```
m.plan = m.plan.thinks(skill.thinks(), me, { s, deed, dt => next(s, deed, dt) }, { s, deed, t => pays(s, t) }, { s => end(s) }, [])
let hands = m.hands(skill, 1.0 / 60.0)          // what to do now, as well as these hands can
```

**Attack and defence are prices.** In the game below two skaters have the same legs, eyes and head. The first pays for every second until they are down the river and for every hand near them; the second pays while they
are not between the first and where the first wants to go. Nobody wrote "cut them off", "dodge" or "go round the hole", and they do all three.

**Risk is a price too.** A hole in the ice costs nothing until one is in it, and then everything. Somebody who fears it keeps away and is slower; somebody who does not goes past its edge. Change `fears` and look.

**Whoever is better is not quicker.** `kit.skill_at(LADDER, [], 0.4)` is somebody two fifths of the way up a ladder of skills that you write. Never give a rival a better body: a player feels it, and calls it cheating.

## Past them, on the ice

Two on a frozen river: one wants down it, the other wants to lay a hand on them. You are the first, then the other one, in turns; who wins more meets somebody better. WASD or a stick, Space to lunge, which is quick and
leaves one helpless for a second; `T` shows what the other means to do.

```sh
cp minds/duel.blood game/src/
```

`level.blood`, a new file:

```blood
namespace game

const ICE: kit.Stuff = kit.Stuff { colour: kit.rgb(0.34, 0.46, 0.54), pattern: .Plaster, rough: 0.16, size: 6.0 }
const SNOW: kit.Stuff = kit.Stuff { colour: kit.rgb(0.70, 0.74, 0.80), pattern: .Plaster, rough: 0.95, size: 5.0 }
/// Somebody in a coat and a hat, 1.7 m high; the coat takes the colour that it is shown in.
fn forms() -> Vec<kit.Piece> {
    let out = kit.form("coat", [kit.pillar(kit.at(0.0, 0.25, 0.0), 0.27, 0.95, kit.WHITE), kit.box(kit.at(0.0, 1.05, 0.0), kit.at(0.72, 0.18, 0.24), kit.WHITE)])
    for p in kit.form("rest", [kit.ball(kit.at(0.0, 1.42, 0.0), 0.17, kit.PAPER), kit.pillar(kit.at(0.0, 1.5, 0.0), 0.19, 0.12, kit.CLOTH), kit.box(kit.at(0.13, 0.12, 0.0), kit.at(0.1, 0.24, 0.42), kit.IRON), kit.box(kit.at(-0.13, 0.12, 0.0), kit.at(0.1, 0.24, 0.42), kit.IRON)]) { out.push(p.clone()) }
    out.push(kit.ball(kit.at(0.0, 0.0, 0.0), 0.07, kit.shining(kit.rgb(2.4, 1.5, 0.4))).named("means"))
    out
}
fn pieces() -> Vec<kit.Piece> {
    let all: Vec<kit.Piece> = [
        kit.slab(kit.at(-60.0, -1.2, -30.0), kit.at(60.0, -0.02, 90.0), SNOW)
        kit.mesh(kit.at(0.0, 0.0, 0.0), RIVER.laid([kit.lip(1.0, 0.0, 0.0), kit.lip(-1.0, 0.0, 0.0)], 6.0), ICE).named("ice").air()
    ]
    // The banks, and a row of posts where one is past.
    for side in [1.0f32, -1.0] { all.push(kit.mesh(kit.at(0.0, 0.0, 0.0), RIVER.laid(if side > 0.0 { [kit.lip(1.0, 2.6, -0.1), kit.lip(1.0, 1.2, 0.45), kit.lip(1.0, 0.0, 0.0)] } else { [kit.lip(-1.0, 0.0, 0.0), kit.lip(-1.0, -1.2, 0.45), kit.lip(-1.0, -2.6, -0.1)] }, 5.0), SNOW).air()) }
    for h in HOLES { all.push(kit.pillar(kit.at(h.x, 0.0, h.z), h.wide + 0.18, 0.02, SNOW).air()); all.push(kit.pillar(kit.at(h.x, 0.005, h.z), h.wide, 0.02, kit.DARK_WATER).air()) }
    let end = COURSE.spot_at(PAST)
    for i in 0u32..7 { all.push(kit.pillar(COURSE.place(end.at, 7.2 - i.to_f32() * 2.4), 0.05, 0.9, kit.shining(kit.rgb(1.6, 0.35, 0.12))).air()) }
    all
}
pub const LEVEL: kit.Level = kit.Level { name: "river", who: .Nobody, open: 1.0, forms: forms(), pieces: pieces() }
```

`light.blood`, a new file:

```blood
namespace game

pub const LIGHT: kit.Light = kit.Light { look: kit.Look { sun: kit.rgb(3.0, 2.2, 1.5), sun_high: 17.0, sun_way: 62.0, above: kit.rgb(0.30, 0.36, 0.48), below: kit.rgb(0.16, 0.18, 0.21), sky: kit.rgb(0.55, 0.52, 0.55), exposure: 0.62 } }
```

`feel.blood`, a new file:

```blood
namespace game

pub const PACE: kit.Pace = kit.Pace {}
pub const HANDS: kit.Hands = kit.Hands {
    does: [kit.stick("go"), kit.button("lunge"), kit.button("thoughts")]
    ways: [
        kit.way("keys", [kit.by("go", "W A S D"), kit.by("lunge", "Space"), kit.by("thoughts", "T")])
        kit.way("pad", [kit.by("go", "pad.lstick"), kit.by("lunge", "pad.south"), kit.by("thoughts", "pad.north")])
    ]
}
/// From behind and above, about the middle between the two.
fn view(g: State) -> kit.View needs { api.World } { kit.View { stands: .Some(kit.Stand { eye: g.eye.add(kit.at(0.0, 11.0, -11.5)), at: g.eye.add(kit.at(0.0, 0.0, 1.5)) }), wide: 52.0 } }
```

`game.blood`, a new file:

```blood
namespace game

/// Duels, one after another, by turns the one who wants past and the one who keeps them from it.
@derive(std.Json)
pub struct State {
    say: kit.Say = kit.Say {},
    duel: Duel = duel(1),
    number: u32 = 1,
    /// Which of the two is led by hands: 0 wants past, 1 keeps them from it. Nobody is, while nobody has touched anything.
    mine: u64 = 0,
    there: bool = false,
    /// How good the other one is, 0 to 1: more after a duel that was lost, less after one that was won.
    level: f32 = 0.3,
    won: u32 = 0,
    lost: u32 = 0,
    waits: u32 = 0,
    thoughts: bool = false,
    eye: kit.V3 = kit.V3 { x: 0.0, y: 0.0, z: 14.0 },
}
fn folk(level: f32) -> Folk { Folk { skill: kit.skill_at(LADDER, [], level) } }

fn happens(mut g: State) needs { api.World } {
    g.say.begin()
    let h = kit.hand(HANDS, 0)
    let s = h.stick("go")
    if h.pressed("thoughts") { g.thoughts = !g.thoughts }
    g.there = g.there || s.push > 0.1 || h.pressed("lunge")
    let mine = if g.there { Option<kit.Deed>.Some(kit.Deed { x: s.x, y: s.y, key: h.down("lunge") }) } else { Option<kit.Deed>.None }
    let was = g.duel.ends
    g.duel.tick(if g.mine == 0 { [mine, .None] } else { [.None, mine] }, [folk(g.level), folk(g.level)])
    let middle = g.duel.skaters[0].at.add(g.duel.skaters[1].at).scale(0.5)
    g.eye = g.eye.add(middle.sub(g.eye).scale(0.05))
    if g.duel.ends == .NotYet { return }
    if was == .NotYet {
        g.waits = 100
        let well = (g.duel.ends == .Past) == (g.mine == 0)
        if g.there { if well { g.won += 1 } else { g.lost += 1 }; g.level = std.f32.clamp(g.level + if well { 0.1 } else { -0.1 }, 0.0, 1.0) }
        g.say.plays(if g.duel.ends == .Wet { .Drip } else { .Chime }, middle, 0.6)
    }
    g.waits -= 1
    if g.waits == 0 { g.number += 1; g.duel = duel(g.number); if g.there { g.mine = 1 - g.mine } }
}
fn after(mut _g: State) needs { api.World } {}
const COATS: [kit.Colour; 2] = [kit.rgb(0.75, 0.16, 0.07), kit.rgb(0.07, 0.20, 0.50)]
fn shown(g: State) -> Vec<kit.Shown> needs { api.World } {
    let all: Vec<kit.Shown> = []
    for i in 0u64..2 {
        let s = g.duel.skaters[i]
        // Who skates leans to where they go, and who is in a hole is in it to the chin.
        let (fast, way) = (s.goes.length(), if s.goes.length() > 0.3 { kit.facing(s.goes) } else { 180.0 * i.to_f32() })
        let at = if s.wet { s.at.add(kit.at(0.0, -1.1, 0.0)) } else { s.at }
        let lean = kit.at(fast * (if s.spent > 0.0 { 4.5 } else { 2.2 }), way, 0.0)
        all.push(kit.shown("coat", i, at).turned(lean).tinted(COATS[i]))
        all.push(kit.shown("rest", i, at).turned(lean))
        if g.thoughts { let way = g.duel.means(i, folk(g.level)); for k in 0..way.len() { all.push(kit.shown("means", i * 100 + k, way[k].add(kit.at(0.0, 0.1, 0.0)))) } }
    }
    all
}
```

`words.blood`, a new file:

```blood
namespace game

pub const FILES: Vec<str> = []
const INK: kit.Ink = kit.Ink { size: 30.0, tone: kit.Tone { hex: 0xf2ecdf }, shade: kit.Tone { hex: 0x05070a, covers: 0.95 }, soft: 7.0 }
fn screen(g: State, _f: kit.Frame) -> kit.Screen needs { api.World } {
    let ends = match g.duel.ends { .NotYet => if !g.there { "WASD and Space" } else if g.mine == 0 { "Get past" } else { "Let nobody past" }, .Past => "Past", .Caught => "Caught", .Wet => "In the water", .Late => "Too late" }
    kit.Screen { marks: [kit.on_screen("what", 0.5, 0.0, kit.words(ends, INK)), kit.on_screen("won", 0.0, 0.0, kit.words("${g.won} : ${g.lost}", INK))] }
}
```

`door.blood`, into `table`:

```blood
    kit.shows<State>(mut t) { g => shown(g) }
```

```sh
./duniya step 150 --press thoughts
./duniya look
./duniya step 60 --push go=0.4,1
./duniya game-state --only duel.ends
```

## What to look at when nobody is any good

- **Look at what they want.** Show `means`, or `Plan.tries`, which gives every way that was tried in a tick. Whoever does something stupid was mostly told that it is cheap.
- **`pays` says what it costs to be somewhere, `end` what is still to come.** Without an `end` that knows the way they stand before a wall: a second of foresight does not reach round it. `COURSE.to_go(..)` works out
  a table of it from the game's own rule, once, for a line with a width: `duel.blood` has one of 26 rows by 13, made while the game is compiled, that knows every hole. For a rule with a drift or a boost the table has more
  cells (`kit.Grid`): make it beforehand and keep it as text (`ToGo.lines`, `kit.to_go_of`).
- **`COURSE.quickest(..)`** finds the best way there is over any line, with what the hands do in each moment: what a rival could do, before you say how good they are.
- **They expect others to go on as they go** (`COURSE.foretells`). They never see what somebody means to do, so a player can fool them.
- **A price beyond what they see is no price.** Whoever sees one second lunges all the time, for the gain comes at once and the bill after it: the middle one here did it eight times in a duel and was worse than a
  beginner. `STILL_PAYS` in `duel.blood` puts the rest of the bill into `end`, and it was twice as good at once.
- **Too good? Take from the head, never from the legs:** `late` first, then `seconds`, `tries`, and `shaky` for the hands. Too much alike? Other prices.
- **Hundreds of games before one is played.** The rule is a plain function, so it runs without a picture: let two levels meet, and count. Of 180 duels against guards of all kinds a beginner gets past in 39, the middle one in
  76, the best in 101; and of two alike a third to a half get past, whatever their level. If a rung is not better than the one below, look for a price.
- **What it costs:** a future is `seconds / moment` calls of your rule, and `tries` of them are made in a tick for each head. Two of the best here take less than a tenth of a millisecond.

Prices that many games want are in `wants.blood`, each a small sum from 0 to 1: `kit.nearness`, `kit.crowds` (room for two), `kit.off_their_way` (a door left open), `kit.on_the_tail`, `kit.traps`, `kit.in_the_lee`.
