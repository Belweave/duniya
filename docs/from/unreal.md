# From Unreal

Asked as: unreal, unreal engine, from unreal, ue5, blueprint

| In Unreal | Here | What is different |
|---|---|---|
| Level, World Partition | `kit.Level`; `kit.places` for several; `kit.Streams` for a land larger than the chip | text; one state goes through all levels |
| Actor, Component | a piece of the level, or a row of a list in your `State` | nothing ticks by itself |
| Blueprint | none: code only | |
| `Tick`, `BeginPlay` | `happens`, `after`: 60 a second | no `DeltaTime` |
| GameMode, GameState, PlayerState | one `State` | |
| Character, movement component | `kit.steps`, `kit.Pace` | far fewer numbers; swimming, climbing and flying are not there for a person |
| Pawn that is possessed | `kit.becomes(LEVEL, "cart")`; `who: .Nobody` for a game with no person | |
| Enhanced Input | `HANDS` | actions with names |
| Gameplay Ability System | yours to write: [health](../how/health.md), [timers](../how/timers.md) | |
| Behaviour Tree, EQS | your own `if`s over `kit.sees`, `g.folk.hears`, `kit.Gauge`; a hunter to copy | no graph; 150 lines, whole |
| Chaos vehicles | parts, `kit.small_steps`: a kart, a lorry, a boat, planes to copy | [the drives](../../skills/duniya/references/drives.md) |
| UMG | `words.blood` | |
| Sequencer | `kit.Scene` and `kit.Shot`; `duniya take` hands EXRs to a film studio | the camera is held by somebody, by rule: a shoulder, a crane |
| Niagara | `kit.effect(..).swarm(..)`, `kit.throngs` | far smaller |
| Material editor | `kit.Stuff`, a function that paints, or WGSL | |
| Lumen, Nanite | **nothing like it** | lamps with shadows, a sun, air, wet ground, mirrors, no light that bounces; coarser meshes by themselves |
| MetaSounds | `kit.made(..)`: layers of waves and noise | |
| Live Coding | `swap`: a second or two, and the world goes on | |
| Unreal Insights | `duniya measure`, `film --costs` | |
| Replication, dedicated servers | **none yet** | worlds that agree to the bit are there, a line between them is not |
| SaveGame | **none yet** | [saving](../how/saving.md) |

**What you will miss:** much. The picture of a large game: global light, virtual geometry, faces, hair, cloth, film-grade tools. The editor. Consoles and Windows. The marketplace, the scans, MetaHuman. Teams of artists work in Unreal because its tools are made for them; here
they would have nothing to work with but files.

**What you gain:** a new game stands in four seconds and not in an evening, and builds in one or two. The whole engine can be read. No royalty, MIT. A game is some megabytes: 9 as an app, 5 as a page in a browser, which Unreal does not make at all. And a fault can be played again.

**Honestly:** for a game that lives by its picture, or for a team of twenty, stay. For something small, odd and your own, that friends open by a link, look at [the pages](../how/README.md).
