# mind: what somebody sees, hears, remembers and does next

Tables of plain numbers. It moves nobody and knows no world: whoever uses it says who is there and what stands between. The parts are from
Bones ([COPIED.md](COPIED.md)); the hunter is ours.

```blood
let k = mind.Hunting.new(mind.Habits { chase: 0.7 })                 // a kind of hunter: numbers and a tree, shared
let h = mind.Hunter.at(post, facing, k)                              // one of them: all it remembers, for the state

// each tick, before physics
let wish = k.think(mut h, mesh, mut search, me, others, noises, near, nav.Filter {}, tick) { from, to =>
    (try physics.ray(from, to.sub(from))) is .Ok(.None)              // is nothing between?
}
// the walker takes `wish` as it takes a stick, and `h.facing`
```

**The hunter** stands at its post. It sees or hears somebody, goes after them, loses them, goes to where it last knew them to be and a little on, looks round, gives up and goes home.
`h.doing` says which. It follows one of any number of others (tried with 128), casts at most four rays a tick to see, and asks for a way at most once in six ticks. Counts, never time.

| Name | What |
|---|---|
| `Tree<T>`, `Mind` | A behaviour tree over your own enum: `act`, `all`, `any`, `steps`, `not`, `wait`, `every`. The whole tree is asked again each tick, so a plan is dropped the moment something above it is true |
| `Sight`, `Noise` | How clearly something is seen or heard, from 0 to 1. Cast a ray only if it is above 0 |
| `Alert` | Suspicion that rises and falls, with other borders up than down |
| `Memory`, `Trace` | Where up to eight others were last noticed, less sure with every tick |
| `Hunting`, `Habits`, `Hunter` | The hunter above |
| `Hunter.pack`, `unpack` | For a snapshot: always `HUNTER_BYTES` |

## The trial

One hunter in the gym after a player on a tape, in `src/hunt_tests.blood`, on an Apple M4 with Blood 0.0.25:

- 10,000 ticks end in the same hash twice, after going back 8 ticks at every tick, and with the mesh baked on one thread and on many.
- In them it chased 8 times, searched 12 times, looked round 5 times, gave up 4 times and came home.
- Six hunters after four players, thinking all at once on many threads, end as they do one after the other.
- A hunter's tick asks for no memory, the first one either. bbox3d's step still does when bodies fall asleep and wake ([phys](../phys/README.md)).

```
blood test pkg/mind                                                                 # the first 1,000 ticks
WAYS_FULL=1 blood test --release pkg/mind -k hunter --show-output                   # all 10,000, and prints the hashes
pkg/mind/tools/picture.py OUT.png                                                   # the mesh, two ways and the trails from above
python3 pkg/mind/tools/plant.py                                                     # planted faults
```

The hashes are written in the test, so another kind of machine says by itself whether it agrees.

## What it does not do

- **Nobody has met it with a pad in the hand.** Whether being hunted by it is any good is not known.
- No cover, no posts, no two who agree on who goes where, no companion.
- It sees one place of somebody, given by the game. Half hidden is not a thing it knows.
- A sound through a wall is half as loud, however many walls there are: one ray asks.
- It knows no doors: one that is shut is a wall to it unless the `Filter` says otherwise.
- What it does when it has caught somebody is the game's.
- Swapping the game's code carries state over by field name, and `phys.Vec3` has no text form: a `Hunter` cannot be carried over yet when its type changes.
