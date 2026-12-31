# {{NAME}}: people, water, a scene, sounds of its own, lamps that move, clothes, a lift, minds of your own, a camera that somebody holds

Each piece can be put in as it stands, in this order, on top of the new game as it came. A test of the engine does so and plays it. `AGENTS.md` has the round
(change, `swap`, `step`, `look`) and the first six things.

## Somebody else

In `level.blood`, into `kit.Level {` at the end, behind `open: 0.55`. Their feet, and the way they face in degrees:

```blood
        people: [
            kit.person("guard", kit.at(-5.5, 0.0, 3.5), 90.0).dressed(kit.rgb(0.07, 0.10, 0.17), kit.rgb(0.04, 0.04, 0.05)).with(.Helmet, kit.rgb(0.1, 0.1, 0.11))
            kit.person("porter", kit.at(3.0, 0.0, -6.5), 0.0).with(.Jacket, kit.rgb(0.13, 0.08, 0.05)).with(.Cap, kit.rgb(0.05, 0.05, 0.06)).with(.Pack, kit.rgb(0.2, 0.14, 0.08))
        ]
```

In `game.blood`, fields of `State`:

```blood
    folk: kit.Folk = kit.Folk {},
    out: bool = false,
```

And `after`, whole. Whoever nothing is said of stands still.

```blood
fn after(mut g: State) needs { api.World } {
    g.folk.begin(LEVEL, g.torch)                     // first: who can be seen, and what can be heard
    if g.folk.goes(LEVEL, "porter", if g.out { kit.at(3.0, 0.0, 4.5) } else { kit.at(3.0, 0.0, -6.5) }, 1.3) { g.out = !g.out }
}
```

In `door.blood`, into `table`, so that `look` and `step` say what each of them does:

```blood
    kit.folk<State>(mut t) { g => g.folk.now(LEVEL) }
```

They find the way round walls, crates, each other and shut gates: an upright piece that `.goes()` is a door to them, open once it is out of the way. A crate that is pushed into
a doorway shuts it, and they take another door; when it is pushed away it is a way again. Of two who meet where there is room for one, one goes back and lets the other by. They do
not wade deeper than half a metre. `kit.mark("lawn", ..).closed()` is ground they keep off, until `g.folk.opens(LEVEL, "lawn", true)`. **When there is no way they say so**, in the first tick:
"Where there is no way", below. `step` has it in words: `"way": "there is no way to 3.0,0.0,4.5 now"`.

## One who hunts

In `game.blood`, above `State`. `kit.Hunter` has the rest of the numbers, each explained (`./duniya words Hunter`).

```blood
/// Where he walks, how fast, how far he sees and how near is caught.
const GUARD: kit.Hunter = kit.Hunter { round: [kit.at(-5.5, 0.0, 3.5), kit.at(4.0, 0.0, 3.5), kit.at(-5.5, 0.0, -2.0)], waits: 1.0, sees: 9.0 }
```

At the end of `after`:

```blood
    let guard = g.folk.hunts(LEVEL, "guard", GUARD)
    if guard.caught {
        g.say.speaks("The guard", "Out with you.", 3.0)
        let _ = kit.puts(LEVEL, "player", LEVEL.start, LEVEL.facing)
        g.say.looks = .Some(kit.Gaze { round: LEVEL.facing })
        g.folk.forgets(LEVEL, "guard")
    }
```

`guard.doing` is `.Walks`, `.Stands`, `.Wonders`, `.Chases`, `.Searches` or `.LooksRound`; `.sees`, `.after`, `.alert` and `.far` say the rest. He sees a player whose torch is
on from farther (`lit`). He hears steps by their speed and the ground, splashes, and things that fall, half as well through a wall; Q held is soft. What falls he goes to
see: throw something (`kit.throws(LEVEL, "NAME", kit.ahead().scale(7.0))`), or make a noise yourself: `g.folk.noise(kit.at(4.0, 0.0, 4.0), 12.0)`, between
`begin` and `hunts`. `waits_at: [0.0, 0.0, 8.0]` is another wait for each stop of the round. Change a number, `swap`, and he has it where he stands. When numbers are not
enough, his whole mind is yours to change: "The hunter, to be another", below.

## Asking the world

In `happens` or `after`. A place is `kit.at(..)`; distances in metres, angles in degrees.

