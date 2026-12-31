# A shader of my own

Asked as: shader, my own shader, wgsl, glsl, hlsl, custom material, surface shader, post processing, effect on one object, hologram

![a round step in the yard, drawn by a shader as lines of light](pictures/my-shader.webp)

A small function in WGSL, the language of WebGPU. It is given what the engine has made of a dot of the surface, and hands back what it is to be. The engine lights that, so shadows, fog and rain go on as they were.

```blood
// light.blood, above `LIGHT`:
/// Lines of light that climb. `at.own` are the four numbers of the piece that has it: how many to a metre, how fast, how bright.
const LINES: str = "
fn surface_of(at: Place, was: Made) -> Made {
    var m = was;
    let line = smoothstep(0.35, 0.5, abs(fract(at.world.y * at.own.x - at.seconds * at.own.y) - 0.5));
    m.base = was.base * 0.2;
    m.glow = vec3<f32>(0.1, 0.8, 1.0) * line * at.own.z;
    return m;
}
"

// light.blood, into `LIGHT`:
    shaders: [kit.surface_shader("lines", LINES)]

// level.blood, into `let all`:
        kit.pillar(kit.at(0.0, 0.4, -0.5), 0.4, 1.6, kit.STONE).shaded("lines", 9.0, 0.6, 2.5, 0.0)
```

```sh
./duniya swap
./duniya step 5
./duniya look   # says "asks": []
```

`at` has `world`, `normal`, `uv`, `ahead` (metres from the eye), `seconds`, `own`; `was` has `base`, `normal`, `rough`, `metal`, `glow`. `./duniya words shaders` says all of it, with the noise that is there already.

| You want | Say |
|---|---|
| everything drawn by it | `everything: "lines"` in `LIGHT` |
| the whole picture at the end (what others call post processing): lines, colours, a cartoon | `kit.last_look("ink", CODE)`, `last_is` in the look: [LOOKS](../../skills/duniya/references/looks.md), "A cartoon" |
| a light of your own, a toon's steps | `kit.light_shader`, the same page |
| the mesh itself moved: a flag, water | `fn moved_of(at: Stands) -> vec3<f32>` in the same text |
| a pattern with no shader | a function in Blood, painted once: `.painted_by("marble")`, the same page |

**What can go wrong:** a fault in it is told by `look`, with the line, under what the picture asks for; the thing is then drawn without. A name that the engine has too is refused: begin yours with something of your own. Glass is not drawn by it.
Where there is no Mac, `look` draws the plain picture, without shaders: `DUNIYA_SLOW_LIGHT=1`, said before the daemon starts, draws the real one in some seconds.
