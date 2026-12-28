# What was copied

From [Bones](https://github.com/spacemandev-git/bones-games-engine), MIT, commit `60f5df6d`: `engine/logic/mind.blood`, lines 1 to 232, and the tests of those lines in
`mind_tests.blood`. Its notice is [LICENSE-BONES](LICENSE-BONES) in full.

| Here | From | What was changed |
|---|---|---|
| `src/tree.blood` | `Tree`, `Mind` | What one remembers is sixteen numbers and no list. Times are in ticks. A tree that needs more is refused by `fits` |
| `src/senses.blood` | `Sight`, `Noise`, `Alert`, `Memory` | The cone is wide near by and narrow far off, as chapter 15 has it. A memory keeps eight and lets the least sure go. Whoever is known is a `core.Handle` |
| `src/senses_tests.blood` | `mind_tests.blood` | With tests for what is new |

`src/hunter.blood`, `src/state.blood` and the trial are ours. Left there: scores and curves (`want`, `best`), the blackboard, the rules as text, facts by name.