| Ask | Answer |
|---|---|
| `kit.between(LEVEL, from, to)` | the first thing on the way: `.at`, `.far`, `.what`; or `.None` |
| `kit.is_seen(from, towards, 60.0, 12.0, place)` | whether a place is in a cone, with nothing between |
| `kit.TORCH.shines_on(LEVEL, "gate")`, `kit.TORCH.shines_at(place)` | what the light of the player's torch would fall on: ask while `g.torch` |
| `kit.lamp_shines_at(LEVEL, LIGHT, g.say, "lantern", kit.player())` | whether a lamp's light falls there; what is `.with` the lamp is not in its way |
| `kit.lamp_shines_on(LEVEL, LIGHT, g.say, "lantern", "gate")` | whether some of it falls on a piece: its middle, a side or a corner. Of a model, on what stands over its foot |
| `kit.stands_in(LEVEL, "bush")` | whether the player stands in a mark, or in a piece that is `.air()` |
| `kit.depth_of(LEVEL, "player")`, `kit.stepped_in_water(LEVEL, "player")` | metres of water over the feet; `.In` or `.Out` in the tick it happens (`after` only) |
| `kit.stands_on(LEVEL, "player")`, `kit.piece_now(LEVEL, "gate")`, `kit.person_now(LEVEL, "guard")` | what is under them; where a thing or a person is now |
| `kit.puts(LEVEL, "player", feet, degrees)` | puts somebody elsewhere at once; false if there is no room |

## Water

In `level.blood`, into the same place as `people`. Here it is a trough on the yard's floor with a rim round it, and what is in it floats.

```blood
        pools: [kit.Pool { low: kit.at(-6.6, 0.0, -0.6), high: kit.at(-4.6, 0.1, 1.4), name: "trough", most: .Some(0.8) }]
```

Into the list under `let all`:

```blood
        kit.slab(kit.at(-6.7, 0.0, -0.7), kit.at(-4.5, 0.9, -0.6), kit.STONE)
        kit.slab(kit.at(-6.7, 0.0, 1.4), kit.at(-4.5, 0.9, 1.5), kit.STONE)
        kit.slab(kit.at(-6.7, 0.0, -0.6), kit.at(-6.6, 0.9, 1.4), kit.STONE)
        kit.slab(kit.at(-4.6, 0.0, -0.6), kit.at(-4.5, 0.9, 1.4), kit.STONE)
        kit.box(kit.at(-5.6, 0.25, 0.4), kit.at(0.5, 0.4, 0.5), kit.WOOD).named("tub").loose(20.0)
```

At the end of `happens`: when the gate is opened, the trough fills. Say it once, when it is to begin.

```blood
    if g.opened && kit.water_level(LEVEL, "trough") < 0.2 && !kit.water_moves(LEVEL, "trough") { let _ = kit.fills(LEVEL, "trough", 0.75, 4.0) }
```

What is loose floats if it is lighter than its own size in water (a metre each way is 1000 kg), and can be stood on while it does.

`look: kit.DARK_WATER` in the pool makes a black mirror of it, for a night with lamps; without, it is clear, as by day, and any `kit.Stuff` of your own will do. **Nobody swims:** who goes in
walks on the bottom, over their head too. Put a rail round what is deep, or ask `kit.depth_of(LEVEL, "player")` in `after` and put them back with `kit.puts`.

What opens it may be a wheel. A piece that `.goes()` turns about any line, here one along z through its hub, one and a half times about in three seconds:
`kit.turns(mut g.wheel, LEVEL, "wheel", g.opened, HUB, kit.at(0.0, 0.0, 1.0), 540.0, 3.0)`, with `wheel: f32 = 0.0` in `State`. What goes round for ever has a number of
its own that grows: `kit.turned_about(LEVEL, "fan", HUB, kit.at(0.0, 0.0, 1.0), g.angle)`, in every tick.

## Lamps that move

In `light.blood`, into the list under `lamps`. In a hand, `at` does not count, and `to` is which way it shines, seen from `at`: here ahead and a little down.

```blood
        kit.Lamp { name: "hand", at: kit.at(0.0, 0.0, 0.0), to: .Some(kit.at(0.0, -0.45, 1.0)), colour: kit.rgb(22.0, 13.0, 5.0), wide: 130.0, soft: 0.9, reach: 10.0, glass: 0.07 }.carried("guard")
```

