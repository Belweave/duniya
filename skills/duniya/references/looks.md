# The look: a game that looks like no other

The engine draws what a game says and has no taste of its own. Everything here is off until a game asks for it, costs nothing until then, and is said in the game's own files. Each block below goes into a game that
`duniya new` made, where it says, and a test of the engine puts all of them in and draws them. Then `./duniya swap`, `./duniya look`, and **open the picture**.

| You want | Say |
|---|---|
| a lens: one thing sharp, the rest soft; what moves drawn out | `focus`, and `blur` in the look |
| a sky, day, dusk, stars, that lights the place | `skies`, `sky_is` |
| a sun or a moon with shadows over everything, a day that passes | `sun`, `sun_high`, `sun_way` |
| faces and wax that light goes into | `skin` |
| a pool or a glass that shows what the screen does not | `mirror: true`, `.mirrors()` |
| a surface that no pattern has | `.painted_by("name")`, or `.covered("wall.png", ..)` for picture files |
| leaves, embers, letters in the air | `kit.effect(..).swarm(..)`; `kit.fire` and the others are such values too |
| a cartoon, a print, an old machine's eight colours | `shaders` |

`./duniya words Focus` (or `Look`, `Swarm`, `Shader`, ..) says every number of a thing and what it does. **Begin with the sky and the lens**: they change a picture more than anything else. Then one surface of your own for what is
seen most. A last look only when the game is to be no photograph at all.

## A lens

`light.blood`, into `LIGHT`:

```blood
    // The player is sharp, and what is far before or behind them soft. The second line has a name: the game pulls the lens over to the gate with it.
    focus: [kit.holds_on("player").open(0.02), kit.holds_on("gate").open(0.05).named("gate-seen").waits()]
```

`light.blood`, into the look:

```blood
    // The shutter: what moves by the camera's turning, and by itself, is drawn out as far as it goes in a film's fiftieth of a second.
    blur: 0.02
    blur_things: 0.02
```

`game.blood`, into `State`:

```blood
    seen: f32 = 0.0,
```

`game.blood`, at the end of `happens`:

```blood
    kit.fade(mut g.seen, kit.away(LEVEL, "gate") < 3.0, 0.8, 0.8)
    g.say.dims(LIGHT, "gate-seen", g.seen)
```

`open` is the lens's opening in metres: 0.01 is a hint, 0.03 a portrait, 0.1 makes a street a model on a table. Words are never soft, and after a cut nothing is drawn out.

```sh
./duniya step 60
./duniya look
```

## What your own functions make

A sky, a surface and a leaf, each a function that is given a place and answers what is there. They are asked when the place is made and never in a tick.

`own.blood`, a new file:

```blood
/// What this game makes by functions of its own.
namespace game

/// Dusk: warm low down on one side, deep blue overhead, dark ground below. `d` is a way, one metre long, y up; 1 of light is about white.
fn dusk(d: kit.V3) -> kit.Colour {
    if d.y < 0.0 { return kit.rgb(0.03, 0.03, 0.04) }
    let low = std.f32.exp(0.0 - d.y * 6.0)
    let side = kit.edge(d.z, -0.6, 1.0)
    let cloud = kit.edge(kit.layered(d.x / (d.y + 0.15) * 2.0, d.z / (d.y + 0.15) * 2.0, 5, 7), 0.5, 0.75) * kit.edge(d.y, 0.02, 0.2)
    let clear = kit.blend(kit.rgb(0.03, 0.05, 0.13), kit.blend(kit.rgb(0.10, 0.10, 0.16), kit.rgb(0.9, 0.34, 0.12), side), low)
    kit.blend(clear, kit.rgb(0.10, 0.07, 0.10), cloud * 0.7)
}

/// Marble with dark veins. `u` runs to the right and `v` up over one picture, which is laid beside itself again and again: so the noise is of the kind that repeats (`_n`).
fn marble(u: f32, v: f32) -> kit.Dot {
    let (a, b) = kit.warped_n(u * 3.0, v * 3.0, 3, 0.9, 5)
    let vein = kit.edge(kit.ridged_n(a, b, 3, 4, 9), 0.72, 0.97)
    kit.Dot { colour: kit.blend(kit.rgb(0.62, 0.60, 0.55), kit.rgb(0.05, 0.08, 0.07), vein), high: 1.0 - 0.5 * vein, rough: 0.12 + 0.3 * vein }
}

/// A leaf for the particles further down: `high` is how much of it is there.
fn leaf(u: f32, v: f32) -> kit.Dot {
    let (x, y) = (u * 2.0 - 1.0, v * 2.0 - 1.0)
    let wide = 0.55 * (1.0 - y * y)
    kit.Dot { colour: kit.blend(kit.rgb(0.60, 0.26, 0.05), kit.rgb(0.25, 0.10, 0.02), kit.edge(x.abs(), 0.06, 0.0)), high: kit.edge(x.abs(), wide, wide - 0.06) }
}

/// All of it by name.
fn own() -> kit.Own {
    kit.Own { skies: [kit.OwnSky { name: "dusk", by: dusk }], paints: [kit.OwnPaint { name: "marble", by: marble, size: 1.6, deep: 0.004 }, kit.OwnPaint { name: "leaf", by: leaf }] }
}
```

