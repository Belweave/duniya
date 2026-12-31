# Range

An indoor lighting test. No controls, weapons or rules. A fixed camera watches the work light turn blue and back again. The sun comes through the roof on the right.

With a built engine, run these commands in this folder.

```sh
../../bin/duniya load --replace
../../bin/duniya step 250
../../bin/duniya look --width 1920
../../bin/duniya look --width 1920 --view from:2.74,1.62,2.55:at:-1.5,1.32,-1.45
../../bin/duniya film out/range.mp4 --ticks 240
../../bin/duniya take --rate 30 --size 1920x1200 --after 0 --files hevc
../../bin/duniya cut range
```

In [range.blood](game/src/range.blood), change `fine.bounce` among `.Off`, `.At60` and `.At30`. Set `bounce_only: true` to see incoming diffuse light. Load again and repeat the same steps. The light switch follows the same ticks in every run.

## Surfaces

[Concrete Wall 007](https://polyhaven.com/a/concrete_wall_007) and [Concrete Floor 02](https://polyhaven.com/a/concrete_floor_02) are from Poly Haven under [CC0](https://polyhaven.com/license). The files in `concrete/` are the diffuse and OpenGL normal maps. Each was reduced from the 1K JPG to a 320 × 320 PNG. The other materials and the room are built by [room.blood](game/src/room.blood).
