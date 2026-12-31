# Health, harm, dying and starting again

Asked as: health, damage, lives, die, death, respawn, start again, restart, game over, hurt the player, checkpoint

A plate that burns takes a heart each half second. With none left the game begins again, in one tick, and knows how often that was.

```blood
// level.blood, into `let all`:
        kit.slab(kit.at(-3.4, 0.0, -2.0), kit.at(-1.4, 0.03, 0.0), kit.shining(kit.rgb(2.0, 0.3, 0.05)))
        kit.mark("burns", kit.at(-3.4, 0.0, -2.0), kit.at(-1.4, 1.5, 0.0))

// game.blood, into `State`:
    hearts: u32 = 3,
    /// Ticks in which nothing can hurt.
    safe: u32 = 0,
    deaths: u32 = 0,

// game.blood, in place of `after`:
fn after(mut g: State) needs { api.World } {
    if g.safe > 0 { g.safe -= 1 }
    if kit.stands_in(LEVEL, "burns") { hurts(mut g, 1) }
}
/// Everything that hurts comes through here: a bullet, a fall, a foe.
fn hurts(mut g: State, by: u32) needs { api.World } {
    if g.safe > 0 { return }
    g.safe = 30
    g.hearts = if g.hearts > by { g.hearts - by } else { 0 }
    g.say.plays(.Thud, kit.player(), 0.8)
    if g.hearts == 0 { g.deaths += 1; kit.again(if kit.marked("safe place") { "safe place" } else { "start" }) }
}
/// `was` is the state as it ended, `now` the one it begins again with: what is not brought along is as it was at the start.
fn again(was: State, mut now: State) needs { api.World } { now.deaths = was.deaths }

// door.blood, into `table`:
    kit.keeps<State>(mut t) { was, mut now => again(was, mut now) }

// words.blood, into `screen`:
    out.marks.push(kit.on_screen("hearts", 1.0, 0.0, kit.row(6.0, [kit.disc(18.0, if i < g.hearts { kit.tone(0xd8322a) } else { kit.tone(0x3a2a2a) }) for i in 0u32..3])))
```

```sh
./duniya swap
./duniya step 260 --walk forward
./duniya game-state deaths --equals 1
./duniya step 200 --to -2.4,-1.0
./duniya step 100
./duniya game-state deaths --equals 3
```

**To change:** `kit.marks("safe place")`, said once as somebody passes a point, is where they begin from the next time. A title that says that it is over is a field `over` and a mark in `words.blood` ([menu.md](menu.md)).
**What can go wrong:** without `safe` a touch takes all hearts in three ticks. `kit.stands_in` answers in `after` and not in `happens`.