`door.blood`, into `table`:

```blood
    kit.makes(mut t) { => own() }
```

`light.blood`, into `LIGHT`:

```blood
    // A sky by its name, or a file: "skies/evening.hdr". The alley's end is under a roof as far as the sky is concerned.
    skies: ["dusk"]
    indoors: [kit.indoors(kit.at(-2.2, -0.1, 12.0), kit.at(2.2, 5.0, 16.6))]
```

`light.blood`, into the look:

```blood
    sky_is: 1
    sky_bright: 0.6
```

`level.blood`, into `let all`:

```blood
        // A block on the stand, of this game's own marble.
        kit.box(kit.at(0.0, 0.85, -0.5), kit.at(0.8, 0.9, 0.8), kit.WHITE).painted_by("marble")
```

The noise: `value` soft and square, `gradient` and `simplex` even, `cells` stones and cracks, `layered` clouds, `ridged_n` veins, `warped_n` bends any of them. A picture from a file goes on a piece with
`.covered("walls/oak.png", "walls/oak-normal.png", "walls/oak-rough.png")`, the last two empty for none. Picture files
and `.hdr` skies go into `./duniya app` and `./duniya page` with the game, and each folder of them wants a `credits.txt` that says whose they are.

```sh
./duniya step 5
./duniya look
```

## A moon, and light into skin

`light.blood`, into the look:

```blood
    // A moon over the gate: its light, how high it stands and which way (0 is +z, 90 is +x), how wide, and how bright it is seen itself.
    sun: kit.rgb(0.16, 0.21, 0.32)
    sun_high: 38.0
    sun_way: 20.0
    sun_wide: 2.5
    sun_seen: 8.0
```

`light.blood`, into `LIGHT`:

```blood
    // A yard needs one map of its shadows; a street three.
    sun_maps: kit.SunMaps { reach: 26.0, many: 1 }
    // Light goes into the faces of the people. On a piece or a model of your own it is `Stuff.skin`.
    skin: 1.0
```

By day `sun` is 2 to 3 on its three numbers beside a sky of about 1. Two looks with the sun in two places, and a `kit.Change` with `over: 600.0`, are ten minutes of a day. There is one such light.

```sh
./duniya step 5
./duniya look
```

## A pool and a glass that mirror

`level.blood`, into `let all`:

```blood
        // A glass on the west wall.
        kit.face(kit.at(-6.97, 1.5, -1.0), 1.4, 2.1, kit.LOOKING_GLASS).turned(kit.at(0.0, 90.0, 0.0)).mirrors()
```

The scene is drawn once more for each mirror, so the two that are largest in a picture have it and no others. A pool has `mirror: true`; a floor can say `.mirrors()` when it is smooth or wet. `mirror_part` in `LIGHT` is how fine
their pictures are: a half is enough for water. Not in a mirror: glass, rain and other particles.

```sh
./duniya step 5
./duniya look --view from:-4.2,1.6,-2.4:at:-7.0,1.4,-1.0
```

## Particles of your own

`light.blood`, into `effects`:

```blood
        // Leaves, their picture painted by `leaf` in own.blood; "pictures/leaf.png" would be a file with an alpha.
        kit.effect(kit.at(0.0, 2.2, 0.0)).swarm(kit.Swarm { look: .Pictures, picture: "leaf", within: .Box { half: kit.at(6.0, 2.2, 6.0) }, count: 80, velocity: kit.at(0.4, -0.5, 0.1), sway: 0.25, size: 0.06, spins: 0.4, opacity: 1.0, colour: kit.rgb(2.0, 2.0, 2.0) })
        cold_fire(kit.at(2.6, 0.0, 1.6))
```

