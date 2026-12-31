# stream: worlds bigger than memory

A level is one place that is loaded whole. This package is for a place that is not: its heavy data lies in a file cut into **pages**, a **carrier** brings them, and a **keeper** says which to fetch, which to have and which to let go.
It is plain sums: it opens nothing but through the carrier, reads no clock, and knows no chip.

**Five rules.**
1. *A floor that is always there.* The coarsest form of everything comes first and never leaves. There is never a hole.
2. *Fetched for where one can be soon.* Worth = the dots the picture is off by without a page, times how likely that place is seen in the next seconds, over the page's bytes. The highest first; what is worth least goes when room is wanted. A game that knows its way says so (`along`), another is guessed for (`anywhere`).
3. *The world does not know.* No tick asks whether something is loaded.
4. *A budget, held and told* (`Room`, `Receipt`). A machine with too little room is a little coarser everywhere (`Keeper.may`), not right here and far off there.
5. *Proof.* `stream.tool course` drives a course against a slow disk and names every place that was late, for how long, by how many dots, and what it waited for.

| File | |
|---|---|
| `src/keeper.blood` | the keeper. Its lists are open: `states` of each page, `drawn` of each item, `now`, `soon`, `may`, `receipt` |
| `src/guess.blood` | where an eye may be in the next seven seconds |
| `src/pages.blood` | the file: a list, then all floors behind each other, then what is finer. A page is what the chip wants to the byte, packed to about 45%, named by its hash |
| `src/carrier.blood` | `Carrier`: "these bytes, please". A file; bytes in memory for tests |
| `src/road.blood` | between the loop that draws, which never waits, and the thread that fetches (`Book.carries`) |
| `src/plot.blood` | where on the chip each page lies: room given out and taken back |
| `src/disk.blood` | a disk that is none: so many bytes a second, so long to find one |
| `program/` | `stream.tool`: `course` drives a way against a slow disk, names late places and draws what is there, from above and from the eye (PNG); `live` is the same with a real file, a real thread and the clock; `world` makes 8 by 8 km from a number |

```sh
blood build --release stream.tool.main -o bin/streamtool
bin/streamtool world 7 2 /tmp/w
bin/streamtool course /tmp/w.pages /tmp/w.way /tmp/out kmh=160 disk=slow chip=32 eyes=50 truth
bin/streamtool live /tmp/w.pages /tmp/w.way kmh=400 chip=32
```

**How a game uses it.** `duniya cells land/coast.land` cuts its land (`pkg/cells`), and its light says `streams: .Some(kit.Streams { file: "land/coast.pages", megabytes: 48.0 })`. What came to be drawn is `pkg/stage/src/streams.blood`,
and the chip's side is gfx's *yard* (`loose.blood`). A trial game flew a bird over 32 million triangles and two million plants that way, with 96 MB of them on the chip (the example `wide` at the tag `before-the-clean-2026-12-30`).

**What it costs**, on an x86-64 machine of 8 threads: the keeper 0.16 ms a picture for 2,000 things and 0.4 ms for 12,000; with a real file at 900 km/h over the 8 km the loop was held up 0.8 ms in the middle and 1.7 ms in one picture of a hundred, and two places were late by 2.5 dots.

**What is not there.** One fineness gives way to the next at once (`Drawn.of` says for what share of the dots it should not). Bodies are whole from the beginning. Pictures and models of things are not streamed, and no page
comes from the web. The floor grows with the world: there is no coarser form for several cells together, so 8 by 8 km have 29 MB of it.

**No hole between cells** is not a matter of care: a cell is cut along sides of triangles, and the rule that makes its coarser forms never moves an open border. So a border is the same line in every fineness. `cut` compares them for every cell, and says WRONG.
