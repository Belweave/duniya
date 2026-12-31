# Two on one sofa, a half of the picture each

Asked as: two players, split screen, local multiplayer, couch co-op, sofa, local co-op, second player, play together, two controllers, coop, multiplayer

![two people in the yard, each in a half of the picture](pictures/two-on-one-sofa.webp)

One has WASD, the other the arrows or a pad. Whoever presses something of theirs first sits down at the first free seat, and each has a body and a half of the picture.

```blood
// level.blood, into `kit.Level`:
        // The level's player has seat 0, and this is whoever sits down at the next.
        people: [kit.person("bo", kit.at(-0.9, 0.0, -4.4), 0.0).with(.Coat, kit.rgb(0.05, 0.15, 0.35)).at_seat(1)]

// feel.blood, in place of `HANDS`:
pub const HANDS: kit.Hands = kit.Hands {
    does: [kit.stick("walk"), kit.button("run"), kit.button("jump"), kit.button("use"), kit.button("torch"), kit.button("skip")]
    ways: [
        kit.way("left keys", [kit.by("walk", "W A S D"), kit.by("run", "Shift"), kit.by("jump", "Space"), kit.by("use", "E"), kit.by("torch", "F"), kit.by("skip", "Q")])
        kit.way("arrows", [kit.by("walk", "Up Left Down Right"), kit.by("run", "M"), kit.by("jump", "N"), kit.by("use", "Enter"), kit.by("torch", "L"), kit.by("skip", "K")])
        kit.way("pad", [kit.by("walk", "pad.lstick"), kit.by("run", "pad.rt"), kit.by("jump", "pad.south"), kit.by("use", "pad.west"), kit.by("torch", "pad.r3"), kit.by("skip", "pad.east")])
    ]
    seats: 2
}

// two.blood, a new file:
namespace game

/// Behind each of them, turned with them. With `kit.pane("both")` alone, and one view of the middle between them, it is one picture for two.
fn halves(_g: State) -> Vec<kit.Pane> needs { api.World } {
    [half(0, "left", 0.0), half(1, "right", 0.503)]
}
fn half(seat: u32, name: str, from: f32) -> kit.Pane needs { api.World } {
    let me = api.World.walker(seat)
    kit.pane(name).part(from, 0.0, 0.497, 1.0).of(seat).sees(kit.View { boom: 3.4, shoulder: 0.0, about: .Some(kit.from_raw(me.at)), round: .Some(me.facing / kit.TO_RADIANS), up: .Some(-10.0), eases: 0.25 })
}

// feel.blood, in place of `moves`:
/// Each drives their own: A and D turn, W and S go. A mouse is one, so nobody has it.
fn moves(mut _g: State) needs { api.World } {
    for seat in 0u32..2 {
        let hand = kit.hand(HANDS, seat)
        if hand.here { kit.steps(kit.by_wheel(kit.Go { fast: hand.down("run"), jump: hand.pressed("jump"), ..hand.go("walk") }, PACE), PACE) }
    }
}

// door.blood, into `table`:
    kit.panes<State>(mut t) { g => halves(g) }
```

```sh
./duniya load --replace
./duniya step 60 --seat 0 --walk forward
./duniya step 60 --seat 1 --walk forward
./duniya look
./duniya look --pane right   # says right
```

**To change:** one above the other is `.part(0.0, 0.0, 1.0, 0.497)`; four are `kit.cell(i, 2, 2, 0.006)`. A mark is one player's by `.seen_in("left")`. One picture for both leaves `kit.panes` out and has `about:` the middle of them in `view`. No bodies at all, two carts: `who: .Nobody`, and `hand` moves what you like.
**What can go wrong:** `kit.player()` is the first of them, everywhere: a gate that asks `kit.away` sees only them. Ask `kit.person_now(LEVEL, "bo")` for the other. Each half costs what its dots cost. Two at home, each at their own, over a line: not yet.