`wire: 1.2, sway: 6.0` hangs one on 1.2 m of wire and swings it by 6 degrees; `.turns(24.0)` turns a cone by 24 degrees a second. The game puts one elsewhere with
`g.say.moves(LIGHT, "alley", kit.at(..), .Some(kit.at(..)))`, in every tick it is not where the file hangs it. Shadow, beam, glass and hum go with it, and every
piece that is `.with` it and `.air()`, as a lantern of `RECIPES.md`. No hash
knows of it unless you ask `kit.lamp_shines_at`. What is in a hand has no name: it is where the lamp is, and `kit.lamp_now` says where that is.

**A lantern that throws shadows all round:** no `to`, and `round_shadow: true`. Standing, hanging, swinging or in a hand, it is the same word.

```blood
        kit.Lamp { name: "post", at: kit.at(-3.0, 2.4, 4.0), colour: kit.rgb(14.0, 9.0, 4.0), reach: 9.0, round_shadow: true, bulb: 0.05 }
```

`bulb` is how large the light is, in metres: at 0 a shadow is sharp everywhere, at 0.3, a paper lantern, it is soft a step behind what throws it. Frame, lid and
the arm it hangs from are `.with("post")` and throw none; what is not shuts the light in, and `look` says so. A lantern takes six maps of shadows and a cone one, out of one
store: six for the cones and six for each lantern, at most 24. Of more, those that matter most in the picture have them, and `look` names the rest under `asks`. The
light's `lamp_maps: kit.LampMaps { many: 12, dots: 2048 }` says how many there are and how fine. One at rest costs about a millisecond, one that moves a little more. What the
game shows by `kit.shows` throws its shadow there as the level's things do.

## A scene

In `game.blood`, above `State`. What happens when, in seconds from the beginning; `gives` is the last.

```blood
const OPENING: kit.Scene = kit.Scene { acts: [
    kit.after(0.0).looks(kit.at(5.0, 3.6, -5.0), kit.at(-2.0, 1.0, 3.0), 0.0)
    kit.after(0.5).tells("They lock up at ten.", 3.0)
    kit.after(1.0).looks(kit.at(-0.5, 2.0, -6.0), kit.at(-2.0, 1.2, 1.0), 3.0)
    kit.after(4.4).gives(1.8)
] }
```

A field of `State`, and in `moves` of `feel.blood` this line in place of `kit.steps(steps, PACE)`:

```blood
    playing: kit.Playing = kit.Playing {},
```

```blood
    g.playing.plays(OPENING, hand.pressed("skip"), steps, PACE, mut g.say)
```

In `door.blood`, `fresh` so that it is on from the very first picture, and a line into `table`:

```blood
    fn fresh(_seed: u64) -> State { State { playing: kit.opening(OPENING) } }
```

```blood
    kit.scene<State>(mut t) { g => g.playing.control }
```

One that begins later: leave `fresh` as it was and say `g.playing.begins()`. `.walks(place, degrees, 1.4)` walks the player to a spot, `.sends("porter", place, 1.4)`
somebody else (then `g.playing.people(LEVEL, mut g.folk)` in `after`, behind `begin`). Enter skips it, and the world is then as if it had been watched. While `g.playing.on()`
somebody still has the picture.

## Sounds of its own

This is for files that go round or are struck once. For sounds that change while they sound, made with no file, or kept to a beat: `SOUND.md`.

WAV files in a folder `sounds/` beside `game/`, and `sounds/CREDITS.txt` that says where each is from and on what terms: it goes into the app. In `level.blood`, beside `people`:

```blood
        sounds: [kit.sound("rain", "sounds/rain.wav").everywhere().loud(0.6), kit.sound("whistle", "sounds/whistle.wav")]
```

At the end of `after`:

```blood
    if guard.sees && guard.alert >= 1.0 && g.say.own.is_empty() && api.World.tick() % 90 == 0 { g.say.plays_own(LEVEL, "whistle", kit.person_now(LEVEL, "guard"), 1.0) }
```

A loop is `.at(kit.at(..))`, `.on("NAME")` of a piece or a person, or `.everywhere()`; `g.say.loud(LEVEL, "rain", 0.3)` turns it down, said in every tick. Walls muffle it and halls
ring with it as with the engine's own. `.speech()` marks a voice, and the rest is turned down under it. `./duniya listen` says what came of it: nobody here can hear.
On a page for a browser all of them come after the first picture, packed to a fifth; `.first()` is for the one that must be there before it. A noise like rain packs worst: `"whole": ["sounds/rain.wav"]`
in `page` of `app.json` sends it as it is.

## Clothes

