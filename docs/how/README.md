# How do I ..

Each page answers one question: what it is, code that goes in where it says, what to change, what can go wrong. A check of the engine puts all of it into a new game, builds it and plays it
(`python3 -B pkg/kit/tools/recipes.py --page how`), so it works as it stands on the day you read it.

**Quicker than this list:** ask in your own words. In a game's folder: `./duniya guide a door that needs a key`. It also finds the parts of the longer pages that every new game has beside it.

| | |
|---|---|
| **Moving and seeing** | [a jump that feels good](jump.md) · [another camera](camera.md) · [seen from the side](side-view.md) · [other keys, a gamepad](keys-and-pad.md) · [show controls and soften a key](controls.md) · [on a phone](on-a-phone.md) |
| **Things in the world** | [a door that needs a key](locked-door.md) · [a platform that goes to and fro](moving-platform.md) · [things to pick up, a score](pick-up.md) · [an inventory](inventory.md) · [a level from a map](level-from-a-map.md) · [the next level](next-level.md) |
| **Those who are against you** | [health, dying, once more](health.md) · [bullets](shooting.md) · [a boss](boss.md) · [a hundred enemies](many-enemies.md) · [a hit that is felt](a-hit-that-is-felt.md) |
| **Words and people** | [a title and settings](menu.md) · [talking, with answers](dialogue.md) · [another language](another-language.md) · [two on one sofa](two-on-one-sofa.md) |
| **Look and sound** | [how fast may it run](how-fast.md) · [my own model](my-model.md) · [my own song](my-song.md) · [my own shader](my-shader.md) · [day and night](day-and-night.md) |
| **Rules** | [after three seconds](timers.md) · [random numbers](chance.md) · [progress that is kept](saving.md) |
| **Getting it right** | [find out why](find-a-fault.md) · [tests](test-my-game.md) · [what is slow](what-is-slow.md) |
| **Giving it away** | [a page for friends](page-for-friends.md) · [an app](app-to-start.md) |

Is this engine the right one at all? [choose.md](../choose.md). You come from Unity, Godot, Unreal, three.js or the web? [from](../from/README.md).

## Writing one

- Under 60 lines. The first is the title, then `Asked as:` with the words a newcomer would use, each of which must bring this page first. `duniya lint` holds every page to both.
- All code in one block. A comment before each piece says where it goes: `// game.blood, into` and a place in backticks, with a colon at the end. The places are those of `put` in `pkg/kit/tools/recipes.py`.
- In the commands, `# says ..` behind a line is what its answer must have in it; or hold the state itself: `./duniya game-state score --equals 80`.
- What cannot be done is said first and plainly. What nobody has tried is said to be so.
