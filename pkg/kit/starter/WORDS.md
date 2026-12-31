# {{NAME}}: what stands on the screen

The engine puts nothing on the picture: no prompt, no line that is said, no bar, no menu. All of it is `game/src/words.blood`: a function `screen` that is asked after every tick and hands over a list
of plain values. The engine measures them, lays them out and draws them. **Nothing in it can change what happens:** the same inputs give the same world with it and without it. Delete a function
and what it drew is gone; take the line `kit.draws` out of `door.blood` and all of it is.

It is the first thing that makes two games look like one another. Decide what this one's words look like as early as its light: which face, plates or none, where things stand, what moves.

## The parts

A `kit.Part` is one of these, and any of them goes into any other. `./duniya words Ink`, `Plate`, `Mark` and so on say every field.

| Part | What it is |
|---|---|
| `kit.words("Open it", LETTERS)` | words in an `Ink`: face, size, colour, `edge` round the letters, `shade` behind them, `slant`, `apart`. `.within(400.0)` breaks them into lines |
| `kit.number(g.left, 1, LETTERS)` | a number whose digits are all equally wide, so that it does not shake. `kit.clock_text(seconds)` for a clock |
| `kit.cap("use", LETTERS)` | what is written on the key or the button that does that action, on the device that was used last; `kit.cap_of("use", 1, LETTERS)` for the second player |
| `kit.bar(part, long, thick, tone, back)`, `kit.upright_bar(..)`, `kit.ring(part, wide, thick, tone, back)`, `kit.disc(wide, tone)` | how much of something there is, 0 to 1 |
| `kit.lines([kit.point(0.0, 0.0), ..], thick, tone)`, `kit.picture("art/map.png", wide, tone)` | a drawing in strokes; a picture of your own |
| `kit.row(gap, [..])`, `kit.column(gap, [..])`, `kit.pile([..])`, `kit.space(wide, high)`, `kit.rest()` | beside, below and over each other; room, and what is left of the room |

Behind any part: `.on(PLATE)` puts it on a plate (a colour, clear, round, with an edge, a shadow, a tail, a torn rim, or a picture whose rim keeps its shape), `.turned(-4.0)`, `.grows(1.2)`,
`.seen(0.5)`, `.moved(0.0, 8.0)`, `.lies(.Start)`, `.least(200.0, 0.0)`. Lengths: the shorter side of the picture is 720, on every screen.

**There is no fade and no animation to switch on.** `.seen`, `.moved` and the rest take a number, and the number is yours: how long the line has left (`g.say.left`), how near the gate is
(`kit.away(LEVEL, "gate")`), the tick (`api.World.tick()`), a field of `State`. The picture glides between two ticks by itself.

## Where it stands

| Place | |
|---|---|
| `kit.on_screen("goal", 0.0, 1.0, part)` | by shares of the safe picture: 0, 0 is its upper left corner, 0.5, 1 the middle of the foot. What a phone's notch or a round corner hides is not in it |
| `kit.at_place("wheel", kit.at(2.0, 1.4, 6.0), part)` | on a place in the world |
| `kit.over("guard", 0.3, part)` | over a thing or a person of the level, by its name, so far above it |
| `kit.over_all("veil", part)` | over the whole picture: a veil, a card |

`kit.Mark { .., ..kit.at_place(..) }` says the rest: `right` and `down` move it off its place, `rim` is what it does when its place is out of sight (`.Goes`, `.Stays` at the rim, `.Points { long, tone }` with an
arrow), `thread` draws a line from it to its thing, `off_player: .Some(20.0)` keeps it so far off the player's figure while the camera turns, `covers: true` says that it is meant to cover.

## When the game is stopped

