# What the hand feels

A pad, or a phone that is played with fingers, can do more than shake: hum for as long as something lasts, knock, push back with its triggers, and do it at one side. **A new game says nothing of it.** Say it in every tick for as
long as it is so, as you say a lamp or a prompt: what is said no more ends by itself.

| | What it is | For |
|---|---|---|
| `g.say.hums(kit.Hum { name: "saw", strength: 0.2 })` | a feeling that lasts | a motor, wind, a current, somebody's grip |
| the same with `.each(0.3, g.gone)` | knocks that lie in a way, here every 30 cm. Slow they are knocks, fast they run into a hum, and one that is finer the faster it goes | planks, stairs, stones, a ratchet, rails |
| `.each_at(0.3, speed)`, `.every(0.5)` | the same where only the pace is known, or by seconds | a wheel, a saw, a clock |
| `.out_of("thunder")` | as strong as the low part of a sound of the level's, when it is heard | a drum, an engine, thunder |
| `g.say.knocks(kit.Knock { strength: 0.6 })` | once; with `seconds: 0.2` a short push | a blow, a latch, a step |
| `g.say.row([kit.Knock { .. }, kit.Knock { at: 0.1, .. }], 1.0)` | several with their times | a lock, a door that falls shut |
| `g.say.once("lock", [..], 1.0, kit.LEFT_HAND)` | the same at one side, and with a name for `duniya feel` | whatever you want to find again |
| `g.say.goes_round("heart", HEART, 0.8, 0.5)` | a row again and again, here every 0.8 s, while it is said | a heart, an alarm, a wheel out of true |
| `g.say.pushes(kit.RIGHT_HAND, .Wall { .. })` | how a trigger pushes back, by where it stands: `.Weight`, `.Wall`, `.Bow`, `.Buzz` | a gun, a brake, a bow |
| `g.say.lights_pad(kit.rgb(1.0, 0.2, 0.0))` | the pad's lamp | whose turn it is, how one is |

`strength` is a share of all that a pad can: **0.03 one hardly notices and misses when it stops, 0.15 is there, 0.4 is much, 1.0 is a blow.** `fine` is from dull, 0, to sharp, 1. `side` is from `kit.LEFT_HAND` to `kit.RIGHT_HAND`.
What goes on for minutes stays under 0.05 and moves with what happens; keep the strong for what is once. `./duniya words Hum`, `Knock`, `Push` and `Palm` say every field.

## Five games

Each piece stands behind `g.say.begin()` in `happens`; what it remembers is a field of `State`.

**A bow.** Heavier the further it is drawn; at the end of one's strength it trembles; let go, it is one sharp knock and a string that sings.

```blood bow-state
    drawn: f32 = 0.0,
```

```blood bow
    let draws = kit.hand(HANDS, 0).down("use")
    g.say.pushes(kit.RIGHT_HAND, .Bow { from: 0.1, to: 0.95, least: 0.1, most: 0.9 })
    if draws { g.drawn = std.f32.min(g.drawn + 1.0 / 50.0, 1.0) }
    if g.drawn > 0.7 { g.say.hums(kit.Hum { name: "trembles", strength: 0.5 * (g.drawn - 0.7), fine: 0.6, side: kit.LEFT_HAND, disorder: 1.0 }) }
    if !draws && g.drawn > 0.2 { g.say.row([kit.Knock { strength: 0.9, fine: 0.9 }, kit.Knock { at: 0.02, seconds: 0.18, strength: 0.25, fine: 0.8 }], g.drawn) }
    if !draws { g.drawn = 0.0 }
```

**A heartbeat in the dark.** Nothing is seen and nothing is heard; it goes faster and harder the nearer the thing behind the gate is.

```blood heart
    let fear = std.f32.clamp(1.0 - kit.away(LEVEL, "gate") / 9.0, 0.0, 1.0)
    let heart: Vec<kit.Knock> = [kit.Knock { strength: 1.0, fine: 0.05 }, kit.Knock { at: 0.17, strength: 0.6, fine: 0.05 }]
    if fear > 0.0 { g.say.goes_round("heart", heart, 1.0 - 0.55 * fear, 0.1 + 0.5 * fear) }
```

**Footsteps on ice.** Each step crunches, no two alike, first left and then right; and now and then it cracks further off.

```blood ice-state
    was: kit.V3 = kit.V3 {},
    gone: f32 = 0.0,
```

