# A jump that feels good

Asked as: jump, jumping, double jump, jump higher when held, coyote time, jump buffer, platformer jump, my jump feels floaty

Held longer it goes higher (0.3 m to 0.9). Pressed a moment before the ground or after the edge it still counts. Once more in the air it jumps again. A new game's jump has none of this.

```blood
// jump.blood, a new file:
namespace game
/// Ticks after the edge and before the ground in which it counts, 60 to a second; and how many jumps more in the air.
const LATE: u32 = 6; const EARLY: u32 = 7; const IN_THE_AIR: u32 = 1

/// Ticks since the ground, ticks since the button, and jumps that are left in the air.
@derive(Copy, Eq, Show, std.Json) pub struct Air { off: u32 = 99, asked: u32 = 99, left: u32 = 0 }

/// Before `kit.steps`: whether the legs jump in this tick.
fn Air.leaves(mut a: Air, hand: kit.Hand) -> bool needs { api.World } {
    let stands = api.World.walker(0).ground != api.NO_BODY
    a.asked = if hand.pressed("jump") { 0 } else { a.asked + 1 }
    a.off = if stands { 0 } else { a.off + 1 }
    if stands { a.left = IN_THE_AIR }
    if !stands || a.asked > EARLY { return false }
    a.asked = 99; a.off = 99
    true
}
/// Behind `kit.steps`: what is done in the air. Walked off an edge a moment ago, it counts as from the ground.
fn Air.flies(mut a: Air, hand: kit.Hand) needs { api.World } {
    let me = api.World.walker(0)
    if me.ground != api.NO_BODY { return }
    let late = a.off <= LATE && me.velocity.y <= 0.0
    if a.asked == 0 && (late || a.left > 0) {
        if !late { a.left -= 1 }
        a.asked = 99; a.off = 99
        let _ = kit.rises(0, PACE.jump, PACE)
    } else if me.velocity.y > 0.0 && !hand.down("jump") { let _ = kit.pulled(0, 32.0, PACE) } else if me.velocity.y <= 0.0 { let _ = kit.pulled(0, 15.0, PACE) }
}

// game.blood, into `State`:
    air: Air = Air {},

// feel.blood, in place of `moves`:
fn moves(mut g: State) needs { api.World } {
    let hand = kit.hand(HANDS, 0)
    let go = kit.Go { fast: hand.down("run"), jump: g.air.leaves(hand), ..hand.go("walk") }
    kit.steps(kit.by_look(go, PACE).round_corners(), PACE)
    g.air.flies(hand)
}
```

```sh
./duniya swap
./duniya step 14 --hold jump
./duniya step 2
./duniya step 1 --press jump
./duniya game-state air   # says "name": "left", "value": "0"
```

**To change:** `jump` in `PACE` (metres a second at the start: 4.2 is 0.9 m high, 6 is 1.8). `32.0` is how hard a jump that was let go is pulled down, `15.0` how quick the fall is; `kit.PULL`, 10, is the plain one.
**What can go wrong:** measure gaps with the jump you have, before you build a level of them.