`light.blood`, above `LIGHT`:

```blood
/// The kit's fire, its numbers changed. `./duniya words fire` shows what else is in it.
fn cold_fire(foot: kit.V3) -> kit.Effect {
    let e = kit.fire(foot, 0.35)
    e.swarms[0].glow = kit.rgb(0.35, 1.2, 2.8)
    e.shine = .Some(kit.Shine { colour: kit.rgb(1.5, 4.0, 9.0), reach: 7.0, wavers: .Flame { wide: 0.35 } })
    e
}

```

```sh
./duniya step 30
./duniya look
```

An effect with a name goes where the game says, in every tick: `g.say.moves(LIGHT, "spray", tail, .Some(tail.sub(ahead)))`. What it has thrown out stays behind in the air. The last place is where it is turned
to: what its numbers say goes along +z goes there. `g.say.dims(LIGHT, "spray", pace / 20.0)` says how much there is of it. A name that nothing has is told by `./duniya look`.

## Tall grass, a wind, and whoever goes through it

`level.blood`, above `kit.Level {`:

```blood
    // Stalks as high as a hip, each bent by the wind by up to a third of its height.
    for x in 0u32..9 { for z in 0u32..9 {
        let foot = kit.at(-5.0 + x.to_f32() * 0.22 + z.to_f32() * 0.05, 0.0, -4.0 + z.to_f32() * 0.22)
        all.push(kit.slab(foot, foot.add(kit.at(0.02, 0.85, 0.02)), kit.WOOD.tinted(kit.rgb(0.20, 0.24, 0.06))).sways(0.35).air())
    } }
```

`game.blood`, into `State`:

```blood
    /// Where the player went through what grows.
    parted: kit.Wake = kit.Wake {},
```

`game.blood`, at the end of `happens`:

```blood
    let legs = kit.person_now(LEVEL, "player").sub(kit.at(0.0, 0.88, 0.0))
    g.parted.goes(legs.add(kit.at(0.0, 0.0, 0.15)), legs.sub(kit.at(0.0, 0.0, 0.15)), 0.5, 0.25)
    g.say.parts(g.parted)
```

Gusts come over it with the light's `wind`: with none at all nothing bends. What goes through lays flat what it covers and draws along what stands beside it: a fox is 0.25 wide with an air of 0.1, a lorry 2.5 with 1.
It swings back past where it stood and is still after a second. A picture shows two at once, those said first. A sky of your own (`kit.Heavens`) says with `drift` how far its air has gone, and the gusts go with that.

```sh
./duniya step 5
./duniya look
```

## A cartoon

Two small functions in WGSL: what every surface is, and the last word over the picture.

`light.blood`, above `LIGHT`:

```blood
/// Every surface in the one colour that its stuff has on the whole, matt, with none of its pictures.
const FLAT: str = "
fn surface_of(at: Place, was: Made) -> Made {
    var m = was;
    m.base = at.own.rgb * at.paint;
    m.normal = at.normal;
    m.rough = 1.0;
    m.metal = 0.0;
    return m;
}
"
/// Light in steps, and ink where one thing ends before another.
const INK: str = "
fn last_look(at: ShownAt, colour: vec3<f32>) -> vec3<f32> {
    let here = ahead_at(at.uv);
    var edge = 0.0;
    for (var i = 0; i < 4; i++) {
        let o = vec2<f32>(f32(i & 1) * 2.0 - 1.0, f32(i >> 1u) * 2.0 - 1.0) * at.own.x / at.size;
        edge = max(edge, smoothstep(0.03, 0.08, abs(ahead_at(at.uv + o) + ahead_at(at.uv - o) - 2.0 * here) / here));
    }
    let c = as_seen(colour);
    let bright = max(c.r, max(c.g, c.b));
    let steps = (floor(bright * at.own.y) + 0.6) / at.own.y;
    return as_light(mix(c / max(bright, 0.02) * steps, vec3<f32>(0.03, 0.03, 0.05), edge));
}
"

```

`light.blood`, into `LIGHT`:

```blood
    shaders: [kit.surface_shader("flat", FLAT), kit.last_look("ink", INK)]
    everything: "flat"
```

`light.blood`, into the look:

```blood
    // The second of `shaders`: lines of a dot and a half, light in five steps.
    last_is: 2
    last: [1.5, 5.0, 0.0, 0.0]
```

`kit.STONE` and all else stay what they are; one piece alone is `.shaded("name", a, b, c, d)`, with its own four numbers. A shader with a fault is refused with its line: `look` says so under what the frame asks for, and
draws without it. What each function is given stands in `./duniya words Shader`.

