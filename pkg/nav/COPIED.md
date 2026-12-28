# What was copied

From [Bones](https://github.com/spacemandev-git/bones-games-engine), MIT, commit `60f5df6d`, the folder `engine/nav`. Its notice is
[LICENSE-BONES](LICENSE-BONES) in full. The way round others who move is after van den Berg, Guy, Lin and Manocha, *Reciprocal n-body collision
avoidance* (2011), who publish it themselves as RVO2 (Apache-2.0); no line of theirs is here.

| Here | From | What was changed |
|---|---|---|
| `src/shapes.blood` | `world.blood` | Written anew around the same words: boxes and triangles of a level, put into the world's place at once. No matrices, no height fields, no list of changes. A door is a bit in a `Doors` |
| `src/voxel.blood` | `voxel.blood` | Height fields are out. How far a walker keeps from an edge goes by the edge's height (`keeps`), and is measured to half a voxel; Bones took the whole radius from every edge and gave back half a voxel |
| `src/outline.blood` | `shape.blood` | Names and sums only |
| `src/tile.blood` | `tile.blood` | The groups of pieces for searching large worlds are out. A tile too full for its numbers is refused |
| `src/mesh.blood` | `mesh.blood` | The mesh never changes after `bake`: no update, no window that goes along, no doors in it. Its bytes and their hash are new |
| `src/links.blood` | `links.blood` | Gravity is the walker's. The gates between groups are out |
| `src/query.blood` | `query.blood` | All room is made at the start, and a way is plain data of a fixed size. Four faults of the search are mended (below). Random places and the search over groups are out |
| `src/avoid.blood` | `avoid.blood` | Names and sums only |
| `src/steer.blood` | ideas of `tick.blood` | Ours: a wish for a walker, where Bones moves its people itself. Passing what stands still is new |
| `src/yard_tests.blood`, `wall_tests.blood`, `way_tests.blood` | `nav_tests`, `ground_tests`, `wall_tests`, `path_tests`, `winding_tests` | Without crowds, flyers, cars and updates. Its open fault (`notes/next/nav-reach.md`) is a test here |

Everywhere: `phys.Vec3` for their vector; sine, cosine and roots from `core.maths`; the lesser and the greater of two numbers written out, since
what a chip gives for 0 and -0 is not the same on every one.

Left there: crowds, formations, shared routes, flyers, cars, and a mesh that goes along with somebody.

## Four faults of the search

Told to Bones in its [issue 11](https://github.com/spacemandev-git/bones-games-engine/issues/11).

On their own ten lands and some 20,000 short ways, our copy as it came had 86 ways more than a tenth and 0.3 m longer one way than the other,
and 10 not as long as the search believed. With these mended there are none of either.

1. **`Reach.onto` takes the right corner for a goal that lies outside the view on both sides**, as one behind the start does. The estimate is then too high,
   and A* settles for a longer way. It should cross the opening between the two corners where the whole is shortest. This is most of their open fault.
2. **`Reach.narrow` and `Mesh.pull_stretch` let a side that lies on the apex take any corner, also one past the other side.** The view is inside out from then on.
3. **`narrow` can ask for a bend round the string's own last corner**, where a portal is seen from behind while a side still lies on the apex: it gives back the view
   from before. `onward` then never ends. We met it with a planted fault, not on a level.
4. **A portal that the string stands on already is taken for a bound.** It opens a view of half the circle, which is out of date once the way winds round the corner.

Their note's own guess, exact costs at both ends of a portal, was right as well, for the last 6.
