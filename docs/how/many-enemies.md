# A hundred enemies that come for the player

Asked as: many enemies, enemies, a hundred enemies, enemy, horde, swarm of enemies, enemies that chase, zombies, wave of enemies, spawn enemies
![a crowd of green pillars round one in a raincoat](pictures/many-enemies.webp)

Each is two numbers and a line of rule: towards the player, away from who is too near, not through a wall. They are a list of your state and a form of the level, and have no body, so a hundred cost little: 15,000 ticks a second on eight threads of an x86-64 Linux machine, where 60 are wanted.

```blood
// level.blood, into `kit.Level`:
        forms: [kit.pillar(kit.at(0.0, 0.0, 0.0), 0.17, 1.1, kit.CLOTH.tinted(kit.rgb(0.20, 0.30, 0.12))).named("foe")]

// game.blood, into `State`:
    foes: Vec<Foe> = [],
    touched: u32 = 0,

// game.blood, at the end of `happens`:
    if g.foes.is_empty() { for i in 0u32..100 { g.foes.push(Foe { at: kit.at(-6.0 + 0.6 * (i % 20).to_f32(), 0.0, 1.0 + 0.8 * (i / 20).to_f32()) }) } }
    foes_go(mut g)

// foes.blood, a new file:
namespace game

@derive(Copy, std.Json) pub struct Foe { at: kit.V3, left: u32 = 3 }

fn foes_go(mut g: State) needs { api.World } {
    let you = kit.flat(kit.player())
    for i in 0..g.foes.len() {
        let me = g.foes[i].at
        let to = you.sub(me)
        let far = to.length()
        if far < 0.6 { if api.World.tick() % 30 == 0 { g.touched += 1 }; continue }
        let way = to.scale(1.3 / std.f32.max(far, 0.01))
        // Out of each other's way: whoever is nearer than 80 cm pushes.
        for k in 0..g.foes.len() {
            let off = me.sub(g.foes[k].at); let d = off.length()
            if k != i && d < 0.8 && d > 0.001 { way = way.add(off.scale(2.4 * (0.8 - d) / d)) }
        }
        // Each looks ahead in every fourth tick, and what is there turns it aside.
        let (next, knee) = (me.add(way.scale(1.0 / 60.0)), kit.at(0.0, 0.5, 0.0))
        if (i + api.World.tick()) % 4 == 0 && !kit.is_clear(me.add(knee), me.add(knee).add(way.scale(0.35))) { next = me.add(kit.at(way.z, 0.0, 0.0 - way.x).scale(4.0 / 60.0)) }
        g.foes[i].at = next
    }
}
// door.blood, into `table`:
    kit.shows<State>(mut t) { g => [kit.shown("foe", i, g.foes[i].at) for i in 0..g.foes.len()] }
```

```sh
./duniya swap
./duniya step 300
./duniya game-state touched
./duniya measure   # says ticks
./duniya look
```

**To be hit:** in [shooting.md](shooting.md), before `between`: the first foe within 0.4 m of the bullet loses one of `left`, and whoever has none goes out of the list. **Waves:** push more when the list is empty.

**What can go wrong:** they go straight and get stuck behind a long wall. A few who find their way through doors are people of the level: `people:` and `g.folk.follows(..)`, `duniya guide one who hunts`. From some hundreds on, asking every other one
is dear: keep them in cells of a metre and ask the nine round about. A level has at most 400 people, and a list of this kind has no limit but time.