```blood ice
    let here = kit.player()
    let went = here.sub(g.was).length()
    if went < 1.0 { g.gone += went }
    g.was = here
    let left = (g.gone / 0.7).floor().to_i64() % 2 == 0
    g.say.hums(kit.Hum { name: "steps on ice", strength: 0.25, fine: 0.8, side: if left { -0.6 } else { 0.6 }, disorder: 0.5 }.each(0.7, g.gone))
    if (g.gone / 5.0).floor() != ((g.gone - went) / 5.0).floor() { g.say.row([kit.Knock { strength: 0.3, fine: 1.0 }, kit.Knock { at: 0.05, strength: 0.15, fine: 0.9 }, kit.Knock { at: 0.13, seconds: 0.3, strength: 0.12, fine: 0.1 }], 1.0) }
```

**A fishing line.** The reel ticks at each tooth, the fish nibbles before it takes, and then the line pulls at the side it runs to.

```blood line-state
    waits: u32 = 0,
```

```blood line
    g.waits = (g.waits + 1) % 600
    let reels = kit.hand(HANDS, 0).down("softly")
    if reels { g.say.hums(kit.Hum { name: "reel", strength: 0.12, fine: 1.0, side: kit.RIGHT_HAND }.each_at(0.02, 0.25)) }
    if g.waits == 200 || g.waits == 260 { g.say.row([kit.Knock { strength: 0.2, fine: 0.7 }, kit.Knock { at: 0.12, strength: 0.3, fine: 0.7 }], 1.0) }
    if g.waits > 320 {
        let runs = ((g.waits - 320).to_f32() * 0.05).sin()
        g.say.hums(kit.Hum { name: "the fish pulls", strength: 0.2 + 0.2 * runs.abs(), fine: 0.2, side: runs, disorder: 0.6 })
        g.say.pushes(kit.RIGHT_HAND, .Weight { from: 0.1, strength: 0.4 + 0.4 * runs.abs() })
    }
```

**A lift that starts.** A push up through the feet, a hum that is hardly there, a joint of the rails every three metres, and it sets down in two.

```blood lift-state
    high: f32 = 0.0,
    rides: bool = false,
```

```blood lift
    if kit.hand(HANDS, 0).pressed("use") && !g.rides { g.rides = true; g.high = 0.0; g.say.knocks(kit.Knock { seconds: 0.35, strength: 0.4, fine: 0.0 }) }
    if g.rides {
        g.high += 1.5 / 60.0
        g.say.hums(kit.Hum { name: "lift", strength: 0.05, fine: 0.15, rise: 0.5, fall: 0.3 })
        g.say.hums(kit.Hum { name: "rails", strength: 0.12, fine: 0.4 }.each(3.0, g.high))
        if g.high > 8.0 { g.rides = false; g.say.row([kit.Knock { strength: 0.5, fine: 0.2 }, kit.Knock { at: 0.14, strength: 0.25, fine: 0.2 }], 1.0) }
    }
```

## See it without a pad

You have no hand. `feel` goes over the last ticks once more and says what was in the player's:

```sh
./duniya step 600 --walk forward
./duniya feel --ticks 600
```

`BEGUN AGAIN AND AGAIN` is a knock that is said in every tick and not in the one in which it happens: they pile up. It answers with each side's mean and peak and for how much of the time it was over 0.2, a line for each name, what wears on a hand (`DRONE`: strong and never changing), and a picture: both hands against time, the triggers, a lane for each name.
Name a hum by what it is of, and the lanes read like a map. `--ticks 36000` is ten minutes in one picture. Whether it is pleasant only a hand can tell: say so to whoever has one.

## What a player has to say

Some want none of it, and some hands cannot bear it. One entry more in `pause`, in `words.blood`, and the player puts it anywhere from 0 to 100; it is kept from one play to the next, on a page too, and each step shakes once so that they feel it:

```blood entry
    entries.push(("Shaking: ${f.feels}", .Feels))
```

`pause` receives the frame `f` along with the selected entry `at`. A game with settings of its own says `g.say.feels_at(0.7)` in every tick. **Never let anything be told by the hand alone**: a pad may be off, or have no motor.
`g.say.palm(kit.Palm { ceiling: 0.6 })` keeps all of it together under a share of what the pad can; the triggers of a pad that cannot push hum lightly in their place with `stand_in: true`.

## What stops by itself, and what cannot be

At a pause, in the menu, behind another window, when the pad is pulled out, while no picture comes (a place that loads for seconds) and when the game ends everything stops. Nothing of it is in the world: with a pad and without one a tape comes to the same end.

| | A side of its own | Knocks | Triggers push back | Lamp |
|---|---|---|---|---|
| A Mac with a DualSense | yes | yes | yes | yes |
| A Mac with another pad | where Apple's framework says so | yes | no | where it has one |
| A page | the heavy motor is left and the light one right: it leans | a short swell | no | no |
| Linux | the same | the same | no | no |
| A phone in the hand | no | yes | no | no |

Words on the screen: `kit.cap("use", LETTERS)` writes "Square" on one maker's pad and "X" on another's by itself, and `kit.glyph("use", LETTERS)` draws the sign in a ring.
