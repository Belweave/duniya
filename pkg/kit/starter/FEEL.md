# {{NAME}}: how it feels in the hand

The engine has no camera, no controls and no walk of its own taste. It has parts, and `game/src/feel.blood` puts some of them together. **Decide it before you build a level:** a corridor for a
camera behind a shoulder is too narrow for one from above, and a jump is as wide as the legs make it. The yard feels as it does because a game must come with something;
nothing else in it knows of that.

Every tick goes the same way, and each step of it can be yours:

| Step | The part | Or your own |
|---|---|---|
| What the hands do | `HANDS` names it and says which keys do it; `kit.hand(HANDS, 0)` reads it | `hand.pressed("use")`, `hand.down("run")`, `hand.axis(..)`, `hand.stick(..)` for any name of yours |
| What the body is to do | a `kit.Go`, from `hand.go("walk")`, and `kit.by_look`, `by_way`, `by_screen`, `by_wheel`: each a few lines in the engine's `pkg/kit/src/walk.blood`, to copy and change | any `kit.Steps { way, speed, faces, quick, jumps }` |
| Edges | `.round_corners()` past piers and posts, `.keeps_off(1.0)` off drops | leave them out: a game about falling wants neither |
| The legs | `kit.steps(steps, PACE)`: weight, start and stop are the numbers of `kit.Pace` | `start: 40.0, stop: 40.0, push: 60.0` turns on a coin; `start: 2.0, stop: 0.4` is ice |
| In the air | `kit.Pace`: `air`, how hard the stick still steers; `air_stop`, how fast one turns and stops up there; `weight`, how heavy. `kit.flings(LEVEL, "player", kit.at(0.0, 9.0, 0.0))` throws them: a spring, a second jump, a blow | a second jump, a moment after the edge, a hop as high as the key is held: the engine's `starters/hop/game/src/jump.blood`, one file to copy |
| The picture | a `kit.View`, anew in every tick | other numbers when something happens: it glides to them |
| The keys | the lines `kit.by(..)` of `HANDS` | any key for any of them, several for one; an action that nobody does here goes out of `does` |
| The pad shakes, the head turns | nothing, until you say `g.say.rumbles = .Some(kit.Rumble {})` or what HAND.md has, `g.say.head = .Some(kit.far_ahead(hand))` | |

Each piece below takes the place of the function of the same name in `feel.blood`, whole. `./duniya swap`, then `./duniya step 60 --walk right` and `./duniya look`.

## Through their eyes

```blood
fn view(_g: State) -> kit.View needs { api.World } { kit.View { boom: 0.0, shoulder: 0.0, above: 0.0, lag: 0.0, lag_up: 0.04, body: false, wide: 65.0, lowest: -80.0, highest: 80.0 } }
```

`moves` stays: the body faces where one looks.

## From high above, and the mouse turns nothing

Up on the stick is up in the picture. No walls are in the way of the camera, and it is long and narrow, so that the ground looks flat.

```blood
fn view(_g: State) -> kit.View needs { api.World } { kit.View { boom: 17.0, shoulder: 0.0, above: 0.0, round: .Some(0.0), up: .Some(-58.0), wide: 32.0, through: true, lag: 0.18, lag_up: 0.18 } }
```

```blood
fn moves(mut _g: State) needs { api.World } {
    let hand = kit.hand(HANDS, 0)
    let go = kit.Go { fast: hand.down("run"), soft: hand.down("softly"), jump: hand.pressed("jump"), ..hand.go("walk") }
    kit.steps(kit.by_screen(go, PACE, 0.0).round_corners().keeps_off(1.0), PACE)
}
```

## Cameras on the walls

Each stands in its place, follows with its head, and the picture is cut from one to the next. Up on the stick is away from whichever has them.

```blood
/// Which camera has them: beyond the round step it is the second.
fn camera() -> kit.Stand needs { api.World } {
    let me = kit.player()
    if me.z < 0.0 { kit.Stand { eye: kit.at(5.5, 3.4, -8.5), at: me, shot: 1 } } else { kit.Stand { eye: kit.at(-5.8, 4.0, 5.2), at: me, shot: 2 } }
}
fn view(_g: State) -> kit.View needs { api.World } { kit.View { stands: .Some(camera()), wide: 48.0 } }
```

```blood
fn moves(mut _g: State) needs { api.World } {
    let hand = kit.hand(HANDS, 0)
    let c = camera()
    kit.steps(kit.by_screen(hand.go("walk"), PACE, std.f32.atan2(c.at.x - c.eye.x, c.at.z - c.eye.z)).round_corners(), PACE)
}
```

## As one drives

A and D turn, W and S go, and the camera sits behind. For a cart, a boat, somebody heavy.

