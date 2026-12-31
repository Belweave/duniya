# Things to pick up, and a score

Asked as: pick up, collect coins, score, points, coins, items to collect, show a number on the screen, counter

Eight coins turn in the air. Whoever walks through one has it, and the number on the screen goes up.

```blood
// level.blood, into `kit.Level`:
        forms: [kit.pillar(kit.at(0.0, -0.02, 0.0), 0.17, 0.04, kit.Stuff { rough: 0.3, ..kit.WHITE }).turned(kit.at(90.0, 0.0, 0.0)).named("coin")]

// game.blood, into `State`:
    /// The coins that were taken, by number, and what they came to.
    taken: Vec<u64> = [],
    score: u32 = 0,

// game.blood, at the end of `happens`:
    for i in 0u64..8 {
        if g.taken.contains(i) || coin_at(i).sub(kit.player()).length() > 0.9 { continue }
        g.taken.push(i)
        g.score += 10
        g.say.plays(.Chime, coin_at(i), 0.5)
    }

// coins.blood, a new file:
namespace game

fn coin_at(i: u64) -> kit.V3 { kit.at(-2.05 + 0.14 * i.to_f32(), 1.0, -3.0 + 0.6 * i.to_f32()) }

fn coins(g: State) -> Vec<kit.Shown> needs { api.World } {
    let turn = api.World.tick().to_f32() * 3.0
    [kit.shown("coin", i, coin_at(i)).turned(kit.at(0.0, turn, 0.0)).tinted(kit.rgb(1.0, 0.62, 0.16)) for i in 0u64..8 if !g.taken.contains(i)]
}

// door.blood, into `table`:
    kit.shows<State>(mut t) { g => coins(g) }

// words.blood, into `screen`:
    out.marks.push(kit.on_screen("score", 1.0, 0.0, kit.number(g.score.to_f32(), 0, kit.Ink { size: 40.0, ..LETTERS })))
```

```sh
./duniya swap
./duniya step 260 --walk forward
./duniya game-state score   # says 80
./duniya look
```

**To change:** another form for each kind of thing, and what it gives beside its place. Scattered by chance: [chance.md](chance.md).
**What can go wrong:** a coin is only a picture, so nobody bumps into it and it falls through nothing: what counts is the distance in `happens`. The best score of yesterday is not kept yet: [saving.md](saving.md).
