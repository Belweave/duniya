# The player's progress, there again tomorrow

Asked as: save, saving, save game, save the progress, load a saved game, savegame, high score, remember between runs, persistent, continue later

**The engine keeps nothing on a player's disk yet**: a finished game begins anew each time it is started, and so do its settings. What works today, and the one way across a night:

| What you want | Today |
|---|---|
| begin again from a point of this evening | `kit.marks("bridge")` keeps the whole world in one tick, `kit.again("bridge")` is there again in one: [health.md](health.md). 16 points, 32 MB |
| best score, deaths, what was found, after beginning again | `now.best = was.best` in `again`: the same page |
| go on tomorrow | a code that the player writes down, as here |

```blood
// game.blood, into `State`:
    /// How far they are, 0 to 999; and what is typed in now.
    chapter: u32 = 0, typed: str = "", writes: bool = false,

// codes.blood, a new file:
namespace game
const SIGNS: str = "BCDFGHJKLMNPQRSTVWXZ"
/// Four letters for a number under 1000. Of 160 that somebody makes up one is right by luck: the fourth letter hangs on the others.
fn code_of(n: u32) -> str {
    let (out, left, sum) = ("", (n * 7 + 1234) % 8000, 3u32)
    for _ in 0u32..3 { let d = left % 20; out.push(SIGNS[d.to_u64()..d.to_u64() + 1]); sum = sum * 3 + d; left = left / 20 }
    let d = (sum % 20).to_u64()
    out.push(SIGNS[d..d + 1])
    out
}
fn number_of(code: str) -> Option<u32> { for n in 0u32..1000 { if code_of(n) == code.upper() { return .Some(n) } }; .None }

fn codes(mut g: State) needs { api.World } {
    let hand = kit.hand(HANDS, 0)
    if !g.writes { if hand.pressed("code") { g.writes = true; g.typed = ""; g.say.tells("Yours is ${code_of(g.chapter)}. Type one, and Enter.", 9.0) }; return }
    // While it is said the keys write and walk nowhere.
    g.say.wants_letters()
    if hand.types(mut g.typed, 4) {
        g.writes = false
        if number_of(g.typed) is .Some(n) { g.chapter = n; g.say.tells("Chapter $n.", 3.0) } else { g.say.tells("No such code.", 3.0) }
    }
}

// feel.blood, into `does`:
kit.button("code")

// feel.blood, into the way `keys`:
            kit.by("code", "C")

// game.blood, at the end of `happens`:
    codes(mut g)
```

```sh
./duniya swap
./duniya step 2 --press code
./duniya step 8 --letters "LVFG\n"
./duniya game-state chapter   # says 42
```

**What can go wrong:** a code holds a number and no world: ask in `fresh` or at the first tick what chapter 42 begins with.
