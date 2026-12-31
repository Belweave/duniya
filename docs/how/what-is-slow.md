# What is slow, and what to do about it

Asked as: slow, lag, low fps, frame rate, performance, optimize, profile, profiler, stutter, my game is slow, make it faster

Two things take time and have nothing to do with each other: the **tick**, your rules and physics on the processor, sixty times a second, and the **picture**, on the chip. Find out which it is before you change anything.

| Ask | It says |
|---|---|
| `./duniya measure` | how many ticks a second this world does. 60 are needed; under 600 your tick takes a tenth of the time there is |
| `./duniya look` | `TOO MUCH`, when the place asks for more than a picture can bear: what of, and what to do |
| `./duniya film out/look.mp4 --ticks 60` | what a picture takes the chip, by its own clock (13.5 ms is the room at 60 a second). Wants a Mac |
| `./duniya film out/look.mp4 --ticks 60 --costs` | the same part by part: shadows, air, mirrors, glare. Half a minute, on a machine with nothing else to do |
| `./duniya thing weigh` | what every model of the level takes, and which pictures could be smaller |

```sh
./duniya step 120
./duniya measure --rounds 3 --ticks 60   # says ticks
./duniya look
```

**When it is the tick.** Try it by leaving out: take a call out of `happens`, `swap`, `measure` again; the part whose absence helps is the one. What it mostly is:

- every one asks every other: a hundred are ten thousand questions, five hundred a quarter of a million. Let each ask in every fourth tick, `(i + api.World.tick()) % 4 == 0`, or keep them in cells and ask the nine round about.
- a long list in `State`: all of it is written out as text in every tick, for its hash. Some hundreds are nothing, some thousands are dear: `duniya guide a swarm`.
- a ray for each in each tick, where one now and then would do.

**When it is the picture.** What costs, the dearest first: how many dots, lamps with shadows, air one can see, mirrors, rain. `fine: lighter(1)` in `LIGHT`, up to 3, leaves out a step at a time, and `ms: 12.0` in `kit.Fine` has the number of dots follow the time.
Triangles and how many things there are matter least: what is alike is one draw, and what is far has fewer triangles by itself.

**It stutters and is fast between:** something is made in one tick. `kit.readies("cave")` some seconds before one goes there makes the next place while one plays: [next-level.md](next-level.md).

**What can go wrong:** a time is of one machine, with whatever else it was doing: change one thing, measure both by turns, and say which machine it was. On Linux the chip is mostly the processor itself, and says nothing about a player's.
Numbers for a phone are nobody's yet.
