# Talking to somebody, with answers to choose from

Asked as: dialogue, dialog, conversation, talk to somebody, npc, choose an answer, dialogue tree, talk, quest giver, speech bubble

What is said is a table: a line, and the answers with the number of the line each leads to. `E` begins, and `1` and `2` answer. Nothing in the engine knows of conversations, so a line can also give a thing, open a gate or be left out for whoever has no key.

```blood
// level.blood, into `kit.Level`:
        people: [kit.person("mira", kit.at(-0.6, 0.0, 2.4), 200.0).with(.Coat, kit.rgb(0.25, 0.05, 0.08)).with(.Cap, kit.rgb(0.05, 0.05, 0.06))]

// game.blood, into `State`:
    folk: kit.Folk = kit.Folk {}, told: bool = false,
    /// The line that is said, as its number in TALK; NOBODY while nobody talks.
    talk: u64 = NOBODY,
// game.blood, in place of `after`:
fn after(mut g: State) needs { api.World } { g.folk.begin(LEVEL, g.torch); talks(mut g) }

// talk.blood, a new file:
namespace game
const NOBODY: u64 = 999
struct Said { line: str, answers: Vec<(str, u64)> = [] }
const TALK: [Said; 4] = [
    Said { line: "You are late. The gate shuts at ten.", answers: [("Is there another way?", 1), ("I will wait.", 3)] }
    Said { line: "There is, if you can keep quiet.", answers: [("I can.", 2), ("Never mind.", 3)] }
    Said { line: "Then lift it yourself. It is not locked." }
    Said { line: "Suit yourself." }
]
fn talks(mut g: State) needs { api.World } {
    let hand = kit.hand(HANDS, 0)
    if kit.person_now(LEVEL, "mira").sub(kit.player()).length() > 2.2 { g.talk = NOBODY; return }
    let _ = g.folk.turns(LEVEL, "mira", kit.player())
    if g.talk == NOBODY { g.say.offers("use", "Talk to Mira"); if hand.pressed("use") { g.talk = 0 }; return }
    let said: view Said = TALK[g.talk]
    if said.answers.is_empty() { if hand.pressed("use") { g.talk = NOBODY }; return }
    for (i, key) in [(0u64, "one"), (1, "two")] { if i < said.answers.len() && hand.pressed(key) { g.talk = said.answers[i].1 } }
    // What a line does beside being said.
    if g.talk == 2 { g.told = true }
}
fn talk_shown(g: State) -> Vec<kit.Mark> {
    if g.talk == NOBODY { return [] }
    let said: view Said = TALK[g.talk]; let rows: Vec<kit.Part> = [kit.words(said.line, kit.Ink { size: 26.0, ..LETTERS }).within(620.0)]
    for i in 0..said.answers.len() { rows.push(kit.words("${i + 1}  ${said.answers[i].0}", kit.Ink { size: 22.0, tone: AMBER, ..LETTERS })) }
    [kit.Mark { off_player: .Some(20.0), ..kit.over("mira", 0.25, kit.column(6.0, rows).lies(.Start).on(kit.Plate { tone: DARK.thin(0.7), round: 8.0, tail: 20.0, tail_long: 40.0 })) }]
}
// feel.blood, into `does`:
kit.button("one"), kit.button("two")
// feel.blood, into the way `keys`:
            kit.by("one", "1"), kit.by("two", "2")
// words.blood, into `screen`:
    for m in talk_shown(g) { out.marks.push(m.clone()) }
```
```sh
./duniya swap
./duniya step 330 --to -0.8,0.9
./duniya step 2 --press use
./duniya step 2 --press one
./duniya game-state talk --equals 1
```
**What can go wrong:** the line after `press` is the next tick's: a prompt that is offered in `after` is seen one tick later. Voices: a WAV for each line, `kit.sound(..).speech()`.
