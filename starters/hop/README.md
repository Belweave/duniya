# hop

Pip is round, lives in the sky, and has lost twelve seeds of light. Jump from island to island, find nine, and the tree blooms again. Five falls and the flower on its head is gone.

`duniya play` in this folder. **W A S D** or the arrows run, **Space** jumps and jumps once more in the air, the mouse looks round, **R** begins anew. With a pad: left stick, right stick, A, Y.

**Change these three first**, then `duniya swap`:

1. `game/src/jump.blood`, `LIGHT_UP: f32 = 17.0`: how light Pip is while the button is held. 9 is the moon.
2. `game/src/isles.blood`, the first lines of `ISLES`: move an island, add one. `duniya look --view above` shows all of them.
3. `game/src/light.blood`, `sun_high: 34.0`: 6 is evening, 70 is noon.

| File | Its one job |
|---|---|
| `jump.blood` | the jump: a second one in the air, a moment after the edge, a press that came too early, higher while held. It knows nothing of islands: **take it into any game** |
| `feel.blood` | the keys, how fast, and the camera, which comes round behind only when your hand has let go of it |
| `isles.blood` | where everything is |
| `things.blood` | what goes by itself: rafts, a plank that turns, stones that sink, mushrooms that throw, burrs that knock |
| `game.blood` | what is won and lost, and what is remembered |
| `pip.blood` | what Pip looks like, and all else the game shows |
| `light.blood`, `sound.blood`, `words.blood` | the morning; a band that has one more player for every three seeds; fat letters |

`make/whole-game.steps` plays it from the first tick to the blossom, as commands: `duniya load --replace`, then `duniya run make/whole-game.steps`. Moved an island? Change the line that goes there.
`tapes/whole-game.tape` is that play, and the engine's gate plays it again before every change (`tools/games.py hop`).

**Weak:** the body that runs is the engine's walker, 1.8 m high, and Pip is 1 m: nothing may hang low over a path. No fingers: `TOUCH.md` of a new game shows how. Nobody has played it with a pad in the hand, and nobody has heard it.