```sh
./duniya step 5
./duniya look
```

## A light of your own

The cartoon above is laid over our light: all of that is still reckoned. This one is in its stead. `lit` names a function that says what a surface throws back of one lamp's light; the engine finds the lamps that
reach a dot, and their shadows, and nothing else is there: no air, no mirrors, no glare, nothing kept from frame to frame. The ink asks which way things look (`normal_at`), so the picture is drawn once and inked once.
Rain, smoke, glass, air and a lens go with a light of your own too; the picture is then made in more steps, and costs more.

`light.blood`, a new file:

```blood
/// THE LIGHT: a cartoon's. Three steps from each lamp, a black line where one thing ends.
namespace game

const TOON: str = "
fn light_of(at: Made, lamp: Arrives, look: vec3<f32>) -> vec3<f32> {
    let falls = dot(at.normal, lamp.towards);
    let step3 = 0.35 * step(0.02, falls) + 0.35 * step(0.35, falls) + 0.3 * step(0.8, falls);
    let much = max(lamp.light.r, max(lamp.light.g, lamp.light.b));
    return at.base * lamp.light / max(much, 0.001) * step3 * 0.5 * floor(min(much * 2.0, 3.0));
}
"
const INK: str = "
fn last_look(at: ShownAt, colour: vec3<f32>) -> vec3<f32> {
    let ahead = ahead_at(at.uv);
    if (ahead > 100000.0) { return colour; }
    var edge = 0.0;
    for (var i = 0; i < 4; i++) {
        let to = at.uv + at.own.x / at.dots * vec2<f32>(f32(i & 1) * 2.0 - 1.0, f32(i >> 1u) * 2.0 - 1.0);
        edge = max(edge, max(smoothstep(0.03, 0.06, abs(ahead_at(to) - ahead) / ahead), smoothstep(0.5, 0.8, 1.0 - dot(normal_at(to), normal_at(at.uv)))));
    }
    return colour * (1.0 - edge);
}
"

pub const LIGHT: kit.Light = kit.Light {
    lamps: [
        kit.Lamp { name: "lantern", at: kit.at(-2.35, 2.45, 5.4), to: .Some(kit.at(-1.7, 0.0, 3.6)), colour: kit.rgb(30.0, 14.5, 5.0), wide: 140.0, soft: 0.8, reach: 12.0, glass: 0.0 }
        kit.Lamp { name: "high", at: kit.at(-6.5, 5.4, -2.6), to: .Some(kit.at(0.3, 0.2, -0.4)), colour: kit.rgb(48.0, 78.0, 104.0), wide: 50.0, soft: 0.5, reach: 20.0, glass: 0.1 }
        kit.Lamp { name: "alley", at: kit.at(0.0, 3.6, 12.4), to: .Some(kit.at(0.0, 0.2, 6.6)), colour: kit.rgb(88.0, 46.0, 17.0), wide: 96.0, soft: 0.6, reach: 20.0, glass: 0.08 }
    ]
    // `kit.BARE` is a look with no air and no camera in it. The second of `shaders` has the last word: lines of one dot.
    look: kit.Look { above: kit.rgb(0.16, 0.18, 0.26), below: kit.rgb(0.10, 0.09, 0.10), sky: kit.rgb(0.03, 0.05, 0.14), last_is: 2, last: [1.0, 0.0, 0.0, 0.0], ..kit.BARE }
    shaders: [kit.light_shader("toon", TOON), kit.last_look("ink", INK)]
    lit: .Own("toon")
    curve: .Straight
    fine: kit.Fine { enlarged: .Plain, soft_shadows: .None }
}
```

```sh
./duniya look
```

## One bit

A dot is dark or it is light, and as large as three of the screen's. `curve_of` is given the light itself and answers what is shown; ours is then not there.

`light.blood`, a new file:

