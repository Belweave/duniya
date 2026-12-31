# From Unity

Asked as: unity, from unity, monobehaviour, gameobject, prefab, unity equivalent

| In Unity | Here | What is different |
|---|---|---|
| Scene | `kit.Level`, in `level.blood` | text and not a file of the editor; a loop can make forty pieces of it |
| GameObject | a piece of the level, or a row in a list of your `State` | what stands there is a piece; what comes and goes (bullets, foes) is your own list |
| Prefab, `Instantiate` | a form: `forms: [..named("bullet")]`, then `kit.shown("bullet", id, at)` each tick | nothing is made and nothing destroyed: what is in the list is there |
| Component, MonoBehaviour | a struct of your `State` and a function that changes it | no `GetComponent`; the order in which things happen is the order of your lines |
| `Start`, `Update`, `FixedUpdate` | `happens` before physics, `after` behind it, 60 times a second, always | there is no other rate, so no `Time.deltaTime`: a tick is 1/60 s |
| Coroutine, `Invoke` | a number that you count: [timers](../how/timers.md) | |
| Rigidbody, Collider | `.loose(18.0)` kilograms; the shape itself | `.goes()` is a kinematic one |
| `OnTriggerEnter` | `kit.mark(..)` and `kit.stands_in(LEVEL, "step")` in `after` | you ask in every tick |
| `Physics.Raycast` | `kit.between(LEVEL, from, to)` | |
| CharacterController | `kit.steps`, with a `kit.Pace` | [a jump that feels good](../how/jump.md) |
| Input System | `HANDS`: actions with names, keys for them | the same idea; every key is a line of text |
| Cinemachine | `kit.View` for playing, `kit.Shot` for scenes | [another camera](../how/camera.md) |
| Canvas, UI Toolkit | `screen` in `words.blood`: rows, columns, plates, asked anew each tick | no layout to click together; `look` says what cannot be read |
| Timeline | `kit.Scene`, a table of acts by the second | |
| NavMeshAgent | `g.folk.goes(LEVEL, "guard", place, 1.4)` | nothing to bake; says when there is no way |
| Material, Shader Graph | `kit.Stuff`, or WGSL: [my own shader](../how/my-shader.md) | no graph |
| Animator | a figure walks by itself; `.plays("idle")` for a clip of a model | no state machine, no blending that you set |
| AudioSource, Mixer | `sounds:` in the level, `kit.voice`, `kit.mix` | |
| `Random` | `api.World.draw()` | the same throw again after going back |
| PlayerPrefs | **none yet** | [saving](../how/saving.md) |
| `Debug.Log` | a field of `State`, `game-state` | [find a fault](../how/find-a-fault.md): you go back in time instead |
| Profiler | `duniya measure`, `film --costs` | [what is slow](../how/what-is-slow.md) |
| Play mode loses your changes | `swap`: new code goes into the running world, which goes on | |

**What you will miss:** the editor. The Asset Store. C# and its libraries. Windows, Android, consoles, and every other platform but a Mac and a browser. Sprites and tilemaps. Netcode. Saves. Animation of your own characters as players. Terrain tools, light baking,
years of answers on the net: here the answers are the pages in this folder and what `guide` finds.

**What you gain:** no licence and no fee, MIT, all of it to read. A project is a dozen small text files that a person and an agent can both change. No domain reload: a change is there in a second or two. A fault that happened once happens again, exactly.

**Begin with** `duniya new ../my-game`, change `feel.blood`, and take one page of [how](../how/README.md) a day. A Unity project cannot be taken over; its models can, as `.fbx` or `.glb` ([a model of my own](../how/my-model.md)).
