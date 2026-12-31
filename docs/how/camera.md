# Another camera, and one that comes closer to aim

Asked as: camera, change the camera, zoom, zoom in, first person, third person, top down, camera distance, field of view, fov, isometric

The camera is one function, `view` in `feel.blood`, asked after every tick: it hands over numbers, and the picture glides to them. Here holding the right mouse button brings it over the shoulder.

```blood
// game.blood, into `State`:
    /// How far it has come closer, 0 to 1.
    aims: f32 = 0.0,

// feel.blood, into `does`:
kit.button("aim")

// feel.blood, into the way `keys`:
            kit.by("aim", "RightClick")

// feel.blood, into the way `pad`:
            kit.by("aim", "pad.lb")

// feel.blood, in place of `view`:
fn view(g: State) -> kit.View needs { api.World } {
    let k = kit.eased(g.aims)
    kit.View { boom: 3.0 - 1.9 * k, shoulder: 0.45 + 0.1 * k, wide: 57.0 - 17.0 * k, mouse: 0.18 - 0.08 * k }
}

// game.blood, at the end of `happens`:
    kit.fade(mut g.aims, kit.hand(HANDS, 0).down("aim"), 0.18, 0.25)
```

```sh
./duniya swap
./duniya step 30 --hold aim
./duniya game-state aims   # says 1.0
./duniya look
```

| Another game's camera | In `view` |
|---|---|
| through their eyes | `kit.View { boom: 0.0, shoulder: 0.0, above: 0.0, lag: 0.0, body: false, wide: 65.0, lowest: -80.0, highest: 80.0 }` |
| from above, turned by nothing | `kit.View { boom: 17.0, shoulder: 0.0, round: .Some(0.0), up: .Some(-58.0), wide: 32.0, through: true }`, with `kit.by_screen` in `moves` |
| on the slant, as a board game's | the same with `round: .Some(45.0), up: .Some(-35.0), wide: 18.0, boom: 30.0` |
| from the side | [side-view.md](side-view.md) |
| on a wall, in a place of its own | `kit.View { stands: .Some(kit.Stand { eye, at: kit.player() }) }`; another `shot:` number is a cut |
| about a thing and not a person | `about: .Some(kit.piece_now(LEVEL, "marble"))` |

Each of them, with the walk that goes with it, is a piece to put in: `FEEL.md` of the new game. `./duniya words View` says every number.

**What can go wrong:** a long `boom` in a narrow place: the camera is kept out of walls and comes close; `through: true` lets it look over them. Decide the camera before the level: a corridor for one is too narrow for another.
