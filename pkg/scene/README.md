# scene

Who has the camera and the figure, the player or a scene, and what a scene does with them. For any game with a figure and a
camera behind it. It knows nothing of scripts, physics or a room; the scripts are [`pkg/script`](../script/README.md)'s, and a game that has
no scenes uses those alone. It depends on `camera` and `core` and is granted nothing (`caps: []`).

```sh
blood test pkg/scene && python3 pkg/scene/tools/plant.py
```

**The idea** ([D-124](../../docs/decisions.md)). Control is a number from 0, the player's, to 1, the scene's: one for the picture and one for the figure. Both sides are
worked out in every tick and mixed by it. So there is no moment at which one stops and the other starts, and no jump to hide.

## In the game's half

```blood
control: scene.Control = scene.Control {}                          // in the state; std.Json and hash() are there

// what a script's actions do
g.control.take_eyes(c.inst, HIGH, 1.8)                             // the picture goes to the frame HIGH in 1.8 s
g.control.take_hands(c.inst, 0.6)                                  // the figure is the scene's in 0.6 s
g.control.go(scene.Spot { x: -6.2, z: 11.2, facing: 0.0 })         // it walks there, turns and stands
g.control.move_to(LOW, 2.5)                                        // the scene's camera goes to LOW in 2.5 s
g.control.turn_to(-1.57)
g.control.give_eyes(1.8)                                           // the picture goes back
g.control.give_hands(0.6)                                          // a second later: the figure too, and the scene has nothing any more

// each tick: after the scripts, before the walker is steered
g.control.tick(g.scripts.runs(g.control.by), DT)
let (wish, there) = g.control.steer(me, what_the_player_asks, DT)  // steer the walker by `wish`; `there` is true once
if there { g.scripts.post(script.event(Happens.There, ME)) }

// the host asks for the picture's part
api.entry(mut t, "view") { state, at => std.hot.try_with_box<State, u64>(state) { g => g.control.word(at) } ?? api.NONE }
```

`Frame { eye, at, fov_y }` is where a picture is taken from and what it looks at. `Anchor { at, yaw }.frame(f)` turns one that is measured from a door
or a table into one of the world, so that a scene can be put anywhere.

## In the host

```blood
let now = scene.View.of({ i => session.ask(mut world, "view", i) })          // after each tick
let v = scene.View.between(before, now, t)                                    // for a picture between two ticks
let pose = v.picture(mut handing, camera.Aim { pose: seen.pose, reach: seen.away })
if v.hurry { /* make the next tick at once, and show no picture until it is false */ }
```

## What is promised

- **The player always gets it back.** If the script that took something ends, is stopped at its limit or is dropped, `tick` gives everything
  back. A scene cannot forget it.
- **Nothing is left.** When all is given back, `Control` is as it was born, to the bit, and so is its hash.
- **Nothing is put anywhere at once**, but for a skip. A scene that takes the picture while another still gives it back moves the camera there.
- **To skip is to let time pass with no picture.** `skip` sets `hurry`; the host makes every tick up to `give_hands`, the same ticks a watched scene has, and
  shows none. So the world after a skipped scene is the world after a watched one, and no scene is written with skipping in mind. What it costs
  is the time of those ticks. Then the picture is the player's at once: a cut, and the only one.

## What is not here

The way to a `Spot` is a straight line, and a figure that is held up goes on trying: give the wait for it a `Ticks` beside it. One figure. A
camera's way through a wall is not looked for. The number is one for the whole figure: a scene that has only the head or one arm is
not built.
