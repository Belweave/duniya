# From three.js

Asked as: three.js, threejs, from three.js, webgl scene, react three fiber

three.js is a library that draws, and leaves the game to you. This is an engine: physics, walking, sound, input and time are there, and you write what happens. You give up JavaScript for it.

| In three.js | Here | What is different |
|---|---|---|
| `Scene`, `add`, `Object3D` | `kit.Level { pieces }`; what comes and goes is a list you hand over each tick | no tree, nothing to dispose of |
| `requestAnimationFrame`, `clock.getDelta()` | `happens`, 60 a second; pictures lie between two ticks by themselves | the game goes at one pace on every screen |
| `Mesh(geometry, material)` | `kit.box(at, size, kit.WOOD)` | it can be bumped into at once |
| `BufferGeometry` | `kit.mesh(at, kit.Mesh { points, corners }, stuff)` | |
| `InstancedMesh` | `kit.shows`: all of one form are one draw by themselves | |
| `MeshStandardMaterial` | `kit.Stuff { colour, rough, metal, glow, wet }` | |
| `ShaderMaterial`, GLSL, TSL | WGSL, a function that changes what the engine made of a dot | [my own shader](../how/my-shader.md) |
| `PerspectiveCamera`, `OrbitControls` | `kit.View { boom, shoulder, wide }` | stays out of walls |
| `PointLight`, `SpotLight`, `DirectionalLight` | `kit.Lamp`, with `to` or without; `sun` in the look | |
| `EffectComposer` | the look: glare, grain, lens, grade; `kit.last_look` for your own | |
| `GLTFLoader` | `kit.model("props/x.glb", at)` | no Draco, meshopt or KTX2 |
| `AnimationMixer` | `.plays("idle")` | no mixing of your own |
| `Raycaster` with the mouse | `hand.pointer(0)`, `p.on(LEVEL)` | |
| Rapier, cannon-es | there already | the same to the bit everywhere |
| `AudioListener`, `PositionalAudio` | `sounds:`, `kit.voice(..).at(..)` | |
| DOM over the canvas | `words.blood`; HTML of yours only before the game begins | |
| npm | none | nothing foreign is linked in |

**What you will miss:** that it runs everywhere: three.js draws with WebGL on nearly every device there is, and this wants WebGPU. A page that weighs 200 kB: ours is about 5 MB, 2 when packed. React Three Fiber, thousands of examples, JavaScript and its people. The game as one part of a page among
others: here the page is the game's.

**What you gain:** no garbage collector and no hitch by it. Physics, a walk with stairs, people who find their way, scenes, sound with rooms, without choosing ten libraries. Types that are checked. A play that can be gone back in and tested.

**Honestly:** a product on a shop's page, a picture of data, an artwork that must run on an old phone: three.js. A game, for people with a browser of the last two years: try it.

**Begin with** `duniya new ../my-game`, `./duniya page` ([a page for friends](../how/page-for-friends.md)).
