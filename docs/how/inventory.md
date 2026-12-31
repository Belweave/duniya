# An inventory

Asked as: inventory, items, bag, backpack, carry things, equipment, use an item, item slots, hotbar
![three slots at the foot of the picture, an apple and a rope in them](pictures/inventory.webp)

What somebody carries is a list of your state: which thing, and how many. The numbers 1 to 3 choose one, and `use` uses it up. The row at the foot of the picture is drawn from the list.

```blood
// game.blood, into `State`:
    bag: Vec<Carried> = [], chosen: u32 = 0, healed: u32 = 0,

// bag.blood, a new file:
namespace game
@derive(Copy, Eq, Show, std.Json) pub enum Item { Apple, Rope, Coin }
@derive(Copy, Eq, Show, std.Json) pub struct Carried { what: Item, many: u32 }
/// A thing's name, how many go into one slot, and its colour in the row.
fn Item.about(i: Item) -> (str, u32, kit.Tone) { match i { .Apple => ("Apple", 5, kit.tone(0xc0392b)), .Rope => ("Rope", 1, kit.tone(0xb08d57)), .Coin => ("Coin", 99, kit.tone(0xe2b93b)) } }
const SLOTS: u64 = 3
/// Puts one in. False when there is no room.
fn takes(mut g: State, what: Item) -> bool {
    for i in 0..g.bag.len() { if g.bag[i].what == what && g.bag[i].many < what.about().1 { g.bag[i].many += 1; return true } }
    if g.bag.len() >= SLOTS { false } else { g.bag.push(Carried { what, many: 1 }); true }
}
fn uses(mut g: State) {
    let i = g.chosen.to_u64(); if i >= g.bag.len() { return }
    match g.bag[i].what { .Apple => g.healed += 1, .Rope => { g.say.tells("Nothing to tie it to.", 2.0); return }, .Coin => return }
    g.bag[i].many -= 1; if g.bag[i].many == 0 { let _ = try g.bag.remove(i) }
}
fn bag_shown(g: State) -> kit.Mark {
    let slots: Vec<kit.Part> = []
    for i in 0..SLOTS {
        let on = i == g.chosen.to_u64()
        let inside = if i < g.bag.len() { let (name, _, tone) = g.bag[i].what.about(); kit.column(2.0, [kit.disc(26.0, tone), kit.words("$name ${g.bag[i].many}", kit.Ink { size: 15.0, ..LETTERS })]) } else { kit.space(1.0, 1.0) }
        slots.push(inside.least(74.0, 64.0).on(kit.Plate { tone: DARK.thin(0.6), round: 6.0, pad: 6.0, pad_high: 6.0, edge: if on { 3.0 } else { 1.0 }, edge_tone: if on { AMBER } else { PALE.thin(0.4) } }))
    }
    kit.on_screen("bag", 0.5, 1.0, kit.row(8.0, slots))
}
// feel.blood, into `does`:
kit.button("one"), kit.button("two"), kit.button("three")
// feel.blood, into the way `keys`:
            kit.by("one", "1"), kit.by("two", "2"), kit.by("three", "3")
// game.blood, at the end of `happens`:
    // Where things lie about, `takes` stands where docs/how/pick-up.md counts.
    if api.World.tick() == 1 { for x in [Item.Apple, .Apple, .Rope] { let _ = takes(mut g, x) } }
    let hand = kit.hand(HANDS, 0)
    for (i, name) in [(0u32, "one"), (1, "two"), (2, "three")] { if hand.pressed(name) { g.chosen = i } }
    if hand.pressed("use") && g.say.prompt is .None { uses(mut g) }

// words.blood, into `screen`:
    out.marks.push(bag_shown(g))
```
```sh
./duniya swap
./duniya step 2 --press use
./duniya game-state healed --equals 1
./duniya look   # says Apple 1
```

**What can go wrong:** the same press opens the gate and eats an apple: hence `g.say.prompt is .None`. A bag that stops the game while one looks into it is a `menu` ([menu.md](menu.md)).
