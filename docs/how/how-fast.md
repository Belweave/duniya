# How fast may it run?

Asked as: free picture rates, uncapped fps, frame rate limit, frames per second, benchmark a game, how fast may it run

A game normally waits for the display. To try another rate for one play, use `./duniya play --pace free`, `--pace 144` or `--pace display`. That opens a window. The reply says what the system granted.

After closing a play window on macOS, look for `input to present` in `.duniya/play/log.txt`. Each sample starts with the oldest key, button, pointer or scroll event since the previous picture and ends when the next picture is handed over. A missing timestamp or an event already a second old when read gives no sample. The mean and worst are milliseconds. A key may still be waiting for a game tick. The measurement excludes the device, pad polling, the compositor and the screen.

To choose a rate in the game itself, set `rate` in `kit.Fine` or tell the engine each tick. Try the latter in a new yard.

```blood
// game.blood, at the end of `happens`:
    g.say.runs_at(.AtMost(144))
```

On Linux, stop the daemon with `./duniya daemon-stop` and set `export DUNIYA_SLOW_LIGHT=1` before loading the game so that `pace` can draw lit frames. Draw a second of the game again, off screen. These commands leave the world at tick 60.

```sh
./duniya swap
./duniya step 60
./duniya pace --frames 60  # says pictures_per_second
```

**To change** the limit, use `.Free`, `.Display` or `.AtMost(n)` for 10 through 1000. To leave it up to the player, omit the call above and keep the yard’s `.Rate` entry in the pause menu. A choice there is kept between plays. The command line wins over all of them.

**What can go wrong** when comparing games? A page follows its display. A hidden window, a quiet menu or another program using the chip changes the numbers. Use `pace` on the same machine, at the same point in each game. It repeats prepared pictures. Its rate includes waiting for the chip to finish. The processor column covers the screen and drawing commands. `slowest` splits the longest interval at the moment a drawing slot became free. Its first part includes waiting on earlier submissions and any other work between pictures. Its second is the processor time of that same picture. Picture 1 starts the measured run. Graphics times come from a separate pass, where supported. Neither measures how soon a real screen lights up after a press. The world still takes sixty steps a second.

**What moves between ticks?** In the yard, turn with the mouse or hold the right stick. The camera turns for each picture. The game still gets one record per tick. A turning body takes the short arc between its two rotations. A thrown body or a form drawn with `kit.shows` follows a parabola estimated from its last three positions. Give each form the same number from tick to tick and use `.jumps()` for a cut. An abrupt change of speed falls back to a straight line. The drawing has no effect on collisions or recorded state.