```blood
fn view(_g: State) -> kit.View needs { api.World } { kit.View { boom: 5.0, shoulder: 0.0, above: 0.6, round: .Some(api.World.walker(0).facing / kit.TO_RADIANS), up: .Some(-12.0), lag: 0.12, eases: 0.2 } }
```

```blood
fn moves(mut _g: State) needs { api.World } { kit.steps(kit.by_wheel(kit.hand(HANDS, 0).go("walk"), PACE), kit.Pace { start: 2.0, stop: 1.2, turn: 5.0, ..PACE }) }
```

## A body of your own

None of the styles: this one goes nowhere by the stick alone. A press of the jump button throws it a few metres the way the stick points, and then it has to breathe. One field more in `State`,
`breath: f32 = 0.0,`.

```blood
fn moves(mut g: State) needs { api.World } {
    let hand = kit.hand(HANDS, 0)
    let go = hand.go("walk")
    let way = go.way(go.yaw)
    if hand.pressed("jump") && g.breath <= 0.0 && go.push > 0.3 { g.breath = 0.9; g.say.rumbles = .Some(kit.Rumble { strong: 0.3 }) }
    g.breath = std.f32.max(g.breath - 1.0 / 60.0, 0.0)
    let bursts = g.breath > 0.65
    kit.steps(kit.Steps { way, speed: if bursts { 12.0 } else { 0.0 }, faces: if go.push > 0.0 { .Some(std.f32.atan2(way.x, way.z)) } else { .None }, quick: 20.0 }, kit.Pace { start: 30.0, stop: 9.0, push: 90.0, ..PACE })
}
```

## No person at all

The player may be a thing: a marble, a cart, a boat, something that flies, or only a hand over a table. In the level `who: .Nobody` in place of `start`, `facing` and `player`: then no body is made, no legs come with it, no steps, no
height, and no tick is spent on one. What moves the thing is yours. One piece more in the level's `pieces`,

```blood
        kit.ball(kit.at(2.6, 0.45, -3.0), 0.45, kit.STEEL).loose(2.0).named("marble").touched(0.8, 0.3),
```

and here a view that is about it and a hand that leans on it. `touched` is how it grips and how it bounces. The yard's gate asks where the player is: with nobody there it asks for the marble,
`kit.apart(LEVEL, "gate", "marble") < 2.2`.

```blood
fn view(_g: State) -> kit.View needs { api.World } { kit.View { about: .Some(kit.piece_now(LEVEL, "marble")), boom: 14.0, shoulder: 0.0, above: 0.0, round: .Some(0.0), up: .Some(-50.0), wide: 32.0, through: true, lag: 0.15, lag_up: 0.3 } }
```

```blood
fn moves(mut _g: State) needs { api.World } {
    let go = kit.hand(HANDS, 0).go("walk")
    let v = kit.speed_of(LEVEL, "marble")
    let _ = kit.pushes(LEVEL, "marble", go.way(0.0).scale(8.0 * go.push).sub(kit.at(v.x, 0.0, v.z).scale(0.7)))
}
```

`kit.lies_in(LEVEL, "MARK", "marble")` asks whether it lies in a mark, `kit.hit(LEVEL, "marble")` how hard it was hit, `kit.puts_piece` puts it back. Whatever takes a person for granted, `kit.player()`, `kit.stands_in(..)`, stops the tick with `nobody-here` and says what to ask instead. One who walks and
then gets into the cart stays in the level: `let _ = kit.becomes(LEVEL, "cart")` in `after`, in every tick in which they sit in it, and `body: false` in the view. Cards on a table are in PLACES.md. A whole small game of this kind is the example `marble` of Duniya 0.1.0.

## Edges

`./duniya roam` sends somebody everywhere in the level by real hands, in every state of the gates it can bring about, and says where they fell out of it, where they got in and never out, and how high they
got. Each comes with a tape that does it again. Run it when the level is made, and again when it is changed. What a fall means is yours. One field in `State`, `footing: kit.Footing = kit.Footing {},`,
and in `after`:

```blood
    g.footing.minds()
    if g.footing.fell(6.0) { g.footing.puts_back(LEVEL, mut g.say) }
```

## Somebody has the camera in the hand

The same over the shoulder, and somebody walks behind them with it: it breathes, takes a step for each of theirs, leans into a stop. It is only seen: aim, the torch, `kit.is_seen` and the way of the
stick know nothing of it. `by` may be any `kit.Support`, `sway` says how much of each part there is, and `part` how much now: more for one who runs or is hurt, none for one who aims.

