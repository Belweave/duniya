# {{NAME}}: how it feels in the hand

The engine has no camera, no controls and no walk of its own taste. It has parts, and `game/src/feel.blood` puts some of them together. **Decide it before you build a level:** a corridor for a
camera behind a shoulder is too narrow for one from above, and a jump is as wide as the legs make it. The yard feels as it does because a game must come with something;
nothing else in it knows of that.

Every tick goes the same way, and each step of it can be yours:

| Step | The part | Or your own |
|---|---|---|
| What the hand does | `kit.hands(mut g.me)` gives a `kit.Hand`: the stick, where one looks, soft, fast, jump | `kit.pressed(g.me, .Use)`, `kit.held(..)` for any button |
| What the body is to do | `kit.by_look`, `by_way`, `by_screen`, `by_wheel`: each a few lines in the engine's `pkg/kit/src/walk.blood`, to copy and change | any `kit.Steps { way, speed, faces, quick, jumps }` |
| Edges | `.round_corners()` past piers and posts, `.keeps_off(1.0)` off drops | leave them out: a game about falling wants neither |
| The legs | `kit.steps(steps, PACE)`: weight, start and stop are the numbers of `kit.Pace` | `start: 40.0, stop: 40.0, push: 60.0` turns on a coin; `start: 2.0, stop: 0.4` is ice |
| The picture | a `kit.View`, anew in every tick | other numbers when something happens: it glides to them |
| The keys | `KEYS` | any key for any of them, two for one, none for what nobody does here |
| The pad shakes, the head turns | nothing, until you say `g.say.rumbles = .Some(kit.Rumble {})`, `g.say.head = .Some(kit.far_ahead(hand))` | |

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
fn moves(mut g: State) needs { api.World } {
    let hand = kit.hands(mut g.me)
    kit.steps(kit.by_screen(hand, PACE, 0.0).round_corners().keeps_off(1.0), PACE)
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
fn moves(mut g: State) needs { api.World } {
    let hand = kit.hands(mut g.me)
    let c = camera()
    kit.steps(kit.by_screen(hand, PACE, std.f32.atan2(c.at.x - c.eye.x, c.at.z - c.eye.z)).round_corners(), PACE)
}
```

## As one drives

A and D turn, W and S go, and the camera sits behind. For a cart, a boat, somebody heavy.

```blood
fn view(_g: State) -> kit.View needs { api.World } { kit.View { boom: 5.0, shoulder: 0.0, above: 0.6, round: .Some(api.World.walker(0).facing / kit.TO_RADIANS), up: .Some(-12.0), lag: 0.12, eases: 0.2 } }
```

```blood
fn moves(mut g: State) needs { api.World } { kit.steps(kit.by_wheel(kit.hands(mut g.me), PACE), kit.Pace { start: 2.0, stop: 1.2, turn: 5.0, ..PACE }) }
```

## A body of your own

None of the styles: this one goes nowhere by the stick alone. A press of the jump button throws it a few metres the way the stick points, and then it has to breathe. One field more in `State`,
`breath: f32 = 0.0,`.

```blood
fn moves(mut g: State) needs { api.World } {
    let hand = kit.hands(mut g.me)
    let way = hand.way(hand.yaw)
    if hand.jump && g.breath <= 0.0 && hand.push > 0.3 { g.breath = 0.9; g.say.rumbles = .Some(kit.Rumble { strong: 0.3 }) }
    g.breath = std.f32.max(g.breath - 1.0 / 60.0, 0.0)
    let bursts = g.breath > 0.65
    kit.steps(kit.Steps { way, speed: if bursts { 12.0 } else { 0.0 }, faces: if hand.push > 0.0 { .Some(std.f32.atan2(way.x, way.z)) } else { .None }, quick: 20.0 }, kit.Pace { start: 30.0, stop: 9.0, push: 90.0, ..PACE })
}
```

## No person at all

The player may be a thing: a marble, a cart, a boat, something that flies. No legs come with it, no steps, no height; what moves it is yours. One piece more in the level's `pieces`,

```blood
        kit.ball(kit.at(2.6, 0.45, -3.0), 0.45, kit.STEEL).loose(2.0).named("marble").touched(0.8, 0.3),
```

one line in `after`, `let _ = kit.becomes(LEVEL, "marble")`, and here a view with nobody in it and a hand that leans on it. `touched` is how it grips and how it bounces.

```blood
fn view(_g: State) -> kit.View needs { api.World } { kit.View { boom: 14.0, shoulder: 0.0, above: 0.0, round: .Some(0.0), up: .Some(-50.0), wide: 32.0, through: true, body: false, lag: 0.15, lag_up: 0.3 } }
```

```blood
fn moves(mut g: State) needs { api.World } {
    let hand = kit.hands(mut g.me)
    let v = kit.speed_of(LEVEL, "marble")
    let _ = kit.pushes(LEVEL, "marble", hand.way(0.0).scale(8.0 * hand.push).sub(kit.at(v.x, 0.0, v.z).scale(0.7)))
}
```

`kit.lies_in(LEVEL, "MARK", "marble")` asks whether it lies in a mark, `kit.hit(LEVEL, "marble")` how hard it was hit, `kit.puts_piece` puts it back. A whole small game of this kind is `examples/marble` in the engine.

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

**Some players get sick of it.** `steady` is theirs: 0 is all of it, 1 none, here and in every shot of a scene. A field of `State`, a key in `KEYS`, and at the end of `moves` what it does:

```blood
    steady: f32 = 0.0,
```

```blood
    kit.key("H", .Other),
```

```blood
    if kit.pressed(g.me, .Other) { g.steady = if g.steady < 1.0 { 1.0 } else { 0.0 } }
```
