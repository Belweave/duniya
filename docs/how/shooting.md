# Bullets that hit things

Asked as: shoot, shooting, bullets, gun, fire a weapon, projectile, hit something, aim

Click and a bullet flies where one looks. It knocks over what is loose and is gone when it meets something.

```blood
// feel.blood, into `does`:
kit.button("fire")

// feel.blood, into the way `keys`:
            kit.by("fire", "Click")

// level.blood, into `kit.Level`:
        forms: [kit.ball(kit.at(0.0, 0.0, 0.0), 0.05, kit.shining(kit.rgb(6.0, 3.0, 1.0))).named("bullet")]

// game.blood, into `State`:
    bullets: Vec<Bullet> = [],
    shot: u64 = 0, hits: u32 = 0,

// game.blood, at the end of `happens`:
    shoots(mut g)

// bullets.blood, a new file:
namespace game
@derive(Copy, std.Json) pub struct Bullet { id: u64, at: kit.V3, way: kit.V3, left: u32 }

fn shoots(mut g: State) needs { api.World } {
    let hand = kit.hand(HANDS, 0)
    if hand.pressed("fire") {
        let (go, eye) = (hand.go("walk"), kit.player().add(kit.at(0.0, 0.6, 0.0)))
        let way = go.looks()
        g.shot += 1; g.bullets.push(Bullet { id: g.shot, at: eye.add(way.scale(0.5)), way, left: 120 })
        g.say.plays(.Click, eye, 1.0)
    }
    let flying: Vec<Bullet> = []
    for b in g.bullets {
        // Half a metre a tick is 30 m/s. All of it is asked for, so nothing is so thin that it is missed.
        let to = b.at.add(b.way.scale(0.5))
        if kit.between(LEVEL, b.at, to) is .Some(met) {
            g.hits += 1
            if !met.what.is_empty() { let _ = kit.pushes(LEVEL, met.what, b.way.scale(60.0)) }
        } else if b.left > 0 { flying.push(Bullet { at: to, left: b.left - 1, ..b }) }
    }
    g.bullets = flying
}

// door.blood, into `table`:
    kit.shows<State>(mut t) { g => [kit.shown("bullet", b.id, b.at) for b in g.bullets] }
```

```sh
./duniya swap
./duniya step 1 --press fire
./duniya step 60
./duniya game-state hits   # says 1
```

**To change:** foes are a list of your own: before `between`, look for one within 0.4 m of `to` ([many-enemies.md](many-enemies.md)). For the pad: `kit.by("fire", "pad.rb")` in its way. A thrown ball is a bullet whose `way` loses `0.16` of its y each tick.
