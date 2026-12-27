# motion

Puts open motion capture on one skeleton, so that a figure can use clips from two collections. It makes the runs and turns of the figure in the grey room.

You do not call it by hand. `pkg/walk/tools/clips.sh` does it all: it fetches the data, runs this tool, and cooks the clips.

```sh
pkg/walk/tools/clips.sh
```

## What it does

The first collection, 100STYLE, has walks of one actor in many styles, but only slow runs. The second, from Carnegie Mellon University, has real runs, by other people with other bodies. This tool reads a take of the second and writes it as a BVH file on the skeleton of the first.

1. Each joint takes the turn of the matching bone, corrected for how the two skeletons rest.
2. The path of the hips is scaled by the length of the legs. Time is scaled by the square root of that, so a longer leg swings slower, as it does in life.
3. While a foot is on the ground it is held in one place, and the leg is bent to reach it. If the leg is too short the hips come down a little.

The long account is at the top of [`src/retarget.blood`](src/retarget.blood).

```sh
blood build motion.main --release -o tools/motion/build/motion
tools/motion/build/motion pkg/walk/runs.txt tools/motion/data/100style tools/motion/data/cmu OUT
```

`runs.txt` says which frames of which take make each clip.

## Files

- [`SOURCES.md`](SOURCES.md): both collections, their licences, the credit you must give, and the SHA-256 of every file. **Read it before you ship a clip.**
- `fetch.sh`: downloads the files into `data/`. `fetch.sh --verify` only checks them.
- `zip_range.py`: reads a few files out of a large zip on a server without downloading all of it.