```blood
fn view(g: State) -> kit.View needs { api.World } {
    kit.View { boom: 2.6, shoulder: 0.5, wide: 55.0, steady: g.steady, held: .Some(kit.Held { by: .Shoulder, sway: kit.Sway { steps: 0.8 } }) }
}
```

**Some players get sick of it.** `steady` is theirs: 0 is all of it, 1 none, here and in every shot of a scene. A field of `State`, an action in `does`, a line for it in the way of the keys, and at the end of `moves` what it does:

```blood
    steady: f32 = 0.0,
```

```blood
    kit.button("steady")
```

```blood
    kit.by("steady", "H")
```

```blood
    if hand.pressed("steady") { g.steady = if g.steady < 1.0 { 1.0 } else { 0.0 } }
```

## Other hands

The names in `HANDS` are yours, and so is how many there are. `kit.button` is down or not, `kit.axis` goes from -1 to 1, `kit.stick` is two of them, `kit.look` a stick that turns the look. An input that
does two things, one that is none, and an action that nothing does are refused by `load`, `swap` and every other command, with the names.

**Two at one screen.** Each half of the keyboard is a way, and a pad is one, so all three are free for whoever presses something of theirs first: they sit down at the lowest free seat, and `seats` says how many there are.

```text
pub const HANDS: kit.Hands = kit.Hands {
    does: [kit.axis("steer"), kit.button("gas"), kit.button("horn")]
    ways: [
        kit.way("left keys", [kit.by("steer", "A D"), kit.by("gas", "W"), kit.by("horn", "Q")])
        kit.way("arrows", [kit.by("steer", "Left Right"), kit.by("gas", "Up"), kit.by("horn", "Enter")])
        kit.way("pad", [kit.by("steer", "pad.lstick.x"), kit.by("gas", "pad.rt"), kit.by("horn", "pad.west")])
    ]
    seats: 2
}
```

`for seat in 0u32..2 { let h = kit.hand(HANDS, seat); if h.here { .. h.axis("steer") .. } }` drives both. `h.here` is false while nobody sits there, and while their pad is pulled out: the next pad that comes finds the
seat again. `g.say.shuts_seats()` lets nobody new sit down, `g.say.frees_seat(1)` sends one away. A person of the level has a seat with `kit.person(..).at_seat(1)`, and then `h.go("walk")` moves them.
`./duniya step 60 --seat 1 --push steer:1 --hold gas` is the second one.

**The mouse as a pointer.** Say `g.say.frees_pointer()` in every tick in which it is free; without, it is caught and turns the look. `hand.pointer(0)` is where it is, with `.pressed`, `.down` and `.wheel`, and
`p.on(LEVEL)` is the name of the piece under it, `p.at_height(0.0)` where it meets the ground. The ray lies on the tape: a click hits the same thing in any window. `./duniya step 1 --point gate --click`.

**Letters.** `g.say.wants_letters()` in every tick in which one writes; then `if hand.types(mut g.name, 12) { .. }` keeps the line and says when Enter was pressed. The keys do nothing else meanwhile.
`./duniya step 30 --letters "Ada\n"`.

**Keys of the player's own.** Keep `mine: Vec<kit.Rebound> = []` in `State` and say `g.say.hands = g.mine.clone()` in every tick. `g.say.hears_input(0)` asks for the next key or button, `hand.heard()` is its name, and
`HANDS.rebinds(mut g.mine, "keys", "jump", key)` puts it in or says why not. The menu for it is yours.

**Fingers, a phone that is tilted or shaken.** `TOUCH.md`.

**When in the tick.** `hand.ago("jump")` is how many ticks before the end of this one it went down, 0.4 for one not half a tick old: for a game that judges a beat; `hand.late()` is how much later than said one hears, and `SOUND.md` has the small screen where a player sets the rest.

## How fast it may run

With nothing said there is one picture for every refresh of the screen. More of them, and the eye follows the hand sooner: in the light file, beside its lamps, `fine: kit.Fine { rate: .Free, ..kit.Fine {} }`
takes as many as the machine makes, and `rate: .AtMost(144)` at most so many. To let the player choose, put `("Pictures: ${f.rate.word()}", .Rate)` among the
entries of the menu: left and right go through 30, the screen's, 120, 144, 240 and free, and the choice is kept for the next play. A game with settings of its own says `g.say.runs_at(.AtMost(120))` in every tick.
`./duniya play --pace free`, `--pace display` or `--pace 144` counts before all of them, and answers how the system really shows the pictures.

**The world does not run faster.** It steps sixty times a second whatever is said, so tapes stay what they are. What you count, count in ticks or in `kit` seconds, never in pictures. In a menu that stands still and behind another
window it goes down to thirty by itself, and a page or a phone can only follow its own screen.
