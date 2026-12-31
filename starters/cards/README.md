# The Golden Seven

A fishing game for two, against an owl that can remember every card. Choose 1, 2 or 3 for a drowsy, awake or hungry opponent.

Play a card with 1, 2 or 3. You can also move with the arrows and play with Space, use the pad, or tap a card. If its number is on the table, you must take a match. Otherwise take cards that add up to it. When several choices glow, use Left and Right to choose, then Play. A card that takes nothing stays on the table.

Most cards, most suns and the seven of suns each score one point. Sweep the whole table for a bonus point. At the end of a round, Space deals again. Lead with seven points or more to win. R starts over.

Try changing `GOAL` in `game/src/rules.blood`, the risk weight in `game/src/head.blood` or the four inks in `game/src/table.blood`, then run `./duniya swap`.

Watch the last hand with `./duniya tape-run tapes/whole-game.tape --anew --replace` and `./duniya look`. The owl wins this one.
