# felt: what a hand is to feel, as plain numbers

`felt` mixes what a game says for hands into what one pad does, a tick at a time. It reaches no device and reads no clock: `kit` has the words a game says, `stage` hands them over, `host` gives what comes of it to the pads.

```blood
let mix = felt.Mix.new(felt.Rules { ceiling: 0.8 })
// in every tick:
let out = mix.tick(felt.Said { hums: [felt.Hum { name: "saw", strength: 0.3, grain: .Moving { every: 0.004, speed: blade } }] }, dt)
```

| Name | What it is |
|---|---|
| `Hum` | A feeling that lasts while it is said, and ends by itself in `fall` seconds. `strength`, `fine` (dull 0 to sharp 1), `side` (-1 left, 1 right) |
| `Grain` | Knocks in a hum, by metres of a way, by a pace, or by seconds. Slower than `Rules.apart` a second they are knocks, faster than `Rules.together` a hum that gets finer. They lie in the way: who goes back feels the same ones |
| `Row`, `Note` | Knocks and short hums with their times, once, or round and round while it is said by a name |
| `Push` | How a trigger pushes back by where it stands: `Weight`, `Wall`, `Bow`, `Buzz` |
| `Out` | What a pad does: a level for each side, the knocks of this stretch with their moments, the triggers, the lamp. `scaled(k)` is the player's own strength |
| `Swell.motors(out, dt)` | The same for a pad that has only a heavy and a light motor |

Several hums add as their squares do, for they know nothing of each other; all together stay under `Rules.ceiling`. The same words in the same ticks give the same feeling. `blood test pkg/felt` holds the mixing, the ceiling, the end of a hum, grains at five speeds, and the stop at a pause.