The player and everybody else are dressed with the same words. In `level.blood`, in place of the line that begins with `player:`

```blood
        player: kit.you().dressed(kit.rgb(0.05, 0.05, 0.06), kit.rgb(0.03, 0.03, 0.04)).with(.Coat, kit.rgb(0.055, 0.032, 0.02)).of(.Leather).with(.Hat, kit.rgb(0.05, 0.04, 0.03)).with(.Scarf, kit.rgb(0.28, 0.03, 0.02)).with(.Boots, kit.rgb(0.03, 0.02, 0.015))
```

| Where | What to say |
|---|---|
| Over all, one of | `.Coat`, to under the knee, with a belt; `.Raincoat`, to the knee, its hood on the back unless there is a `.Hood` too; `.Jacket`; `.Shirt`. With none it is a long coat in the first colour of `.dressed(coat, legs)` |
| Below | trousers in the second colour of `.dressed`, or `.Skirt`; shoes, or `.Boots` |
| On the head, one of | `.Cap`, `.Hat`, `.Helmet`, `.Hood`, `.Globe` (a diver's, with a window), or nothing and `.Hair` in a colour of your own |
| Besides | `.Gloves`, `.Scarf`, `.Pack`, `.Bands` round the arms, `.Staff` |

`.of(.Leather)` behind a thing says what that thing is of, if not what it is of by itself: `.Cloth`, `.Oilskin`, `.Leather`, `.Brass`, `.Steel`, `.Wood`. A colour is in linear light: 0.05 is
dark cloth, 0.4 is bright. Under a cold lamp ochre looks green and under a warm one orange, so look at it where it is worn: `./duniya look`, `./duniya look --view from:..:at:..`. Clothes are only seen: no
rule and no hash knows of them. A changed line begins the place anew, as any change of the level does, with the player where they stood.

## Where there is no way, and a lift

`g.folk.heads(LEVEL, "porter", place, kit.pace(1.3))` is `goes` with an answer: `.trip` is `.Goes`, `.There`, `.NoWay` or `.Waits`, `.left` is how many metres are left, and `.waits_for(LEVEL)`
names what they wait for. What they wait for may stand still somewhere else for ever: after `kit.Walk.patience`, 8 seconds, the answer is `.NoWay`, `.waits_for` still names it,
and a round goes on to its next stop (`kit.Hunter` has the number too). They cross as soon as it comes. In `.NoWay` they go as near as they get; `kit.Walk { nearest: false, ..kit.pace(1.3) }` stays. `kit.Walk` has the other numbers: how near is there, how fast they turn.

What moves is ground for them **where it rests**, if the level says where. In `level.blood`, into the list under `let all`: a loft, and a lift to it.

```blood
        kit.slab(kit.at(-7.0, 2.2, -8.0), kit.at(-3.4, 2.4, -6.3), kit.PLANKS)
        kit.slab(kit.at(-3.36, 0.02, -7.9), kit.at(-2.0, 0.14, -6.4), kit.IRON).named("lift").goes().rests().rests_by(kit.at(0.0, 2.26, 0.0))
```

`.rests()` is where the level has it, `.rests_by(..)` so far from there: what `kit.slide` opens to. `.rests_swung(hinge, degrees)` is what `kit.swing` opens to, a bridge that turns;
`.rests_turned(through, axis, degrees)` what `kit.turns` ends at, one that is let down. What floats has it too: `.loose(900.0).rests_by(..)` for a barge, where high water lifts it. Up to four
places, each no more than a hand's breadth from what it joins. In `State`:

```blood
    lift: f32 = 0.0,
    up: bool = false,
```

At the end of `happens`:

```blood
    kit.slide(mut g.lift, LEVEL, "lift", g.up, kit.at(0.0, 2.26, 0.0), 2.0)
```

In `after`, in place of the line with `goes`. He waits beside where it will be, gets on, stays on it and gets off by himself; that it comes is the game's.

```blood
    let way = g.folk.heads(LEVEL, "porter", if g.out { kit.at(3.0, 0.0, 4.5) } else { kit.at(-6.0, 2.4, -7.2) }, kit.pace(1.3))
    if way.trip is .There | .NoWay { g.out = !g.out }
    // It comes to where he waits, and goes to the other end with him on it.
    if way.waits_for(LEVEL) == "lift" { g.up = if kit.stands_on(LEVEL, "porter") == "lift" { !g.out } else { kit.person_now(LEVEL, "porter").y > 2.0 } }
```

**Jumping and dropping** is for whom the level lets, `kit.person(..).leaps(2.0, 2.5)` (a gap of 2 m, a drop of 2.5), and only where you send them with it: `kit.Walk { jumps: 2.0, drops: 2.5, ..kit.pace(3.0) }`.

## A mind of your own

Nobody has to hunt. What a hunter is made of is there for anybody, each part without the others. All of it is said in `after`, behind `begin`.

| Ask | Answer |
|---|---|
| `kit.sees(LEVEL, "cat", kit.Eyes {}, place)`, `kit.sees_person(LEVEL, "cat", kit.Eyes { far: 9.0 }, "player", 1.0)` | how clearly, 0 to 1: a cone, a reach, and nothing between. The last number is from how many times as far, for one with a light |
| `kit.sees_torchlight(LEVEL, "cat", kit.Eyes {}, kit.TORCH)`, `kit.player_sees(LEVEL, "cat", 80.0, 30.0)` | the spot of the torch; whether the player looks that way |
| `g.folk.hears(LEVEL, "cat", 1.0)` | the loudest thing now: `.at`, `.loud`, `.once`; or `.None` |
| `kit.Gauge`, `.fills(clear, rise, fall)`, `.leaps(1.0)`, `.past(mut is, 0.8, 0.3)` | a number of your state from 0 to 1: suspicion, fear, patience |
| `kit.Trace`, `kit.seen_now(0, 1.0)`, `.ago()`, `.still(20.0)` | where somebody was last, and how sure that is still |
| `g.folk.heads`, `.follows(.., "player", 1.5, w)`, `.flees(.., place, 6.0, w)`, `.circles(.., place, 3.0, 1.0, w)`, `.goes_round(.., mut round, places, 2.0, w)` | go there; stay behind somebody; away from a place; round a place; from place to place |
| `g.folk.turns(.., place)`, `.faces(.., 90.0)`, `.looks_round(.., mut part, 3.0)` | stand and turn |
| `g.folk.ground(LEVEL, "cat", place, 1.0)` | the ground there: `.at`, and whether they can walk to it now |
| `g.folk.says(LEVEL, "cat", "hides")` | your own word for what they do, for `step` and `look` |

A cat, then, that is shy and comes to who stands still. In `level.blood`, into `people`:

```blood
            kit.person("cat", kit.at(5.0, 0.0, 2.5), 270.0)
```

In `game.blood`, above `State`:

```blood
/// The whole mind of a shy one: how frightened it is and of what, and for how long the player has stood still.
@derive(Copy, std.Json) struct Cat { fear: kit.Gauge = kit.Gauge {}, from: kit.V3 = kit.V3 {}, still: f32 = 0.0 }
fn Cat.lives(mut c: Cat, mut folk: kit.Folk) needs { api.World } {
    if folk.hears(LEVEL, "cat", 1.3) is .Some(h) && h.once && h.loud > 0.2 { c.fear.leaps(1.0); c.from = h.at }
    c.fear.fills(0.0, 1.0, 3.0)
    let (you, v) = (kit.player(), api.World.walker(0).velocity)
    c.still = if v.x * v.x + v.z * v.z < 0.04 { c.still + 1.0 / 60.0 } else { 0.0 }
    if c.fear.level > 0.0 { let _ = folk.flees(LEVEL, "cat", c.from, 8.0, kit.Walk { speed: 3.8, turn: 10.0 }); folk.says(LEVEL, "cat", "flees") }
    else if c.still > 2.0 { let _ = folk.follows(LEVEL, "cat", "player", 1.1, kit.pace(1.2)); folk.says(LEVEL, "cat", "comes near") }
    else if kit.person_now(LEVEL, "cat").sub(you).length() < 4.0 { let _ = folk.flees(LEVEL, "cat", you, 5.0, kit.pace(2.6)); folk.says(LEVEL, "cat", "keeps away") }
    else { let _ = folk.turns(LEVEL, "cat", you); folk.says(LEVEL, "cat", "watches") }
}
```

In `State`:

```blood
    cat: Cat = Cat {},
```

At the end of `after`:

```blood
    g.cat.lives(mut g.folk)
```

## The hunter, to be another

`minds/hunter.blood` in this folder is the hunter behind `g.folk.hunts`, whole: 150 lines over the parts above, and nothing in the engine knows of it. **Copy it and change it**: the order of what he
does, his states, all of it. `cp minds/hunter.blood game/src/`, and in `game.blood` write `const GUARD: Hunter = Hunter {` for `const GUARD: kit.Hunter = kit.Hunter {`. In `State`:

```blood
    hunting: Hunting = Hunting {},
```

And in `after`, in place of the line with `hunts`. He does what he did, until you change him; to forget all is `g.hunting = Hunting {}`.

```blood
    let guard = hunt(mut g.folk, LEVEL, "guard", GUARD, mut g.hunting)
```

## A camera that somebody holds

An act of a scene may be a **shot** in place of `looks`: a move with marks, and somebody or something that carries it. It has weight: a shoulder breathes and takes a step for each step of the
ground, a crane bounces as it lands. Nothing of that is there unless you ask, and no hash knows where a camera is. In `game.blood`, in place of `const OPENING`, whole:

```blood
/// Down from the roofs on the arm of a crane, which stands in the corner. It moves already when the picture is there.
const DOWN: kit.Shot = kit.shot("down", .Crane).about(kit.at(6.0, 1.0, -7.0)).shows("player")
    .mark(0.0 - 0.6, kit.at(2.2, 3.9, -7.0), kit.at(-2.0, 1.0, -1.0)).mark(4.2, kit.at(1.0, 2.1, -6.6), kit.at(-2.3, 1.2, -4.1))
/// Somebody walks behind them, to their right.
const BEHIND: kit.Shot = kit.shot("behind", .Shoulder).trails("player", kit.Behind { right: 0.6, back: 2.4 }).wide(50.0)
const OPENING: kit.Scene = kit.Scene { name: "opening", acts: [
    kit.after(0.0).films(DOWN, 0.0)
    kit.after(0.5).tells("They lock up at ten.", 3.0)
    kit.after(3.6).films(BEHIND, 1.4)
    kit.after(4.4).walks(kit.at(-2.0, 0.0, 1.6), 10.0, 1.4)
    kit.after(8.0).gives(1.8)
] }
```

In `door.blood`, into `table`, every scene that has a shot, for the engine works the moves out before anybody plays:

```blood
    kit.scenes(mut t, [OPENING])
```

`films(SHOT, 1.4)` comes over from what the player sees, or from the picture before, in so many seconds; 0 cuts. The shot runs until the next `films`, `looks` or `gives`, and its seconds begin with 0
there: a first mark before 0 and a last one after the end are gone through at speed.

| In a shot | What it does |
|---|---|
| `kit.shot("name", .Shoulder)` | who holds it: `.Shoulder`, `.Hip`, `.Stabilizer`, `.Gimbal`, `.Head` (turns on the spot), `.Slider`, `.Dolly`, `.Pedestal`, `.Jib`, `.Crane`, `.Vehicle`, `.Drone`, `.Fpv`, `.Lock`, `.Nobody` |
| `.mark(2.0, eye, at)`, `.stands(..)`, `.looks(..)`, `.rests(5.0)` | where it is and what it looks at then; one of the two alone; stay until then |
| `.pans(from, to, at)`, `.whips(from, to, at)` | the head turns to a place, at ease or as fast as it can |
| `.passes(3.0, .Crane)` | another takes it from their hands, with no cut |
| `.wide(40.0)`, `.lens(.Classic, 32.0)`, `.stop(2.8)`, `.pulls(from, to, at)`, `.zooms(from, to, 20.0)`, `.rolls(2.0, 5.0)` | how wide; a real lens; that not all is sharp, and what is; closer; the horizon leans |
| `.trails("player", kit.Behind {})`, `.follows("porter", kit.at(3.0, 0.4, 0.0), 1.4)` | goes with somebody, all through the shot: round behind them, or always from one side. It has no marks then |
| `.about(place)`, `.sways(kit.Sway { all: 0.5 })`, `.shows("guard")` | where an arm stands; how much of a body there is; who is to be seen |

**You cannot see a jerk in a picture, so let it be read:** `./duniya step 620`, then `./duniya shots`. It says of every shot and glide the second, the reason and what mends it: `FAULT`, what holds the
camera could not do that, or it goes through a wall, which it names; `LOOK`, it is possible and may look wrong, or somebody has left the picture. A scene that has not run is held against the level as it stands.

To cut a scene by hand, as a film is cut, and have the cut back as a scene: [FILM.md](FILM.md).

The steps, the breath and the street are recordings of real cameras by other people. An app or a page of a game that has them carries their credits by itself, and one that has none has no recording in it.
