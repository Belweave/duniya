# A hit that is felt

Asked as: screen shake, camera shake, juice, game feel, hit stop, freeze frame, flash, impact, sparks, explosion, feedback

Four small things at the same moment: all stands still for a twentieth of a second, the camera jolts, the picture flashes, sparks fly. All of them are one number that goes back to 0. Here `use` strikes the crates under the roof.

```blood
// game.blood, into `State`:
    /// 1 at the moment of the blow, and 0 a third of a second later. And ticks in which nobody moves.
    blow: f32 = 0.0,
    still: u32 = 0,

// blow.blood, a new file:
namespace game

/// Everything that hits says so here, with where, and how hard from 0 to 1.
fn blow(mut g: State, at: kit.V3, hard: f32) needs { api.World } {
    g.blow = std.f32.max(g.blow, hard)
    g.still = 3
    g.say.plays(.Thud, at, hard)
    g.say.rumbles = .Some(kit.Rumble { strong: 0.8 * hard })
    g.say.moves(LIGHT, "hit-sparks", at, .None)
}
/// Called in every tick. The jolt is two waves of the tick, so it is the same when it is played again.
fn blow_fades(mut g: State) { g.blow = std.f32.max(g.blow - 0.05, 0.0); if g.still > 0 { g.still -= 1 }; g.say.dims(LIGHT, "hit-sparks", if g.blow > 0.6 { 1.0 } else { 0.0 }) }
fn jolt(g: State, speed: f32) -> f32 needs { api.World } { g.blow * g.blow * core.maths.sin(api.World.tick().to_f32() * speed) }

// light.blood, into `effects`:
        kit.sparks(kit.at(5.2, 0.6, -3.6), kit.at(-1.0, 2.5, 0.0)).named("hit-sparks").waits()

// feel.blood, in place of `view`:
/// Half a hand's breadth and a degree or two. `eases: 0.0`, or the camera would smooth it away.
fn view(g: State) -> kit.View needs { api.World } {
    kit.View { boom: 3.0 - 0.12 * g.blow, shoulder: 0.45 + 0.06 * jolt(g, 1.9), above: 0.1 + 0.05 * jolt(g, 2.7), wide: 57.0 - 2.0 * g.blow, eases: if g.blow > 0.0 { 0.0 } else { 0.12 } }
}

// feel.blood, in place of `moves`:
fn moves(mut g: State) needs { api.World } {
    let hand = kit.hand(HANDS, 0)
    let go = kit.Go { fast: hand.down("run"), jump: hand.pressed("jump"), ..hand.go("walk") }
    // For three ticks the legs do not hear the hand.
    if g.still == 0 { kit.steps(kit.by_look(go, PACE).round_corners(), PACE) }
    if hand.pressed("use") { blow(mut g, kit.player().add(go.looks()), 1.0) }
    blow_fades(mut g)
}

// words.blood, into `screen`:
    if g.blow > 0.7 { out.marks.push(kit.over_all("flash", kit.space(0.0, 0.0).on(kit.Plate { tone: kit.tone(0xffffff).thin((g.blow - 0.7) * 1.2) }))) }
```
```sh
./duniya swap
./duniya step 1 --press use
./duniya game-state blow --least 0.9
./duniya step 30
./duniya game-state blow --equals 0
```
**To change:** a kick for a touch and all of it for the last blow: `hard` is there for that. What is hit shows it too: `.tinted(..)` white for four ticks, and a push, `kit.pushes`.
**What can go wrong:** some players get sick of it: a setting that turns the jolt down is a factor in `jolt`. A flash more than three times a second can harm: keep it rare. `still` stops whom your code moves; what is loose flies on.
