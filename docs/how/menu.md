# A title, a settings page and a pause

Asked as: menu, main menu, title screen, settings, options, start screen, volume, pause menu, pause, settings menu
![the title over the yard, with rows for sound and mouse](pictures/menu.webp)

A title stands before the game with a row for each thing that can be set: up and down choose, left and right change, the last row begins. The pause of a new game is there already: `pause` in `words.blood`.

```blood
// game.blood, into `State`:
    menu: Menu = Menu {},

// menu.blood, a new file:
namespace game

/// Whether it is there, which row is chosen, whether the stick is still held; and what was set, from 0 to 10.
@derive(Eq, std.Json) pub struct Menu { open: bool = true, at: u32 = 0, held: bool = false, set: Vec<u32> = [8, 5] }
const ROWS: [str; 3] = ["Sound", "Mouse", "Begin"]

/// While it is open the hands are the menu's. True: nobody walks.
fn Menu.takes(mut m: Menu, hand: kit.Hand) -> bool needs { api.World } {
    if !m.open { return false }
    let (s, row) = (hand.stick("walk"), m.at.to_u64())
    if !m.held {
        if s.y > 0.5 && m.at > 0 { m.at -= 1 } else if s.y < -0.5 && m.at < 2 { m.at += 1 }
        if row < 2 && s.x < -0.5 && m.set[row] > 0 { m.set[row] -= 1 } else if row < 2 && s.x > 0.5 && m.set[row] < 10 { m.set[row] += 1 }
    }
    m.held = s.x.abs() > 0.5 || s.y.abs() > 0.5
    if m.at == 2 && (hand.pressed("use") || hand.pressed("jump")) { m.open = false }
    true
}
fn title(m: Menu) -> kit.Mark {
    let rows: Vec<kit.Part> = [kit.words("THE YARD", kit.Ink { size: 84.0, ..LETTERS })]
    for i in 0u64..3 { rows.push(kit.words("${ROWS[i]}  ${if i < 2 { "${m.set[i]}" } else { "" }}", kit.Ink { size: 32.0, tone: if i == m.at.to_u64() { AMBER } else { PALE }, ..LETTERS })) }
    kit.Mark { covers: true, ..kit.on_screen("title", 0.1, 0.5, kit.column(8.0, rows).lies(.Start)) }
}

// feel.blood, in place of `moves`:
fn moves(mut g: State) needs { api.World } {
    let hand = kit.hand(HANDS, 0)
    if g.menu.takes(hand) { return }
    kit.steps(kit.by_look(kit.Go { fast: hand.down("run"), jump: hand.pressed("jump"), ..hand.go("walk") }, PACE).round_corners(), PACE)
}

// words.blood, into `screen`:
    if g.menu.open { return kit.Screen { marks: [title(g.menu)] } }

// door.blood, into `table`:
    kit.mix<State>(mut t) { g => kit.mixed([]).loud(g.menu.set[0].to_f32() * 0.1) }
```

```sh
./duniya swap
./duniya step 2 --walk left
./duniya step 1
./duniya game-state menu.set   # says 7
./duniya look   # says THE YARD
```

**To change:** the mouse is `mouse: g.menu.set[1].to_f32() * 0.036` in `view`. **What can go wrong:** what was set is forgotten when the program ends ([saving.md](saving.md)).
