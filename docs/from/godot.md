# From Godot

Asked as: godot, from godot, gdscript, godot node, godot signal

| In Godot | Here | What is different |
|---|---|---|
| Scene, `.tscn` | `kit.Level`, a value in `level.blood` | no tree: a level is a flat list of pieces |
| Node, child nodes | a piece with a name; `.with("lamp")` for what hangs on a lamp | nothing inherits a place from a parent, except the parts of a model |
| `instantiate()`, `queue_free()` | a list in `State`, and `kit.shown(..)` for each that is there now | out of the list is gone |
| `_ready`, `_process`, `_physics_process` | `happens` and `after`, 60 a second | one rate for all, no `delta` |
| Signal | none: you ask, in the tick | what happened first is decided by the order of your lines |
| `await get_tree().create_timer(3)` | a number you count: [timers](../how/timers.md) | |
| CharacterBody3D, `move_and_slide` | `kit.steps(kit.by_look(go, PACE), PACE)` | stairs and slopes are in it |
| RigidBody3D, AnimatableBody3D | `.loose(18.0)`, `.goes()` | |
| Area3D | `kit.mark(..)`, `kit.stands_in(..)` | |
| RayCast3D | `kit.between(LEVEL, from, to)` | |
| Input map | `HANDS` in `feel.blood` | actions by name, as you know them |
| Camera3D, SpringArm3D | `kit.View { boom: 3.0 }` | keeps out of walls by itself |
| Control, containers, themes | `kit.row`, `kit.column`, plates, in `words.blood` | the same thinking; asked anew each tick, so nothing is to be kept in step |
| AnimationPlayer | `kit.slide`, `kit.swing`, `kit.fade` for things; `kit.Scene` for a cutscene | no tracks to draw by hand |
| NavigationAgent3D | `g.folk.goes(..)` | |
| GPUParticles3D | `effects:` in the light: `kit.fire`, `kit.sparks`, or a `kit.Swarm` | |
| Godot shaders | WGSL: [my own shader](../how/my-shader.md) | |
| Autoload | a field of `State` | there is one state |
| Resource, `@export` | a struct with defaults | the number is in the file, `swap` takes it |
| `print` | a field of `State`, `game-state` | [find a fault](../how/find-a-fault.md) |
| `FileAccess`, `user://` | **none yet** | [saving](../how/saving.md) |

**What you will miss:** the editor, and that it is small and starts at once. 2D: Godot's is one of the best there is, and here there is none but [a view from the side](../how/side-view.md). GDScript, which one learns in a day; Blood takes longer. Exports for Windows,
Linux, Android and the web without WebGPU. High-level multiplayer. Add-ons, and a large and friendly community.

**What you gain:** both are free, MIT, and open. Here the engine and the game are one language from top to bottom. The checker finds much before anything runs. The game can go back in time and comes to the same end on every machine. An agent can do all that a person can, for
everything is a command and a text.

**Honestly:** if your game is flat, stay with Godot. If it is one of three dimensions, for a Mac or a browser, and you like to work in text, try [the first evening](../how/README.md).
