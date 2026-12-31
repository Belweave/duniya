# A game seen from the side

Asked as: 2d, side view, platformer, side scroller, 2d platformer, flat game, sidescroller, camera from the side, two dimensions

![somebody on a row of brick blocks, seen from the side](pictures/side-view.webp)

The world stays one of three dimensions. The camera looks from the side through a long lens, and whoever is played is held on one line, so it plays as a flat one. Pictures laid on flat (sprites, tile maps) are not there yet:
[choose.md](../choose.md).

```blood
// level.blood, a new file:
namespace game

/// The line that everything happens on, as a z of the level; and what one stands on: from x to x, and how high its top is.
pub const LINE: f32 = 0.0
const GROUND: [(f32, f32, f32); 6] = [(-8.0, 3.0, 0.0), (0.0, 2.0, 0.8), (4.5, 7.0, 0.0), (7.8, 9.4, 0.7), (10.2, 11.8, 1.3), (12.6, 20.0, 0.0)]

fn level() -> kit.Level {
    let all: Vec<kit.Piece> = [kit.slab(kit.at(-12.0, -6.0, -5.0), kit.at(24.0, 9.0, -4.6), kit.PLASTER.tinted(kit.rgb(0.35, 0.42, 0.5)))]
    for (from, to, top) in GROUND { all.push(kit.slab(kit.at(from, -3.0, LINE - 1.2), kit.at(to, top, LINE + 1.2), kit.BRICK)) }
    kit.Level { name: "side", start: kit.at(-2.0, 0.0, LINE), facing: 90.0, pieces: all, open: 1.0 }
}
pub const LEVEL: kit.Level = level()

// light.blood, into the look:
    sun: kit.rgb(2.0, 1.8, 1.5)
    sun_high: 48.0
    sun_way: 20.0

// feel.blood, in place of `view`:
/// 20 m off and looking along -z, so that right on the stick is right in the picture. A narrow lens makes near and far alike.
fn view(_g: State) -> kit.View needs { api.World } { let x = kit.player().x + 1.5; kit.View { stands: .Some(kit.Stand { eye: kit.at(x, 4.0, LINE + 20.0), at: kit.at(x, 1.8, LINE) }), wide: 20.0 } }

// feel.blood, in place of `moves`:
fn moves(mut _g: State) needs { api.World } {
    let (hand, me) = (kit.hand(HANDS, 0), kit.player())
    // To the side only; and whoever is off the line, by a crate or a corner, is drawn back to it.
    let (x, off) = (hand.go("walk").x * 4.0, std.f32.clamp((LINE - me.z) * 6.0, -3.0, 3.0))
    let long = (x * x + off * off).sqrt()
    let faces: Option<f32> = if x > 0.4 { .Some(1.5707963) } else if x < -0.4 { .Some(-1.5707963) } else { .None }
    kit.steps(kit.Steps { way: if long > 0.01 { kit.at(x / long, 0.0, off / long) } else { kit.V3 {} }, speed: long, faces, quick: 16.0, jumps: hand.pressed("jump") }, kit.Pace { walk: 4.0, jump: 5.6, start: 20.0, stop: 16.0, push: 25.0 })
    if me.y < -2.0 { kit.again("start") }
}
```

```sh
./duniya load --replace
./duniya step 75 --walk right
./duniya step 14 --walk right --press jump
./duniya look   # says "player_part"
```

**To change:** a jump worth the name is [jump.md](jump.md). **What can go wrong:** what is loose is pushed off the line and stays there: make it `.goes()`.
