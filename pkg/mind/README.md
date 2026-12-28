# mind: how somebody gets about; and a hunter

Tables of plain numbers. It moves nobody and knows no world: whoever uses it says who is there and what stands between.

**`Legs` is what the engine uses** ([`play`](../play/README.md#those-who-walk-by-themselves)): going somewhere for as long as it takes, for everybody in a game's level.

```blood
let l = mind.Legs {}                                                  // all that one who goes remembers, for the state
let wish = l.go(mut trail, mind.Errand { me, who, goal, tick }, others)   // `trail`: a nav.Moment that was told what there is, and a Search
l.trip                                                                // .Goes, .There, .NoWay or .Waits; `l.left` metres
```

- **There is no way** is said in the tick it is asked, before a step is taken, and taken back when there is one. They go as near as they get, unless told to stay.
- **On the spot for a third of a second** something is in the way: they step back and come at it anew, then keep off that place for ten seconds and ask for another way, and when nothing helps they stand and say so.
- **Two who meet** pass where there is room for both. Where there is not, the one with the higher number goes back along the way it came to where the other gets by. The player has the lowest.
- **What moves is waited for**: beside where it will be, on it, and off again.
- **A jump gets its run**: back in line with where it lands, then fast enough, or once more from the start.
- The ground changed and the way still holds: it is asked for again after three quarters of a second, for there may be a shorter one. If it does not hold, at once.

What people see, hear and want is not here but in the game's own words, [`pkg/kit`](../kit/README.md) (`senses.blood`, `ways.blood`, `hunter.blood`).

## The hunter, the tree and the senses

The rest of this package came before that. **No game uses it now**: a game's image may have no part of it. It stays for its trial of 10,000 ticks, which walks `nav`'s fixed mesh on many threads. The parts are from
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
| `Hunter.sends`, `asks_again`, `sees_now` | Its post is elsewhere now: a round is a post that moves on. The ground changed. Whether it has whom it is after in sight |
| `Noise.at_once`, `SOMETHING`, `Alert.startle` | A thing that falls: one tick of it makes curious, and is gone and looked for, though nobody made it |
| `Hunter.pack`, `unpack`, `HUNTER_FORM` | For a snapshot, and for a state that outlives a swap: always `HUNTER_BYTES`, in the form with that number |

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

- **Legs are tried in the real world elsewhere**: 252 levels and 2,814 ways in `pkg/stage/src/trial_tests.blood`.
- **Nobody has met the hunter with a pad in the hand.** What a game has is `kit.Hunter`, written anew in the game's words to do the same.
- No cover, no posts, no two who agree on who goes where, no companion.
- It sees one place of somebody, given by the game. Half hidden is not a thing it knows.
- A sound through a wall is half as loud, however many walls there are: one ray asks.
- It opens no doors: one that is shut is a wall to it unless the `Filter` says otherwise. Once one has opened it is told (`asks_again`).
- What it does when it has caught somebody is the game's.
- **Carried over a swap.** A game's state goes from one type to the next as text, by its fields' names, and a `Hunter` has arrays, which have no text form. So whoever keeps one keeps
  its bytes as numbers with `HUNTER_FORM` beside them (`play` and `kit` do so with `Legs`): any state type carries those. The numbers of its kind are handed in with every
  `think`, so an edit of them holds from the next tick and nothing is forgotten. A `Hunter` that itself has other fields one day gets another form, and one of an older form begins anew where it stands.