Escape, or the pad's Menu, stops the game: no tick runs, and the tape does not know of it. Then `f.paused` is `.Some(at)`, and what you hand over is the menu: its `marks`, and in `menu` one `kit.Entry` for each thing one can
choose from `.GoesOn`, `.Leaves`, `.Rate` (the picture rate, with left and right to change it), or `.Presses("torch")`, which is an action of the game's pressed in the next tick, so that starting again or a torch is a choice as well. `at` is the one that is chosen now.
With an empty `menu` Escape stops and goes on.

## Before the first click

A browser gives a game its sound and the mouse only after somebody has clicked or pressed a key. Until then `f.waits` is true, on a page and never in an app: say there what the hands do, and that one may click.
The page itself puts nothing over your game.

## Look at it

```sh
./duniya swap
./duniya step 430 --to gate
./duniya look                       # the words are on it, as the player sees them
./duniya look --screen 1170x2532    # a phone held upright; --screen 1280x800, or any other
./duniya look --pad                 # with a pad in the hand
./duniya look --fingers             # with fingers: `f.fingers`, and the areas they are taken in (TOUCH.md)
./duniya look --menu 0              # with the game stopped and the first entry chosen
```

`look` says how much of the picture is covered, and `ON THE SCREEN` what is wrong: too faint on this very picture, too small, cut off, two marks on one place, outside the safe picture, over the player's figure or
their head, over the thing it is about. It cannot say whether it is good.

A face is a `.ttf` or `.otf` file in a folder `faces` beside `game`, a picture a `.png`; name both in `FILES`. Beside them goes a `credits.txt` that says who made them and on which terms they may be given
away: `app` and `page` ask for it. Letters under the SIL Open Font License may be given away with a game.

## Two games that are not this one

The same yard, the same gate and the same tick, dressed twice. Each is a whole `game/src/words.blood`. They are here to show how far apart two can be, and are **nobody's look to keep**.

### Quiet

Thin letters with serifs, no plate anywhere, hairlines. The faces are Cormorant Garamond Light and Light Italic: put them into `faces/light.ttf` and `faces/light-italic.ttf`.

