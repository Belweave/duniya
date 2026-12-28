# `bloodgrip`, in `pkg/grip`: a camera that somebody holds

You say where a camera stands, what it looks at and when; it works out the move, puts a body on it (a shoulder that breathes and takes steps, a crane that bounces as it lands) and says in
words what is wrong with it. It is [BloodGrip](https://github.com/IchoTolotos/bloodgrip), taken over nearly untouched: [COPIED.md](COPIED.md) says what was changed, and whose recordings are in it.

A game never calls it. It writes a `kit.Shot` in a scene (`MORE.md` of a new game) or a `kit.Held` in its view (`FEEL.md`), and `pkg/stage/src/shots.blood` and `held.blood` do the rest:

| What is known | What is used | How long it takes (Apple M4, release) |
|---|---|---|
| The whole move: marks, turns, pulls | `Shot.take`, once, when the level is made. `Take.at` then answers for any moment | 0.4 to 3.4 ms for a take of 6 to 20 seconds |
| Only what has happened: somebody is followed, or one plays | `Grip` and `Body` of `live.blood`, a reading a tick | 0.4 to 1.0 us a tick; 0.6 ms at most to unpack the recordings, once |

A `Body` is `Shot.take`'s own body to the last bit, two readings late. Metres, seconds, degrees, `f64`; y is up, and pan 0 looks along **-z** with +x on the right. `kit` counts its angles
otherwise, and `pkg/stage/src/shots.blood` is the one place that turns the one into the other. Nothing here is in a hash: its sines and roots are `std`'s.

`blood test pkg/grip` runs BloodGrip's 78 tests and ours; `python3 pkg/grip/tools/plant.py` plants the faults that they must catch.
