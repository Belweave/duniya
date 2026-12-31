# A level from a map of letters, or from a picture

Asked as: level from a picture, level from an image, tilemap, tile map, text map, grid, level editor, map from a png, dungeon, maze, level layout

![a small dungeon from above, made from eight lines of letters](pictures/level-from-a-map.webp)

One letter is two metres of ground: `#` a wall, `.` floor, `~` water that nobody is to walk in, `o` a pillar, `@` where one begins. The level is worked out while the game is compiled, so a map costs nothing while one plays.

```blood
// level.blood, a new file:
namespace game

const MAP: Vec<str> = [
    "###########"
    "#@..#.....#"
    "#...#..o..#"
    "#.........#"
    "#####.#####"
    "#...o.~~..#"
    "#.....~~..#"
    "###########"
]
const CELL: f32 = 2.0
/// The middle of a cell. It lies as `look --view above` shows it: the first letter of a line is at +x, the last line at the highest z.
fn cell(across: u64, down: u64) -> kit.V3 { kit.at(0.0 - across.to_f32() * CELL, 0.0, down.to_f32() * CELL) }

fn level() -> kit.Level {
    let (all, start): (Vec<kit.Piece>, kit.V3) = ([], kit.V3 {})
    for down in 0..MAP.len() {
        let line: view str = MAP[down]
        let from: u64 = 0
        // What is the same side by side is one long piece: a wall of eleven cells is one box and not eleven.
        for across in 0..line.len() {
            let sign = line.byte(across)
            if sign == 64 { start = cell(across, down) }
            if across + 1 < line.len() && line.byte(across + 1) == sign { continue }
            let (a, b) = (cell(from, down).add(kit.at(CELL * 0.5, 0.0, CELL * 0.5)), cell(across, down).sub(kit.at(CELL * 0.5, 0.0, CELL * 0.5)))
            from = across + 1
            if sign == 35 { all.push(kit.slab(kit.at(b.x, 0.0, b.z), kit.at(a.x, 2.6, a.z), kit.BRICK)); continue }
            all.push(kit.slab(kit.at(b.x, if sign == 126 { -1.3 } else { -0.4 }, b.z), kit.at(a.x, if sign == 126 { -1.2 } else { 0.0 }, a.z), if sign == 126 { kit.DARK_WATER } else { kit.PAVING }))
            if sign == 111 { all.push(kit.pillar(cell(across, down), 0.4, 2.6, kit.STONE)) }
        }
    }
    kit.Level { name: "map", start, facing: 0.0, pieces: all, open: 0.3 }
}
pub const LEVEL: kit.Level = level()
// light.blood, into the look:
    sun: kit.rgb(2.0, 1.8, 1.4)
    sun_high: 62.0
```
```sh
./duniya load --replace
./duniya step 60 --walk forward
./duniya show player   # says map/player
./duniya look --view above
```