```blood quiet
/// WHAT STANDS ON THE SCREEN, quietly: thin letters with serifs, no plate anywhere, hairlines, and much left empty. A prompt hangs in the air beside its thing.
namespace game

pub const FILES: Vec<str> = ["faces/light.ttf", "faces/light-italic.ttf"]
const UPRIGHT: str = "faces/light.ttf"
const ITALIC: str = "faces/light-italic.ttf"

const BONE: kit.Tone = kit.Tone { hex: 0xf4efe4 }
const DUSK: kit.Tone = kit.Tone { hex: 0x04060a }
/// Thin strokes want a dark breath around them that is wide and soft.
const LETTERS: kit.Ink = kit.Ink { size: 30.0, tone: BONE, face: UPRIGHT, shade: kit.Tone { hex: 0x030508, covers: 0.96 }, soft: 9.0 }
const HAIR: f32 = 1.3

fn screen(g: State, f: kit.Frame) -> kit.Screen needs { api.World } {
    if f.paused is .Some(at) { return pause(at) }
    let out = kit.Screen {}
    // The name of the place, for its first seconds, and then what there is to do.
    let t = api.World.tick().to_f32() / 60.0
    let title = std.f32.clamp(t / 1.5, 0.0, 1.0) * std.f32.clamp(6.0 - t, 0.0, 1.0)
    if title > 0.0 { out.marks.push(kit.on_screen("title", 0.5, 0.2, kit.column(6.0, [
        kit.words("The Yard", kit.Ink { size: 104.0, apart: 0.02, ..LETTERS })
        kit.lines([kit.point(0.0, 0.0), kit.point(220.0, 0.0)], HAIR, BONE).shaded(DUSK.thin(0.8), 4.0)
        kit.words("a quarter past two, and raining", kit.Ink { size: 28.0, face: ITALIC, ..LETTERS })
    ]).seen(title))) } else if !g.opened { out.marks.push(goal("find the way out")) }
    if g.say.left > 0 { out.marks.push(line(g.say)) }
    // It comes as one comes nearer: how far it is seen is a number like any other.
    if !g.opened { let near = std.f32.clamp((2.7 - kit.away(LEVEL, "gate")) / 0.5, 0.0, 1.0); if near > 0.0 { out.marks.push(prompt("use", "Open the gate", kit.at(-0.75, 1.55, 6.1)).seen(near)) } }
    out
}

/// The key in a thin ring that is as long as its name, what it does, and a hairline to the place it is about.
fn prompt(key: str, does: str, place: kit.V3) -> kit.Mark {
    let ring = kit.cap(key, kit.Ink { size: 23.0, ..LETTERS }).on(kit.Plate { tone: kit.CLEAR, round: 1000.0, pad: 11.0, pad_high: 5.0, edge: HAIR, edge_tone: BONE })
    kit.Mark {
        own_x: 0.0, own_y: 0.5, right: 96.0, down: -58.0, off_player: .Some(26.0)
        thread: .Some(kit.Thread { thick: HAIR, tone: BONE, dot: 6.0, shade: DUSK.thin(0.7), soft: 4.0 })
        ..kit.at_place("prompt", place, kit.row(14.0, [ring, kit.words(does, kit.Ink { size: 33.0, face: ITALIC, ..LETTERS })]))
    }
}

fn line(s: kit.Say) -> kit.Mark {
    let said = kit.words(s.line, kit.Ink { size: 37.0, face: ITALIC, lies: .Middle, even: true, line: 1.15, ..LETTERS }).within(720.0)
    let all = if s.who.is_empty() { said } else { kit.column(4.0, [kit.words(s.who.upper(), kit.Ink { size: 18.0, apart: 0.24, ..LETTERS }), said]) }
    kit.Mark { margin: 44.0, ..kit.on_screen("line", 0.5, 1.0, all.seen(std.f32.min(s.left.to_f32() / 40.0, 1.0))) }
}

fn goal(words: str) -> kit.Mark {
    kit.Mark { margin: 44.0, ..kit.on_screen("goal", 0.0, 1.0, kit.column(8.0, [kit.lines([kit.point(0.0, 0.0), kit.point(54.0, 0.0)], HAIR, BONE).shaded(DUSK.thin(0.8), 4.0), kit.words(words, kit.Ink { size: 25.0, face: ITALIC, ..LETTERS })]).lies(.Start)) }
}

fn pause(at: u32) -> kit.Screen {
    let entries: Vec<(str, kit.Entry)> = [("return", .GoesOn), ("leave the yard", .Leaves)]
    let (rows, menu): (Vec<kit.Part>, Vec<kit.Entry>) = ([], [])
    for i in 0..entries.len() {
        let on = i == at.to_u64()
        rows.push(kit.row(18.0, [
            kit.lines([kit.point(0.0, 0.0), kit.point(70.0, 0.0)], HAIR, BONE).seen(if on { 1.0 } else { 0.0 })
            kit.words(entries[i].0, kit.Ink { size: 46.0, face: if on { ITALIC } else { UPRIGHT }, ..LETTERS }).seen(if on { 1.0 } else { 0.6 })
        ]))
        menu.push(entries[i].1.clone())
    }
    kit.Screen { menu, marks: [kit.over_all("veil", kit.space(0.0, 0.0).on(kit.Plate { tone: DUSK.thin(0.7) })), kit.Mark { covers: true, ..kit.on_screen("menu", 0.62, 0.52, kit.column(10.0, rows).lies(.Start)) }] }
}
```

### Loud

Torn paper, tape, stickers and a fat brush. The face is Caveat Brush, `faces/brush.ttf`; `art/paper.png` is any sheet of paper with a torn rim, 26 dots of which are the rim.

