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

## What it costs

On an Apple M4 at 1920×1200 the parts add what section 18 of the engine's `docs/design/13-rendering.md` says in one table. `quality` in `LIGHT` takes them away in this order: at 2 half the looks of the lens, the shadows and the mirrors; at 1 the
drawn-out movement, the planar mirrors, half the dots of the sun's maps each way and the shade in corners; at 0 the soft focus, soft shadows and every mirror. The sky, your own surfaces, particles and shaders stay at every step.
