# bare

Next to nothing: one box to jump and lean, seen by a camera that stands still.

```sh
./duniya play      # Space jumps, A and D lean. Try a tap and a hold.
```

All of it is `game/src/game.blood`, a hundred lines from top to bottom: what there is, the light, the bindings, what the game remembers, what happens in a tick, the camera, what is shown, the word.
The [controls guide](../../docs/how/controls.md) explains how the keyboard eases in and out while a stick goes straight through. Nobody walks here and nothing is loaded that the file does not ask for.

`plays.tape` is somebody's ten jumps: `./duniya tape-run plays.tape --anew`. It can be deleted, as can all but `game/`.

To measure the renderer without opening a window, run `./duniya load`, `./duniya step 60 --press jump`, then `./duniya pace`. The box keeps its contact shadow. Its light uses plain enlargement, fewer shadow samples and no reflections, motion blur or lens effects. Remove the `fine` line in `game/src/game.blood` to try the default lighting.
