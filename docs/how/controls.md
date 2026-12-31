# Show the controls and soften a key

Asked as: pause menu controls, controls legend, steering, soft keys, digital input, gamepad symbols

A control has one source. Bind the action once. Give it a label wherever the player needs it.

```blood
const HANDS: kit.Hands = kit.Hands {
    does: [kit.axis("aim"), kit.button("open"), kit.button("aim keys")]
    ways: [
        kit.way("keys", [kit.by("aim", "A D"), kit.by("aim", "Left Right"),
            kit.by("open", "E Click"), kit.keys_for("aim keys", ["aim"])])
        kit.way("pad", [kit.by("aim", "pad.lstick.x"), kit.by("open", "pad.south")])
    ]
}
```

## On the screen

In the screen function, let `f` be the frame and `g.say` the game's Say.

```blood
let h = HANDS.with(g.say.hands)
let rows = h.legend(f, [("aim", "Aim"), ("open", "Open door")])
let page = kit.controls(rows, f, kit.Ink {}, kit.Ink {}, 160.0, 6.0)
out.marks.push(kit.on_screen("controls", 0.5, 0.45, page))
```

Call this each picture the menu is up. The frame says what was used last. There is a row for each action the current device can do, in the order requested. Keys include alternatives, pad faces use the engine's own strokes. For several sections call `legend` once per section. For your own layout, each row has `label`, `inputs` and `keys(f, ink)`. An optional last argument to `legend` names a particular way.

## In the tick

Keep a `kit.SoftKey` for each axis in the game's saved state. A key source such as `aim keys` is a regular recorded button. It follows the current bindings of the named actions. That is how a full stick can still be a stick. It costs one button for the whole list.

```blood
let h = kit.hand(HANDS, 0)
let aim = h.axis("aim")
if h.down("aim keys") || h.pressed("aim keys") || aim == 0.0 {
    let rate = kit.KeyRate {}.towards(kit.KeyRate { builds: 2.0, reach: 0.7 }, zoom)
    aim = g.key.tick(aim, 1.0 / 60.0, rate)
} else { g.key = kit.SoftKey {} }
```

Rates are units per second. `builds` is the rate with a key down after the gentle first `ramp` seconds. `returns` brings it home. `crosses` goes as far as centre on reversal. `reach` is the farthest it goes. Supply a final signed bias to `tick` to help it settle towards a moving target. Read the amount from `value`.

For a scripted keyboard drive, hold the marker alongside the axis. Two consecutive calls to `step 1 --hold "aim keys" --push aim=1` keep the marker down across both ticks. Ordinary buttons still lift for one tick when pressed anew.

For an action that should only be asked for by name, use `kit.scripted("skip")` in a way. There is no physical key for it and no legend row. A builder can still use `step 1 --press skip`. Keep existing actions in order and append new ones. Games that use ordinary bindings alone keep the same inputs.

Try [the bare starter](../../starters/bare/game/src/game.blood) and [keys and pad](keys-and-pad.md).
