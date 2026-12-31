# The game's words in another language

Asked as: language, translate, translation, localization, localisation, another language, multiple languages, i18n, Russian, German, umlauts

Every word on the screen is one of your own functions', so a translation is a function too: a word in, the words out. The player chooses, by a key here.

```blood
// game.blood, into `State`:
    tongue: Tongue = .English,

// tongues.blood, a new file:
namespace game

@derive(Copy, Eq, Show, std.Json) pub enum Tongue { English, Deutsch, Russian }
fn Tongue.next(t: Tongue) -> Tongue { match t { .English => .Deutsch, .Deutsch => .Russian, .Russian => .English } }

/// All that the game says, each once and in every language beside each other. What has none is shown as it stands, so that nothing is ever empty.
const ALL: [(str, str, str); 3] = [
    ("Open the gate", "Tor öffnen", "Открыть ворота")
    ("Nobody has come this way for a long time.", "Hier ist lange niemand mehr gegangen.", "Здесь давно никто не проходил.")
    ("Find the way out of the yard", "Finde den Weg aus dem Hof", "Найди выход со двора")
]
fn Tongue.says(t: Tongue, words: str) -> str {
    for (english, deutsch, russian) in ALL { if english == words { return match t { .English => english.clone(), .Deutsch => deutsch.clone(), .Russian => russian.clone() } } }
    words.clone()
}

// feel.blood, into `does`:
kit.button("tongue")

// feel.blood, into the way `keys`:
            kit.by("tongue", "L")

// game.blood, at the end of `happens`:
    if kit.hand(HANDS, 0).pressed("tongue") { g.tongue = g.tongue.next() }

// words.blood, into `screen`:
    // In your own `screen` write `goal(g.tongue.says("Find .."))`, and the same for a line and a prompt, where they are made.
    out.marks.push(kit.on_screen("here", 1.0, 0.0, kit.words(g.tongue.says("Find the way out of the yard"), LETTERS)))
```

```sh
./duniya swap
./duniya step 2 --press tongue
./duniya step 2 --press tongue
./duniya look   # says Найди
```

**Which letters:** the engine's plain face has Latin, Greek and Cyrillic. Another script wants a font of its own that has it (`FILES` in `words.blood`), and it is laid from left to right, letter by letter: **Arabic, Hebrew and the scripts of India do not
come right yet**, Chinese and Japanese do with such a font but break lines only at blanks.
**What can go wrong:** German is a third longer: `.within(400.0)` breaks a line, and `look` says what is cut off. Keep what is said in the state in English and translate where it is shown.
