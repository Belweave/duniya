# From the web: HTML, React, a canvas

Asked as: web developer, from the web, javascript, typescript, react, html and css

You know how to build a page, and want to make a game. Much of what you know is of use, under other names.

| On the web | Here | What is different |
|---|---|---|
| `package.json`, `npm run dev` | `duniya new ../my-game`, `./duniya load` | nothing to install in the game's folder |
| hot reload | `./duniya swap` | state is kept, always: the world goes on in the middle of a jump |
| React state, a store | `State` in `game.blood` | one for all; you change it in place, `g.score += 1` |
| a reducer | `happens(mut g: State)` | called 60 times a second, and not when something happened |
| `render()` out of state | `screen(g, f)` in `words.blood`; `kit.shows(..)` for things | the same idea: say what is there now, never what is to change |
| flex row and column | `kit.row(8.0, [..])`, `kit.column(..)` | |
| CSS | an `Ink` for letters, a `Plate` behind them | values, no cascade |
| `onClick` | `hand.pressed("use")`, `p.on(LEVEL)` for the pointer | you ask in the tick |
| `setTimeout`, `await` | a number you count: [timers](../how/timers.md) | nothing waits, nothing is asynchronous |
| `Math.random()` | `api.World.draw()` | the same again after going back |
| `Date.now()` | `kit.seconds()`, the world's own time | the real clock cannot be asked |
| `fetch`, WebSocket | **none**: a game reaches no net | |
| localStorage | **none yet** | [saving](../how/saving.md) |
| `console.log` | a field of `State`, `./duniya game-state` | [find a fault](../how/find-a-fault.md) |
| Jest, Playwright | a file of commands with `game-state NAME --equals` | [tests](../how/test-my-game.md): fast, and never flaky |
| `npm run build`, dist | `./duniya page` | a folder for any host: [a page for friends](../how/page-for-friends.md) |
| TypeScript | Blood | also typed and inferred. No `null`: `Option`, `.Some(x)`, `.None`. No exceptions: `fails`. No garbage: you say `.clone()` where a thing is wanted twice |

**Three things that are new**

- **Lengths are metres, y is up**, and somebody who looks along +z has +x at their left. A person is 1.8 high, a door 2.1, a walk 1.5 a second.
- **Every number has a kind.** A length is `2.0` and not `2`; a count becomes a length by `.to_f32()`.
- **You cannot see it by reading.** Look at the picture after each change: `./duniya look`.

**What you will miss:** npm, the browser's developer tools, a language that all your friends read. A page that opens everywhere: a game here wants WebGPU, which older browsers and phones do not have. Text for a screen reader: the game is a picture, and nobody who cannot see it is told
what is on it yet.

**What you gain:** the same code is a page and an app on a Mac. No build tool to set up. An afternoon is enough for something that walks, rains and opens a gate.

**A game of cards, words or buttons, flat:** stay with HTML. It is better at that than any engine.