```blood loud
/// WHAT STANDS ON THE SCREEN, loudly: torn paper, tape, stickers with a white rim, and a fat brush. Nothing lies straight, and everything throws a shadow.
namespace game

pub const FILES: Vec<str> = ["faces/brush.ttf", "art/paper.png"]
const BRUSH: str = "faces/brush.ttf"

const BLACK: kit.Tone = kit.Tone { hex: 0x1b1714 }
const WHITE: kit.Tone = kit.Tone { hex: 0xffffff }
const RED: kit.Tone = kit.Tone { hex: 0xbd2112 }
const YELLOW: kit.Tone = kit.Tone { hex: 0xffcf2e }
const BLUE: kit.Tone = kit.Tone { hex: 0x1d5fd0 }
const SHADOW: kit.Tone = kit.Tone { hex: 0x000000, covers: 0.55 }

fn hand(size: f32, tone: kit.Tone) -> kit.Ink { kit.Ink { size, tone, face: BRUSH, line: 1.0 } }
/// A sheet of the paper in `art/paper.png`: its torn rim keeps its width however large the sheet is.
const SHEET: kit.Plate = kit.Plate { picture: "art/paper.png", tone: WHITE, border: 26.0, wide: 26.0, pad: 34.0, pad_high: 26.0 }
/// A note cut out by hand, and a sticker with its white rim.
const NOTE: kit.Plate = kit.Plate { tone: YELLOW, round: 4.0, pad: 18.0, pad_high: 9.0, rough: 2.6, shade: SHADOW, soft: 12.0, right: 3.0, down: 6.0, tail: 44.0, tail_long: 90.0, seed: 4 }
fn sticker(tone: kit.Tone) -> kit.Plate { kit.Plate { tone, round: 1000.0, pad: 13.0, pad_high: 9.0, edge: 5.0, edge_tone: WHITE, shade: SHADOW, soft: 7.0, down: 4.0 } }

fn screen(g: State, f: kit.Frame) -> kit.Screen needs { api.World } {
    if f.paused is .Some(at) { return pause(at) }
    let out = kit.Screen {}
    // The name of the place comes down like a stamp.
    let t = api.World.tick().to_f32() / 60.0
    if t < 4.0 {
        let falls = 1.0 + 1.4 * std.f32.clamp(1.0 - t / 0.22, 0.0, 1.0)
        out.marks.push(kit.on_screen("title", 0.5, 0.2, kit.words("THE YARD!", kit.Ink { edge: 9.0, edge_tone: WHITE, shade: SHADOW, soft: 14.0, down: 8.0, ..hand(150.0, RED) }).turned(-6.0).grows(falls).seen(std.f32.clamp((4.0 - t) * 4.0, 0.0, 1.0))))
    } else {
        // Then what there is to do is slapped on, from beyond the rim.
        let off = -420.0 * std.f32.clamp(1.0 - (t - 4.0) / 0.18, 0.0, 1.0)
        out.marks.push(list([("get out of the yard", g.opened), ("don't get wet", false)], off))
        out.marks.push(tape(off))
    }
    if g.say.left > 0 { out.marks.push(line(g.say, f)) }
    // It jumps up when one is near, and wobbles a little: a number of the tick.
    if g.say.prompt is .Some(p) { out.marks.push(prompt(p, kit.at(-0.6, 1.3, 6.1), 2.5 * core.maths.sin(t * 5.0) - 3.0)) }
    out
}

fn prompt(p: kit.Prompt, place: kit.V3, turn: f32) -> kit.Mark {
    let key = kit.cap(p.key, hand(38.0, WHITE)).on(sticker(RED)).turned(-5.0)
    kit.Mark { own_x: 0.0, right: 70.0, down: -84.0, off_player: .Some(20.0), turn, ..kit.at_place("prompt", place, kit.row(12.0, [key, kit.words("${p.does}!", hand(44.0, BLACK))]).on(NOTE)) }
}

fn line(s: kit.Say, f: kit.Frame) -> kit.Mark {
    let said = kit.words(s.line, kit.Ink { lies: .Middle, even: true, ..hand(46.0, WHITE) }).within(430.0).on(kit.Plate { tone: BLACK, round: 3.0, pad: 26.0, pad_high: 10.0, rough: 4.0, shade: SHADOW, soft: 12.0, down: 6.0, seed: 9 }).turned(-1.2)
    // Who says it is a sticker on the strip's corner.
    let all = if s.who.is_empty() { said } else { kit.column(-10.0, [kit.words(s.who, hand(32.0, BLACK)).on(sticker(YELLOW)).turned(-4.0), said]).lies(.Start) }
    kit.Mark { margin: 26.0, off_player: .Some(16.0), ..kit.on_screen("line", 1.0, if f.wide < f.high { 0.32 } else { 1.0 }, all.moved(0.0, 160.0 * (1.0 - std.f32.min(s.left.to_f32() / 8.0, 1.0)))) }
}

/// What there is to do, on a sheet, with a box before each that is ticked when it is done.
fn list(all: Vec<(str, bool)>, off: f32) -> kit.Mark {
    let rows: Vec<kit.Part> = [kit.words("To do", hand(44.0, RED))]
    for x in all {
        let box = kit.lines([kit.point(0.0, 1.0), kit.point(21.0, 0.0), kit.point(22.0, 21.0), kit.point(1.0, 22.0), kit.point(0.0, 1.0)], 3.0, BLACK)
        let tick = kit.lines([kit.point(3.0, 12.0), kit.point(11.0, 24.0), kit.point(30.0, 0.0)], 5.0, RED).seen(if x.1 { 1.0 } else { 0.0 })
        rows.push(kit.row(12.0, [kit.pile([box, tick]), kit.words(x.0, hand(31.0, BLACK))]))
    }
    kit.Mark { margin: 26.0, turn: -3.0, ..kit.on_screen("list", 0.0, 0.0, kit.column(3.0, rows).lies(.Start).on(SHEET).moved(off, 0.0)) }
}
/// A strip of tape that holds the sheet, over its corner.
fn tape(off: f32) -> kit.Mark {
    let strip = kit.space(86.0, 25.0).on(kit.Plate { tone: YELLOW.thin(0.72), pad: 0.0, pad_high: 0.0, rough: 3.0, torn: true, shade: SHADOW.thin(0.3), soft: 4.0, down: 2.0 })
    kit.Mark { margin: 4.0, right: 4.0, down: 20.0, turn: -37.0, covers: true, ..kit.on_screen("tape", 0.0, 0.0, strip.moved(off, 0.0)) }
}

fn pause(at: u32) -> kit.Screen {
    let entries: Vec<(str, kit.Entry)> = [("back to it", .GoesOn), ("I'm off", .Leaves)]
    let (rows, menu): (Vec<kit.Part>, Vec<kit.Entry>) = ([kit.words("HOLD ON!", hand(96.0, RED)).turned(-3.0), kit.space(0.0, 6.0)], [])
    for i in 0..entries.len() {
        let on = i == at.to_u64()
        // The one that is chosen is gone over with a marker.
        let marker = kit.Plate { tone: if on { YELLOW } else { kit.CLEAR }, pad: 20.0, pad_high: 2.0, rough: 4.0, torn: true, seed: 3 }
        rows.push(kit.words(entries[i].0, hand(54.0, BLACK)).on(marker).turned(if on { -2.0 } else { 0.0 }))
        menu.push(entries[i].1.clone())
    }
    kit.Screen { menu, marks: [kit.over_all("veil", kit.space(0.0, 0.0).on(kit.Plate { tone: BLUE.thin(0.55) })), kit.Mark { turn: 2.0, covers: true, ..kit.on_screen("menu", 0.5, 0.5, kit.column(6.0, rows).on(kit.Plate { pad: 70.0, pad_high: 50.0, ..SHEET })) }] }
}
```
