# A platform that goes to and fro

Asked as: moving platform, platform, elevator, lift, platform that carries the player, conveyor, something that moves by itself

It goes between two places, waits at each, and whoever stands on it is carried along: the engine does that for every piece that `.goes()`.

```blood
// level.blood, into `let all`:
        kit.box(kit.at(-2.3, 0.1, -2.2), kit.at(1.8, 0.2, 1.8), kit.PLANKS).named("ferry").goes()

// game.blood, into `State`:
    /// How far over it is, 0 to 1, and which way it is going; ticks that it still waits.
    ferry: f32 = 0.0,
    over: bool = false,
    waits: u32 = 60,

// game.blood, at the end of `happens`:
    // 4.5 m to the side in three seconds, slow at both ends, and a second at each.
    kit.slide(mut g.ferry, LEVEL, "ferry", g.over, kit.at(4.5, 0.0, 0.0), 3.0)
    if g.ferry == if g.over { 1.0 } else { 0.0 } {
        if g.waits > 0 { g.waits -= 1 } else { g.over = !g.over; g.waits = 60 }
    }
```

```sh
./duniya swap
./duniya step 100 --to -2.3,-2.2
./duniya step 200
./duniya game-state ferry
./duniya game-state over   # says true
```

**A lift** goes up: `kit.at(0.0, 3.0, 0.0)`. One that comes when it is called sets `g.over` where a button is pressed. People of the level wait for one and ride it by themselves if it says where it rests: `.goes().rests().rests_by(..)`,
`duniya guide a lift`.
**Round and round:** `kit.turned_about(LEVEL, "wheel", middle, kit.at(0.0, 1.0, 0.0), g.angle)` with a number that grows. **Along a line of your own:** `api.World.set_target(kit.body(LEVEL, "ferry"), place.raw(), api.UPRIGHT)`, a place a tick.
**A belt** that stands still and carries is not there as a word.

**What can go wrong:** without a name and `.goes()` it stays where it is. What is put elsewhere at once, 5 m in a tick, throws whoever stands on it: move it by steps.
