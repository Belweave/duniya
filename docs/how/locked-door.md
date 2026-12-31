# A door that needs a key

Asked as: locked door, a door that needs a key, unlock, open a door, key and lock, door

A key lies about. Whoever has it opens the door, and whoever has not is told so.

```blood
// level.blood, into `let all`:
        kit.box(kit.at(-4.6, 1.1, 3.0), kit.at(1.2, 2.2, 0.08), kit.WOOD).named("shed-door").goes()
        kit.box(kit.at(-5.3, 1.2, 3.0), kit.at(0.16, 2.4, 0.2), kit.STONE)
        kit.box(kit.at(-3.9, 1.2, 3.0), kit.at(0.16, 2.4, 0.2), kit.STONE)

// level.blood, into `kit.Level`:
        forms: [kit.box(kit.at(0.0, 0.0, 0.0), kit.at(0.05, 0.02, 0.22), kit.STEEL).named("key")]

// game.blood, into `State`:
    has_key: bool = false,
    unlocked: bool = false,
    shed: f32 = 0.0,

// game.blood, at the end of `happens`:
    locked_door(mut g)

// key.blood, a new file:
namespace game

const KEY: kit.V3 = kit.at(-2.0, 0.9, -2.6)

fn locked_door(mut g: State) needs { api.World } {
    if !g.has_key && kit.player().sub(KEY).length() < 0.9 { g.has_key = true; g.say.plays(.Click, KEY, 0.8); g.say.tells("A key. What is it for?", 3.0) }
    if !g.unlocked && kit.away(LEVEL, "shed-door") < 1.7 {
        g.say.offers("use", if g.has_key { "Unlock the door" } else { "Try the door" })
        if kit.hand(HANDS, 0).pressed("use") {
            g.unlocked = g.has_key
            g.say.plays(if g.has_key { .Creak } else { .Thud }, kit.at(-4.6, 1.1, 3.0), 1.0)
            if !g.has_key { g.say.tells("Locked.", 2.0) }
        }
    }
    // The hinge is the door's left edge; 95 degrees, in one second. It is a number of the state, so `rewind` shuts it again.
    kit.swing(mut g.shed, LEVEL, "shed-door", g.unlocked, kit.at(-5.2, 0.0, 3.0), 95.0, 1.0)
}
fn key_shown(g: State) -> Vec<kit.Shown> { if g.has_key { [] } else { [kit.shown("key", 0, KEY)] } }

// door.blood, into `table`:
    kit.shows<State>(mut t) { g => key_shown(g) }
```

```sh
./duniya swap
./duniya step 120 --to -2.0,-2.6
./duniya step 330 --to -4.6,1.6
./duniya step 70 --press use
./duniya game-state shed   # says 1.0
```

**To change:** a sliding door is `kit.slide(mut g.shed, LEVEL, "shed-door", g.unlocked, kit.at(0.0, 2.2, 0.0), 1.0)`; one that shuts again hands over `g.unlocked && near` in place of `g.unlocked`.
**What can go wrong:** `kit.shows` is one line for all that a game shows: with coins and foes too, add their lists together in it. A door in a wall wants a hole there: leave the wall out where it stands.