```blood
/// THE LIGHT: dark or light, and nothing between.
namespace game

const PLAIN: str = "
fn light_of(at: Made, lamp: Arrives, look: vec3<f32>) -> vec3<f32> { return at.base * lamp.light * max(dot(at.normal, lamp.towards), 0.0); }
"
const BIT: str = "
fn curve_of(at: ShownAt, light: vec3<f32>) -> vec3<f32> {
    let bright = pow(dot(light, vec3<f32>(0.3, 0.6, 0.1)), 0.45);
    let p = vec2<u32>(at.uv * at.dots);
    let x = p.x ^ p.y;
    // Eight by eight dots, each with a threshold of its own.
    let t = ((x & 1u) << 5u) | ((p.y & 1u) << 4u) | ((x & 2u) << 2u) | ((p.y & 2u) << 1u) | ((x & 4u) >> 1u) | ((p.y & 4u) >> 2u);
    return mix(vec3<f32>(0.01, 0.01, 0.02), vec3<f32>(0.75, 0.70, 0.55), step((f32(t) + 0.5) / 64.0, bright));
}
"

pub const LIGHT: kit.Light = kit.Light {
    lamps: [
        kit.Lamp { name: "lantern", at: kit.at(-2.35, 2.45, 5.4), to: .Some(kit.at(-1.7, 0.0, 3.6)), colour: kit.rgb(30.0, 14.5, 5.0), wide: 140.0, soft: 0.8, reach: 12.0, glass: 0.0 }
        kit.Lamp { name: "high", at: kit.at(-6.5, 5.4, -2.6), to: .Some(kit.at(0.3, 0.2, -0.4)), colour: kit.rgb(48.0, 78.0, 104.0), wide: 50.0, soft: 0.5, reach: 20.0, glass: 0.1 }
        kit.Lamp { name: "alley", at: kit.at(0.0, 3.6, 12.4), to: .Some(kit.at(0.0, 0.2, 6.6)), colour: kit.rgb(88.0, 46.0, 17.0), wide: 96.0, soft: 0.6, reach: 20.0, glass: 0.08 }
    ]
    look: kit.Look { above: kit.rgb(0.05, 0.05, 0.05), below: kit.rgb(0.02, 0.02, 0.02), sky: kit.rgb(0.0, 0.0, 0.0), last_is: 2, ..kit.BARE }
    shaders: [kit.light_shader("plain", PLAIN), kit.curve_shader("bit", BIT)]
    lit: .Own("plain")
    fine: kit.Fine { dots: 230400, enlarged: .Blocks, soft_shadows: .None }
}
```

```sh
./duniya look
```

## No light at all

Everything is the colour that its stuff has, day and night. The lamps are there for what one hears of them and for the people who see by them; none is reckoned for the picture, and no shadow. It is one pass over
the things, straight to the screen: the least a picture can cost.

`light.blood`, a new file:

```blood
/// THE LIGHT: none. Flat colours with smooth edges.
namespace game

pub const LIGHT: kit.Light = kit.Light {
    lamps: [
        kit.Lamp { name: "lantern", at: kit.at(-2.35, 2.45, 5.4), to: .Some(kit.at(-1.7, 0.0, 3.6)), colour: kit.rgb(30.0, 14.5, 5.0), wide: 140.0, soft: 0.8, reach: 12.0, glass: 0.0 }
        kit.Lamp { name: "high", at: kit.at(-6.5, 5.4, -2.6), to: .Some(kit.at(0.3, 0.2, -0.4)), colour: kit.rgb(48.0, 78.0, 104.0), wide: 50.0, soft: 0.5, reach: 20.0, glass: 0.1 }
        kit.Lamp { name: "alley", at: kit.at(0.0, 3.6, 12.4), to: .Some(kit.at(0.0, 0.2, 6.6)), colour: kit.rgb(88.0, 46.0, 17.0), wide: 96.0, soft: 0.6, reach: 20.0, glass: 0.08 }
    ]
    look: kit.Look { sky: kit.rgb(0.10, 0.16, 0.30), ..kit.BARE }
    lit: .Nothing
    curve: .Straight
    // Every dot of the screen, each laid together from four.
    fine: kit.Fine { dots: 9000000, enlarged: .Plain, smooth_edges: true }
}
```

```sh
./duniya look
```

## What it costs

On an Apple M4 at 1920×1200 the parts add what section 18 of the engine's `docs/design/13-rendering.md` says in one table. What is not asked for is not there: no time, no memory, no
shader. Neither is what is asked for and nothing in the place shows, as mirrors where all is matt. `fine` in `LIGHT` has a word for each part of it (`./duniya words Fine`), and the function `lighter` at the end of
`light.blood` puts them together in steps for a slower machine; it is yours. Sky, your own surfaces, particles and shaders have no word there: leave them out where they are.

`fine: kit.Fine { dots: 1064960, dots_least: 300000, ms: 12.0 }` has a window reckon as many dots as keep the chip under 12 ms, seldom changed and by little. `look`, films and tapes always have `dots`.