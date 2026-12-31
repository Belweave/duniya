# A boss with a health bar and phases

Asked as: boss, boss fight, health bar, enemy health, phases, attack pattern, telegraph, big enemy

It walks at the player. With half its strength gone it does something else: it stops, glows for a moment, which is the warning, and charges. `use` strikes it when near. The number of its state says which phase it is in, and nothing else does.

![a red ball as high as a man, and its bar at the top](pictures/boss.webp)

```blood
// level.blood, into `kit.Level`:
        forms: [kit.ball(kit.at(0.0, 0.0, 0.0), 0.9, kit.Stuff { colour: kit.rgb(0.25, 0.05, 0.05), glow: kit.rgb(5.0, 0.6, 0.1), rough: 0.4 }).named("boss")]

// game.blood, into `State`:
    boss: Boss = Boss {}, struck: u32 = 0,
// game.blood, at the end of `happens`:
    boss_goes(mut g)
// boss.blood, a new file:
namespace game
const STRONG: u32 = 10
@derive(Copy, Eq, Show, std.Json) pub enum Phase { Walks, Warns, Charges, Gone }
/// `clock` is how many ticks this phase has gone on, and `way` where a charge goes.
@derive(Copy, std.Json) pub struct Boss { at: kit.V3 = kit.V3 { x: 1.5, y: 0.9, z: 3.0 }, way: kit.V3 = kit.V3 {}, left: u32 = STRONG, phase: Phase = .Walks, clock: u32 = 0 }
fn Boss.turns_to(mut b: Boss, p: Phase) { b.phase = p; b.clock = 0 }
fn boss_goes(mut g: State) needs { api.World } {
    let b = g.boss; if b.phase is .Gone { return }
    b.clock += 1
    let to = kit.flat(kit.player().sub(b.at)); let far = to.length()
    let way = to.scale(1.0 / std.f32.max(far, 0.01))
    match b.phase {
        .Walks => { if far > 1.3 { b.at = b.at.add(way.scale(1.1 / 60.0)) }; if b.left <= STRONG / 2 && b.clock > 90 { b.turns_to(.Warns) } },
        // It takes aim as the warning ends, so whoever steps aside then is missed.
        .Warns => { b.way = way; if b.clock > 45 { b.turns_to(.Charges) } },
        .Charges => {
            let next = b.at.add(b.way.scale(7.0 / 60.0))
            if b.clock > 60 || !kit.is_clear(b.at, next.add(b.way.scale(0.9))) { b.turns_to(.Walks) } else { b.at = next }
        },
        .Gone => {},
    }
    if kit.hand(HANDS, 0).pressed("use") && far < 2.2 { b.left -= 1; b.at = b.at.sub(way.scale(0.25)); g.say.plays(.Thud, b.at, 1.0); if b.left == 0 { b.turns_to(.Gone); g.say.tells("It is over.", 4.0) } }
    // `hurts(mut g, 1)` of docs/how/health.md goes here.
    if far < 1.2 && b.clock % 30 == 0 { g.struck += 1 }
    g.boss = b
}
fn boss_shown(b: Boss) -> Vec<kit.Shown> { if b.phase is .Gone { [] } else { [kit.shown("boss", 0, b.at).glows(if b.phase is .Warns { 1.0 } else { 0.08 })] } }

// door.blood, into `table`:
    kit.shows<State>(mut t) { g => boss_shown(g.boss) }

// words.blood, into `screen`:
    if !(g.boss.phase is .Gone) { out.marks.push(kit.on_screen("boss", 0.5, 0.0, kit.column(4.0, [kit.words("THE OLD KETTLE", LETTERS), kit.bar(g.boss.left.to_f32() / STRONG.to_f32(), 420.0, 12.0, kit.tone(0xc8321e), DARK.thin(0.7))]))) }
```
```sh
./duniya swap
./duniya step 420
./duniya step 2 --press use
./duniya game-state boss   # says "name": "left", "value": "9"
```

**To change:** a phase is a line in `Phase` and an arm of the `match`. Its body as a model of yours: `kit.model(..).named("boss")` among the forms. **What can go wrong:** a charge with no warning is felt as unfair, and nobody learns from it.
