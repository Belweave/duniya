# world: levels by name

A STAND-IN. The design has placement as text files under `world/`, written by commands
([chapter 10](../../docs/design/10-architecture.md), section 5), which are not built: here a level is a function in
Blood. The rest is the shape a daemon works with: a level is asked for by name
and comes back as a `sim.World` at tick 0 with a name for every thing in it.

```blood
let built = world.build("gym")?          // world.Built { level, world: sim.World, names }
for row in built.names.rows() { .. }     // by name, the same order on every machine
```

## What is here

| | |
|---|---|
| `world.levels()` | every level's name, in the order of the names. Today: `gym` |
| `world.build(NAME)` | the level at tick 0, or `NoLevel` with the list of those there are |
| `world.Names` | the table of a level's names: `rows()`, `find(name)`, `of_body(body)`; each row has the thing's `shape` and `tint` |
| `world.Built.moving()` | the bodies of the level that move, in the order of their names: what a game may act on |
| `world.good_name`, `world.good_level` | the two grammars, held before anything is looked up |
| `world.TapeFile` | a `sim.Tape` as a file that says which level it was recorded on, which image of the game ran from which tick, and the hash it was saved with |
| `world.image_for(images, tick)` | the image that computes the tick after `tick` |

**The gym** is a walled floor 16 m square with a ramp, five crates (three of them stacked),
a ball, and one walker, `gym/walker`, who is the player. Thirteen things, each with a name:
`gym/ball`, `gym/crate-1` to `gym/crate-5`, `gym/floor`, `gym/ramp`, `gym/walker`, and
`gym/wall-east`, `-north`, `-south`, `-west`. Every number of it is written out in
`src/gym.blood`.

**A name** is `level/thing`: each part of `a-z`, `0-9` and `-`, starting with a letter, at
most 64 bytes together. `Names.add` refuses a name that is taken or not written so, and keeps
the rows in the order of the names, so nothing that lists them depends on the order a level
made its bodies in.

**`made/` is kept** for the bodies a game makes while the world runs: `made/ball-17` (`src/made.blood`, `world.made_name`,
`world.made_row`). They are in no level's table; `Names.add` refuses the name.

**What a thing looks like.** Each name carries a `world.Shape` (a box by its half sizes, a
sphere, a capsule) and a `world.Tint` (red, green, blue, each 0 to 1), written out in
`src/gym.blood` beside the body they belong to. The simulation does not read them: they are
for whoever draws the level, and `look` hands them to `pkg/sense`. A test holds that every
thing of the gym has a shape of the size its body has.

**A tape file** puts the level's name and the state hash of that level at tick 0 in front of
`sim`'s own tape bytes. An edit on a tape names a body by its handle, and the same handle is
another body in another level; so a tape is played only on a level of its name that begins in
the state it was recorded on. `TapeFile.parse` refuses anything else: too short, not a tape
file, another version of the layout, a level's name not written as one, or a tape inside
that `sim` refuses.

Version 2 of the layout, which is what is written, also holds two things a replay cannot
know from inputs and edits. `saved: Option<Saved>` is the tick the world stood at when the
tape was saved and its hash there, so that a replay can say by itself whether it came to the
same world. `images: Vec<ImageAt>` says which image of the game ran from which tick: the
first at tick 0, each later one at the tick of its swap, the ids 16 hex digits; empty for a
world with no game half. A list out of order, past the tape's end or with an id that is none
is refused (`BadImages`), and so is a saved tick past the end (`BadSaved`). Version 1 is
still read: it is a world with no game half, saved with no hash. The layout is written out
byte by byte at the top of `src/tapefile.blood`. The committed `pkg/cli/tapes/gym-10000.tape`
is version 1 and was not written again.

## The same on every machine

Nothing here reads a clock, a random source, a file or a thread's identity, and the compiler
holds that: a planted read of `std.sys.Clock`, `std.sys.Fs` or `std.sys.Random` in the gym
does not compile, because no function here says `needs`. The gym's chance generator starts
at a seed written in the source.

The test "the gym is the same world every time it is built" holds two hashes written out in
it: the gym's state at tick 0 (`e80b6a7f1792f095`) and after 300 ticks with the walker
walking for 150 of them (`a42f640d8b9ac221`). They were written on x86-64 Linux,
so `blood test pkg/world` on another machine says by itself whether that machine builds and
steps the gym to the same bits. If the gym is changed on purpose, both numbers change and
are written again; the tape of `pkg/cli/tools/same.sh` is then recorded again too.

## Capabilities

`caps: [.Scheduler]`, and this package does not use it. `phys` declares it, `sim` passes it
on, and a package must grant a dependency what the dependency declares; `daemon` and `cli`
pass it on in turn. Nothing else is granted.

## Checks

```
BLOOD_NO_VERDICT_CACHE=1 blood test pkg/world
python3 pkg/world/tools/plant.py        # one planted fault for each rule above
```
