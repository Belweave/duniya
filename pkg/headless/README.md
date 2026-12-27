# headless: a tape through the test world, as hashes

The program `pkg/sim/tools/same.sh` builds and runs: it reads a tape on standard input, steps
`sim.testworld`'s room through it, and prints `tick hash` every 100 ticks and `final hash`. It is
how two machines are shown to compute the same bits ([chapter 12](../../docs/design/12-simulation-and-scripts.md), section 6).

It is a package of its own so that `sim` declares `.Scheduler` and
nothing else: `.Env` (its options) and `.Stdio` (the tape in, the hashes out) belong to a
program, not to the simulation, and every package that uses `sim` would have to grant them.

```sh
blood build headless.main --release -o pkg/sim/build/headless
pkg/sim/build/headless < pkg/sim/tape/world.tape
pkg/sim/build/headless --help            # anything it does not know prints the usage
pkg/sim/tools/same.sh                    # all of it, against every other machine's hashes
```

It has no tests of its own: `same.sh` is its proof (a second run, a rewind and replay, the
generator's tape, the budgets of memory, a planted fault that must be caught, and the comparison
with the other machines), and the gate runs that as its step `bits`. Its options, and what to do
when two machines differ, are in [../sim/README.md](../sim/README.md).
