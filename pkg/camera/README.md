# camera

A third-person camera as plain sums: it follows with a lag, stands behind and beside, and stays out of walls. It holds no
world, reads no clock, draws nothing and is granted nothing (`caps: []`). It depends on `core` only.

```sh
blood test pkg/camera
```

```blood
let c = camera.Follow { rig: camera.Rig { boom: 3.0, shoulder: 0.4 } }      // a game's numbers
let look = camera.Look {}
// each picture:
look = look.turned(right, up, -1.2, 1.0)                                    // radians, from a stick or a mouse
let seen = c.look(camera.Subject { inside: head }, look, seconds) { from, radius, along => how_far_a_ball_gets(from, radius, along) }
draw(seen.pose)                                                             // eye, look, fov_y
```

| Name | What it is | Example |
|---|---|---|
| `Rig` | What a camera is like, in metres, seconds and radians: `boom`, `shoulder`, `above`, `lag`, `lag_up`, `lag_most`, `pull_in`, `ease_out`, `give`, `foresee`, `brisk`, `ball`, `feel`, `fov_y`. `lag`, `pull_in` and `ease_out` are half-times. | `camera.Rig { shoulder: -0.4 }` |
| `Look` | `yaw` (0 is +z, growing towards +x) and `pitch` (up). `ahead()`, `right()`, `turned(right, up, lowest, highest)`. | above |
| `Subject` | `inside`: a place in the followed one where the ball always fits. `cut: true` when they were put somewhere: the camera is there at once. The one stated cut. | `Subject { inside, cut: true }` |
| `Follow.look(who, look, seconds, free)` | The next picture. `free(from, radius, along)` answers from 0 to 1 how much of the way a ball gets; with `phys` it is `cast_sphere`'s `fraction`, or 1. It is asked some twenty times. | above |
| `Seen` | `pose`, `away` (from the eye to `inside`: when small, draw the followed one thinner or not at all), `blocked`, `jumped` (a cut that was not asked for). | `seen.away < 0.6` |
| `Pose` | `eye`, `look`, `fov_y`. | |
| `Aim`, `aim(eye, at, fov_y, fallback)` | A pose and how far what it looks at is: what a hand-over goes between. | `camera.aim(eye, at, 0.8, 0.0)` |
| `Handing.picture(player, other, authority)` | The picture between two cameras by who has control ([D-124](../../docs/decisions.md)), 0 to 1, each picture. Exact at both ends; the eye goes round what is looked at, and the way round is chosen once for each hand-over. | `h.picture(mine, scene, camera.eased(a))` |
| `Handing.choose(player, other, inside, ball, free)` | Before the first picture of a hand-over, if at all: the long way round where the short one is walled off. It asks some thirty times, once for each hand-over. | `h.choose(mine, scene, head, 0.2, free)` |
| `moved(authority, to, seconds, over)`, `eased(a)` | An authority on its way, and the number to give to `picture`. | `a = camera.moved(a, 1.0, dt, 1.8)` |
| `look_left(a)` | How much the player's look stick still counts while another has the picture. | `stick * camera.look_left(a)` |

**What is promised.** The eye never ends where the ball did not get to, so it is out of every wall by `Rig.ball`: held in a test
over 6,000 looks. And one look moves the eye by no more than the turn and the walk move it, and `give` on top (15 m/s: a
quarter of a metre at sixty looks a second): held in a test that turns round in corners and flush against walls, where the
whole is under 0.44 m. **The one exception** is a thing that comes between with no free way round it, a pile of crates one
runs past: then the eye is before it at once, and `Seen.jumped` says so.

**In a narrow place** the shoulder is given up in steps, 1.2 m before the boom would meet the door's side, and comes back after: a door 1.4 m
wide is passed with more than six tenths of the boom, at a walk and at a run, in its middle and 0.3 m beside it.

**A hand-over has no jerk.** In 1.8 s, from 24 sides of the player and with the look stick held over either way, the eye's step from one
picture to the next changes by less than 25 mm at sixty a second and the turn's by less than 0.012 radians: held in a test. In less
time it does not hold.

It goes round without looking where it goes: `in_sight(eye, inside, ball, a, free)` then draws the eye in as far as a wall between it and the
followed one asks. There the eye may change its speed at once, as it may in play.

**Not here.** Where a scene's own camera stands is not looked at: it is placed by hand, best where it sees the followed one. Shake, an aiming rig, two people framed, a stack of rigs ([chapter 15](../../docs/design/15-characters.md), section 3).
