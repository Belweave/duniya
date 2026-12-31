# Random numbers

Asked as: random, random number, chance, dice, shuffle, spawn at a random place, random loot, seed, different every time

`api.World.draw()` is a large whole number, another each time. It lies on the tape: a game that is rewound or played again throws the same, so a fault that came by chance comes again.

```blood
// game.blood, into `State`:
    die: u64 = 0,
    order: Vec<u64> = [],
    stones: Vec<kit.V3> = [],
    loot: str = "",

// game.blood, at the end of `happens`:
    if g.order.is_empty() { throws_all(mut g) }

// chance.blood, a new file:
namespace game

/// From 0 up to 1, and never 1.
fn part() -> f32 needs { api.World } { (api.World.draw() % 65536).to_f32() / 65536.0 }
fn from_to(low: f32, high: f32) -> f32 needs { api.World } { low + (high - low) * part() }

fn throws_all(mut g: State) needs { api.World } {
    // A die: 1 to 6.
    g.die = 1 + api.World.draw() % 6
    // One of several, some seldom: of a hundred 70, 25 and 5.
    let n = api.World.draw() % 100
    g.loot = if n < 70 { "a nail" } else if n < 95 { "a coin" } else { "a ring" }
    // A shuffled pack: the last goes to one of all places, the one before it to one of those that are left.
    g.order = [i for i in 0u64..10]
    for k in 0u64..9 { let (i, j) = (9 - k, api.World.draw() % (10 - k)); let c = g.order[i]; g.order[i] = g.order[j]; g.order[j] = c }
    // Twenty places in the yard, no two nearer than a metre: thrown again until it fits, and not for ever.
    for _ in 0u32..400 {
        let p = kit.at(from_to(-6.5, 6.5), 0.0, from_to(-7.5, 5.5))
        let free = true
        for s in g.stones { if s.sub(p).length() < 1.0 { free = false } }
        if free && g.stones.len() < 20 { g.stones.push(p) }
    }
}
```

```sh
./duniya swap
./duniya step 1
./duniya game-state order   # says 9
./duniya game-state die
```

**Another game each time:** a new game begins with the same chance every time it is started, so that what you test is what you had. How a game that is begun again is dealt anew: `kit.another_deal()` in `again`
([health.md](health.md)); the same for everybody on one day is `kit.deal(20261230)`.
**What can go wrong:** ask for chance in `happens` or `after`, never where a picture is made: what is drawn is on no tape. A whole track or river from one number: `duniya guide a road from a number`.
