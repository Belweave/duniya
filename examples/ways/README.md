# Ways

Down a river in a small red boat: from the hills to the boathouse, some seventy seconds of it. The current carries it, fastest in the middle and where the river is narrow or falls; the boat turns first and follows after; lanterns lie on
the water, and who comes near lights them. Round the island there are two ways. Nobody chases, nothing can be lost.

**Nobody drew the river.** It was made from the number 767 by the kit's maker of ways, by the same words that make a race track or a street, and its water never goes up. In this folder: `duniya play`. W A S D or a stick steers, Space
begins again, Tab looks from above. It makes no sound.

| File | What is in it |
|---|---|
| `game/src/course.blood` | The river as text: its legs, and the numbers that came of them |
| `game/src/boat.blood` | What a boat is, in eighty lines: pushed against the water and not the ground, a keel that gives way, a rudder that needs water going by, and what lifts it. All that it asks of the course is how high the water lies, how fast it falls and where the bank is |
| `game/src/river.blood` | The game: lanterns, the wash, the time, the eye that comes round after the boat |
| `game/src/hull.blood` | The boat, a lantern, foam and the boathouse, by rule |
| `game/src/words.blood` | What stands on the screen |
| `game/src/worlds.blood` | Five worlds: a river's banks for water; the desert, the city at night, the snow and the harbour for a road: a table of inks and one of things with their rules each. `WORLD` in `door.blood` says which |
| `game/src/dressed.blood` | How any course is dressed for any world: road or water and what goes by on it, kerbs, rails, land, tunnels, signs |
| `game/src/forms.blood`, `game/src/poster.blood` | The forms of what stands beside it, and the look: flat inks, a sky, a round sun or moon |
| `game/src/ride.blood` | The clock and the eye; on a road, where this game has nobody who drives, a ride along it |
| `make/prove.py` | Plays it whole by its inputs, by both ways round the island, and keeps the tape that the gate plays |

**Another course** is another file. Some are kept as text in `pkg/kit/tools/routes/kept/`: copy one over `course.blood` and call it `ROUTE`. Or make one:
`python3 pkg/kit/tools/routes.py bake SEED WISH ROUTE examples/ways/game/src/course.blood`, with the wishes of `pkg/kit/tools/routes/src/kart.blood` or your own.

| | |
|---|---|
| `kind.blood` (14677) | A road for everybody: 1420 m, wide bends, a bridge over itself, a jump, a short cut. `WORLD` as `DESERT`, `SNOW` or `HARBOUR` |
| `pass.blood` (5621) | A pass for a practised hand: 1360 m, narrow, 33 m up, fourteen bends, a spiral that comes out over itself, a jump |
| `streets.blood` (45333) | Streets: 990 m, flat, square corners between straights, an alley that pays. With `NIGHT` |
| `river.blood` (767) | This river: 1440 m, open at both ends, 9 to 38 m wide, a side arm round an island, a gorge |
