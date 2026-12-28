# What was copied

From [BloodGrip](https://github.com/IchoTolotos/bloodgrip) by Pablo Thiermann, MIT, commit `11d4df0433af5e434c621bf3ec02e1b52d9391e2` of 28 December 2026: its whole `src/`, tests and
all, and `docs/recordings.md`. Its notice is [LICENSE-BLOODGRIP](LICENSE-BLOODGRIP) in full. The namespace is still `bloodgrip`, so that a later version can be laid over this one:
copy its `src/` here, do again what the table says, and run `blood test pkg/grip`.

| File | What was changed | Why |
|---|---|---|
| `src/joins.blood` | In `dips`, two speeds that differ by less than a thousand-millionth of themselves count as equal, and the first of them is the slowest | One test of 78 failed here. In its move the two slowest frames are equally slow, and which of them was reported hung on the last digit of a sine. Neither Blood nor the port is at fault: 0.0.24 and 0.0.25 give the same digits. A reader must say the same moment on every machine |
| `src/hand.blood` | `Luck.new` and `Weight.of` are no longer `priv` | `live.blood` calls them |

Everything else in these files is as it was: `advice`, `check`, `course`, `lenses`, `math`, `recordings`, `report`, `rides`, `shot`, `support`, `take`, `tape`, and every `*_tests.blood` but one.

**Ours:** `src/live.blood` and `src/live_tests.blood`, the same body for a move that is known only as far as it has gone; `credits/`; `tools/`.

**Left there:** `bloodshot/` (the bridge to its cameras, the operator, crane and car that can be drawn, the sets), the rehearsal film and the example.

## The recordings

Every step, breath and tremor is a recording of somebody's, and each has terms of its own. Who made them, and what was changed, is in [docs/recordings.md](docs/recordings.md).

| Recording | For | From | Terms | Goes with a game as |
|---|---|---|---|---|
| Walking, running | whatever is carried: shoulder, hip, stabilizer, gimbal | TUM-VIE | CC BY 4.0 | [credits/hands.txt](credits/hands.txt) |
| Standing | the same | Camera Shakify | CC0 | the same |
| Street | a car | comma2k19 | MIT | [credits/street.txt](credits/street.txt) |
| Hover | a drone | Turbulence Dataset | CC BY 4.0 | [credits/hover.txt](credits/hover.txt) |

`duniya app` and `duniya page` put the credit of each into the notices by themselves when the game asks for such a hold, and leave out of the program the recordings that it does not ask for
(`pkg/ship/tools/ship.py`, `held_by`).
