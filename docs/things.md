# Things from the shelf

![All forty in the plain hand](things/plain.webp)

Forty small things for a game to begin with. `duniya thing NAME` writes one to `things/NAME.glb`, `duniya thing NAME --list` says what can be changed about it, `--with style=crooked` and `--with style=neon` are two other hands, and `duniya thing NAME --code` puts its program into your game. [How it works](../pkg/shelf/README.md).

## Who walks

| | |
|---|---|
| [`blob`](../pkg/shelf/src/blob.blood) | a round one with a sprout on its head, on two feet |
| [`hound`](../pkg/shelf/src/hound.blood) | one on four legs: a hound, a fox, a pony by other numbers |
| [`bird`](../pkg/shelf/src/bird.blood) | small and round; it hops, and it flies |
| [`robot`](../pkg/shelf/src/robot.blood) | boxes and pistons, a lamp for an eye |
| [`listener`](../pkg/shelf/src/listener.blood) | tall and thin, without eyes, with ears that turn: for a walk in the dark |

## To stand about

| | |
|---|---|
| [`crate`](../pkg/shelf/src/crate.blood) | boards in a frame, to climb on, to push, to break |
| [`barrel`](../pkg/shelf/src/barrel.blood) | staves and hoops, on its end |
| [`chest`](../pkg/shelf/src/chest.blood) | gold in a box; its lid is a part that opens |
| [`bench`](../pkg/shelf/src/bench.blood) | to sit on, with a back or without |
| [`table`](../pkg/shelf/src/table.blood) | boards on four legs with a stretcher |
| [`lamp`](../pkg/shelf/src/lamp.blood) | a street lamp, its lantern on an arm |
| [`sign`](../pkg/shelf/src/sign.blood) | a post with arrows that point different ways |
| [`campfire`](../pkg/shelf/src/campfire.blood) | logs and flames in a ring of stones |
| [`well`](../pkg/shelf/src/well.blood) | a roof, a roller that turns, a bucket on its rope |
| [`cart`](../pkg/shelf/src/cart.blood) | wheels that turn, hay on it |
| [`boat`](../pkg/shelf/src/boat.blood) | planks, a mast, a sail and a rudder that turn |
| [`tent`](../pkg/shelf/src/tent.blood) | striped cloth over two poles |

## To build with

| | |
|---|---|
| [`wall`](../pkg/shelf/src/wall.blood) | a set that fits together: whole, window, doorway, corner, broken |
| [`door`](../pkg/shelf/src/door.blood) | a leaf that turns, in a frame of stone |
| [`fence`](../pkg/shelf/src/fence.blood) | a stretch that goes on into the next |
| [`stairs`](../pkg/shelf/src/stairs.blood) | steps between two walls |
| [`ladder`](../pkg/shelf/src/ladder.blood) | rails and rungs, as high as you like |
| [`bridge`](../pkg/shelf/src/bridge.blood) | planks in a bow, with rails |
| [`house`](../pkg/shelf/src/house.blood) | timber and plaster, one floor or five |
| [`tower`](../pkg/shelf/src/tower.blood) | round, with teeth or a roof and a flag |
| [`windmill`](../pkg/shelf/src/windmill.blood) | its sails turn |

## That grew

| | |
|---|---|
| [`tree`](../pkg/shelf/src/tree.blood) | a trunk that forks, a crown of cushions; another for every seed |
| [`pine`](../pkg/shelf/src/pine.blood) | skirts of twigs, with snow or without |
| [`bush`](../pkg/shelf/src/bush.blood) | close and round, with berries |
| [`rock`](../pkg/shelf/src/rock.blood) | hewn by the weather; another for every seed |
| [`cloud`](../pkg/shelf/src/cloud.blood) | cushions, flat below, to look at or to stand on |
| [`mushroom`](../pkg/shelf/src/mushroom.blood) | a large one and its children |
| [`flower`](../pkg/shelf/src/flower.blood) | petals, a stalk, two leaves |
| [`grass`](../pkg/shelf/src/grass.blood) | a tuft to be sown in hundreds |

## To pick up

| | |
|---|---|
| [`coin`](../pkg/shelf/src/coin.blood) | on its edge, with a star or a hole |
| [`key`](../pkg/shelf/src/key.blood) | a bow of rings, a shaft, teeth |
| [`sword`](../pkg/shelf/src/sword.blood) | held at the origin, straight or curved |
| [`shield`](../pkg/shelf/src/shield.blood) | round, or drawn down to a point |
| [`potion`](../pkg/shelf/src/potion.blood) | a bottle with something in it |
| [`lantern`](../pkg/shelf/src/lantern.blood) | a flame behind glass, its ring a part that swings |

## Two other hands from the same programs

Only the numbers and colours of [`style.blood`](../pkg/shelf/src/style.blood) differ: how many sides a round thing has, how thick a leg is, how far all of it is bent, what shines.



## What is to lay on

Three pictures each, for `.covered(colour, normal, rough)` on a piece: `duniya thing bricks` writes them and says the line.

| | |
|---|---|
| [`planks`](../pkg/shelf/src/planks.blood) | boards with their grain; three pictures without a seam |
| [`bricks`](../pkg/shelf/src/bricks.blood) | a wall in mortar; three pictures without a seam |
| [`stones`](../pkg/shelf/src/stones.blood) | field stones with moss between; three pictures without a seam |
| [`cloth`](../pkg/shelf/src/cloth.blood) | woven, plain or in stripes; three pictures without a seam |
| [`iron`](../pkg/shelf/src/iron.blood) | plates with rivets, clean or rusty; three pictures without a seam |
| [`turf`](../pkg/shelf/src/turf.blood) | short grass with flowers; three pictures without a seam |


## A house of one's own hand

```sh
duniya thing house --code                         # things/make/house.blood and things/make/style.blood
duniya thing-make things/make/house.blood         # things/house.glb, from there on by your own colours
```

The sheet above was drawn on x86-64 Linux. Each thing is scaled to fit its space.
