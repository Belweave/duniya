# What is heard

**The engine has no sound of its own that you did not ask for, and a game that says nothing is silent.** What sounds, how, where and how loud are lines of this game's files, as the picture is. Decide what one should hear before
you decide what makes the noise: a race is its motors, a dark place is its echoes, a tune is its beat.

There are three things, and each is plain values that you hand over after every tick:

| | What it is | Where |
|---|---|---|
| **Sounds** | what there is to be heard with: a recording, layers that you put together, or your own function | `sounds:` in the level |
| **Voices** | what sounds now: which sound, where, how high, how loud, which of its knobs is how far turned. One you no longer say goes away | `kit.sounds` in the door |
| **The mix** | groups, which goes down under which, the whole, a room, whose ears | `kit.mix` in the door |

Nothing of it is on the tape or in the state: it is heard, and no tick reads it. All that you change glides, so nothing clicks.

## This yard, with sounds of its own

An example and **nobody's yard to keep**. A new file, `game/src/sound.blood`: a gutter that drips, wind, a bell when the gate opens, and feet of its own. No file is read.

```blood sound
/// WHAT IS HEARD: all of it is said here, after every tick.
namespace game

pub const SOUNDS: Vec<kit.Sound> = [
    // One tone that rises as the hole in the water closes, and a small one after it.
    kit.made("drop", [kit.layer(.Sine).hz(760.0).slides(1.4, 0.06).dies(0.19).loud(0.5), kit.layer(.Sine).hz(1490.0).after(0.05).dies(0.12).loud(0.18)])
    kit.made("wind", [kit.layer(.Pink).loud(0.8).band(400.0, 1.3).by("gust")])
    // Two waves that are not heard bend two that are: that is what makes it metal.
    kit.made("bell", [
        kit.layer(.Sine).hz(330.0).dies(4.5).loud(0.35).bent_by(1, 1.4), kit.layer(.Sine).hz(462.0).dies(1.2).mute()
        kit.layer(.Sine).hz(331.3).dies(3.6).loud(0.2).bent_by(3, 0.8), kit.layer(.Sine).hz(909.0).dies(0.5).mute()
    ])
    kit.made("heel", [kit.layer(.Sine).hz(96.0).slides(0.7, 0.05).dies(0.16).loud(0.5), kit.layer(.White).dies(0.09).loud(0.35).band(1.0, 0.8).by("grit")])
]

fn sounds(g: State) -> Vec<kit.Voice> needs { api.World } {
    let out: Vec<kit.Voice> = []
    let now = kit.moment()
    // Every 1.4 seconds a drop, to the sample, and each has its own number: a voice is known by its sound and its number.
    let n = (now / 1.4).floor()
    out.push(kit.voice("drop", n.to_u64()).on(n * 1.4).once().at(kit.at(2.9, 0.1, 5.6)).rate(0.9 + 0.07 * (n.to_u64() * 7 % 4).to_f32()).loud(0.6))
    // The wind is one voice for ever, and its knob goes up and down.
    out.push(kit.voice("wind", 0).turn("gust", 1.0 + 0.5 * std.f32.sin((now % 1000.0).to_f32() * 0.7)).loud(0.22).in_group("air"))
    if g.opened { out.push(kit.voice("bell", 0).once().at(kit.at(0.0, 3.4, 6.2))) }
    out
}

/// A foot has come down: whose, on what, how fast they go. `foot.n` is no other step's.
fn step(foot: kit.Foot) -> Vec<kit.Voice> {
    let grit = match foot.on { .Stone => 2600.0f32, .Wood => 1100.0, .Metal => 3900.0, .Water => 800.0 }
    [kit.voice("heel", foot.n).once().at(foot.at).turn("grit", grit * if foot.side == 0 { 1.0 } else { 1.12 }).loud(0.10 + 0.05 * foot.speed)]
}

/// The air goes down under everything else that is said, and one hears with the ears of whoever is played.
fn mix(_g: State) -> kit.Mixed { kit.mixed([kit.group("air").loud(0.9)]).loud(0.8) }
```

Three lines in the door (`door.blood`), below `kit.draws`:

```blood door
    kit.sounds<State>(mut t) { g => sounds(g) }
    kit.falls<State>(mut t) { _g, foot => step(foot) }
    kit.mix<State>(mut t) { g => mix(g) }
```

And in the level (`level.blood`), in place of the line `steps: 1.0`, which is how loud the engine's own feet are:

```blood level
        sounds: SOUNDS
```

Nobody here can hear, and you need not: `./duniya listen` says what each voice did, and draws it.

```sh
./duniya swap
./duniya step 460 --to 0,4.6
./duniya step 30 --press use
./duniya step 90
./duniya listen --ticks 580 --groups
```

## Sounds

- **A recording:** `kit.sound("song", "sounds/song.wav")`, and `sounds/CREDITS.txt` says whose it is (`MORE.md`). As a voice it goes round between two moments (`.round(4.0, 36.0)`, seconds), begins further on (`.from(4.0)`) and
  plays higher and faster by `.rate(1.5)`.
- **A long one:** `kit.sound("song", "sounds/song.qoa").long()`. It stays in its file and is read while it plays, so a hundred of them take no more memory than one: music, a voice that reads aloud, a minute of rain. Its file is a WAV packed to a fifth
  (`pkg/host/sound_tool pack song.wav song.qoa` in the engine's folder). `.on(moment)` with a moment that is past is a broadcast that somebody comes to in its middle.
- **Layers:** `kit.made("NAME", [..])`, up to eight. A layer is a wave or noise: `.Sine`, `.Triangle`, `.Saw`, `.Square`, `.Pulse { width: 0.3 }`, `.White`, `.Pink`, or `.Drawn { turn: [..] }`, one turn of your own.
- **Samples:** `kit.flow("NAME")`, and in the door `kit.wave<State>(mut t, "NAME") { g, from => .. }`, your function that hands over 800 numbers from -1 to 1 for each tick. `from` counts the samples before, so
  `[kit.wave_at(from + i, 440.0) for i in 0..800u64]` is a tone that never slips. More or fewer than 800 are refused.

What a layer does, each word once:

| | |
|---|---|
| `.hz(220.0)` `.loud(0.5)` | how high, how loud |
| `.by("KNOB")` | the number said just before it is so many times as much as a voice turns that knob. `.hz(1.0).by("note")` is the knob's own number of turns |
| `.rises(0.01)` `.stays(0.1)` | seconds until it is at its loudest, and seconds that it stays there |
| `.dies(0.8)` | falls to nothing and is over: struck, plucked. `.falls(0.4, 0.2)` falls to a part and stays |
| `.goes(0.3)` | seconds it takes to go once nobody says the voice any more |
| `.after(0.05)` | silent so long first |
| `.slides(0.3, 0.07)` | so many times as high after so many seconds: a drum falls, a drop rises |
| `.sways(5.0, 30.0)` | up and down so many times a second, by so many hundredths of a half tone |
| `.low(800.0, 0.7)` `.high` `.band` | a filter: where, and how sharp. 0.7 is flat, 8 whistles |
| `.bent_by(2, 1.5)` | layer 2, counted from 0 and further down, bends its wave: 0.5 is warmer, 1.5 a bell, 6 a clang |
| `.beaten_by(2)` `.mute()` | as loud as layer 2 is high at each moment: noise in puffs. `.mute()` is a layer that is only used so |

## Voices

`kit.voice("SOUND", number)`, and then only what is not as it was made:

| | |
|---|---|
| `.at(place)` `.moving(speed)` | where, and how fast it goes: higher as it comes, lower as it leaves. With no place it is in the head, `.side(-1.0)` left to `1.0` right |
| `.carries(2.0, 60.0)` | at its loudest within so many metres, and gone at so many |
| `.behind_walls(0.3)` | how much is left of it behind something. Not said, nothing muffles it |
| `.echo(0.5)` | how much of it a room gives back. There is a room only where the level has `halls:` or `open:`, or the mix a `.room(..)` |
| `.loud(0.5)` `.rate(1.2)` `.turn("KNOB", 0.8)` | how loud, how high and fast, a knob of its layers |
| `.bright(900.0)` `.filter(.Band, 1200.0, 2.0)` | a filter of its own |
| `.on(moment)` | begins at that moment, to the sample, if it is said a tick or more before. After a rewind it is where it would have been |
| `.once()` | plays to its own end, said for one tick or for many. The next one is another number |
| `.begins(0.5)` `.ends(1.0)` | comes up, and goes, in so many seconds |
| `.in_group("music")` `.weight(3.0)` | its group; and when more would sound than can, the lowest weight goes first, and of one weight the quietest |
| `.holds()` | when no tick comes for a quarter of a second, on a page whose tab is busy, a voice goes down and waits for the next. This one goes on: for music |

A number that is none (0 divided by 0) silences that one voice and `step` names it; the others go on. The whole can never pass -1 decibel, whatever you say.

## The mix

`kit.mixed([kit.group("music").loud(0.6).under("voices", 8.0).quick(0.05, 0.4), kit.group("voices")])`: while a voice sounds the music is 8 decibels down, in 0.05 seconds, and comes back in 0.4. A group can also have a filter
(`.filter(.Low, 500.0, 0.7)` is being under water), come back (`.repeats(0.3, 0.4, 0.3)`), be evened out (`.squashed(-20.0, 4.0)`) and be driven until it is rough (`.driven(12.0)`).
Of the whole: `.loud(0.8)`, `.room(kit.echo(2.0, 12.0, 0.8))` for seconds, metres and how much, `.head(1.0)` for headphones, `.most(32)` voices at once, and `.ears([kit.ear(place, ahead).moving(speed)])` for ears that are not on the player's
head; for two at one screen say two, and each voice is heard by the nearer. **What a player sets in your menu is a number of your state:** `.loud(g.set.music)`.

### A mix in which the music is heard, on a phone too

When everything can be heard, the music cannot. The numbers here are from one mix that a player heard, in a film of the game and then in the hand on a phone, and wanted kept: a fast game with eight motors, tyres, blows and a tune. Begin with them, and leave them when your game
is another one.

**Ask the right question.** "Is this effect heard over the music?" says nothing about the music: each of thirty effects passed, and the tune was clear of the rest in one beat of ten. Ask instead for how much of its time what must lead stands 3 dB and more over
*everything else together*. `listen` says it of each group: `it leads for 91 % of its time, 95 % on a small loudspeaker`. So give the tune a group of its own, apart from its chords and its drums.

| What | Against the tune, to the ear | How |
|---|---|---|
| **the tune** | 0; it led in 91 of 100 beats of one race and in 88 of another, in the middle by 11 dB | a group of its own, and nothing else that lasts where it sings |
| chords, bass | 20 dB under and more | another group, further down than one thinks: they are felt when they are gone |
| drums | 16 dB under | short, so they still cut through |
| what goes on for ever: motor, tyres, wind | 10 to 13 dB under | one bed for each thing, never two states of it at once; 7 dB down under what happens |
| what happens to the player | 7 dB under in the middle, 5 to 19 dB over the *motor* | it stands out of its bed and need not beat the tune; short, with a hard front |
| a call that comes once or twice in a game | as loud as the tune | the tune goes down under it by 3 dB, not by 10 |

- **Go down by little.** `.under("touches", 3.0)`. A tune that ducks by 8 dB at each blow is a tune with holes, and somebody hears it pump.
- **At most three things beside the music**: the bed, one state of it, and one thing that happens. When two happen within a tenth of a second, say the greater and leave the other out. The quickest way to a clear mix is a shorter list of sounds.
- **No noise that swells and falls** once or twice a second: that is somebody out of breath, whatever you meant by it. What is noise is over in a fifth of a second, or stands still.
- **Leave room above.** The whole lay between -24 and -20 `lufs`, its peaks at -1 dB. The blow that must be felt needs the 18 dB that the rest did not take.

**A phone's loudspeaker** gives next to nothing under about 500 turns a second. That is no loss for a tune in the middle, which leads there even more; it is one for all that is only low:

- **Give every low thing its overtones.** A sine at 55 is silence there. A `.Drawn` or `.Saw` wave of 55 has 110, 165, 220 and so on, and from those an ear makes the 55 that is missing. A motor, a bass and the body of a blow are made so.
- **Give every blow a front**: a few thousandths of a second of noise between 900 and 1900 turns, together with its low body. On a phone the front is the blow.
- **Do not turn the lows up** for the phone's sake: they only take the room from the rest, and nobody hears them.
- Look at both numbers. A group that leads for much less on a small loudspeaker was low and nothing else.

## A model of a motor

With DHAK, put `kit.motor("pump", model)` in the level's sounds.
Give it the text of a DHAK engine JSON file. The level checks dimensions
and cylinder connections when it loads. A single voice gives the whole sound.
For two separate microphones on a pump, give each voice its own number,
and give both outlets the same machine number.

```blood
kit.voice("pump", 1).outlet(5, .Left).turn("rpm", 1200.0).turn("gas", 0.8).at(tail)
kit.voice("pump", 2).outlet(5, .Intake).at(head)
```

The first voice of a machine in each list sets its controls and the distance
used for detail. Keep it in the list while muted. Each microphone still has
its own place, level and effects. Choose `.Mix`, `.Left`, `.Right`, `.Intake`,
`.Block`, `.Gearbox` or `.Turbo`. Use another machine number for a second pump.
Give `rpm` in revolutions per minute, `gas` and `load` from zero to one,
`speed` in metres per second and `gear` as a number. A value of one for
`cut` interrupts firing. Set `on` to zero to switch off the ignition.

## A motor, from its revolutions and its pull

`kit.Motor` (`DRIVES.md`) turns the wheels, and what turns them can be heard. This is a small one of one cylinder. Turn `fires` to how often it fires in a second, `load` to how hard it pulls, 0 to 1. For four strokes and more cylinders:
`turns / 60.0 * cylinders / 2.0`.

```blood motor
fn firing() -> Vec<f32> {
    // Pressure behind one firing: up at once, then it rings in the pipe and is over. Its mean is taken off.
    let out = [std.f32.exp(-6.0 * i.to_f32() / 128.0) * std.f32.sin(6.2831855 * 2.5 * i.to_f32() / 128.0 + 0.5) for i in 0..128u32]
    let sum: f32 = 0.0
    for x in out { sum += x }
    [x - sum / 128.0 for x in out]
}
fn puff() -> Vec<f32> { [std.f32.exp(-5.0 * i.to_f32() / 64.0) for i in 0..64u32] }
pub const MOTOR: kit.Sound = kit.made("motor", [
    kit.layer(.Drawn { turn: firing() }).hz(1.0).by("fires").loud(0.62).low(420.0, 0.9).by("open").sways(11.0, 9.0)
    // No two firings are alike: half as often, and lower.
    kit.layer(.Drawn { turn: firing() }).hz(0.5).by("fires").loud(0.30).low(300.0, 0.8).by("open").sways(7.0, 14.0)
    // What it breathes, in puffs, only while it pulls.
    kit.layer(.White).loud(0.34).by("load").band(1500.0, 0.8).beaten_by(3)
    kit.layer(.Drawn { turn: puff() }).hz(1.0).by("fires").mute()
    // The edge that it has when it is driven hard.
    kit.layer(.Saw).hz(1.0).by("fires").loud(0.05).by("load").high(1200.0, 0.7)
])
/// `turns` a minute of it, and how hard it pulls. Off the pedal the pipe is shut and it burbles; at full pull it is open.
fn motor(n: u64, at: kit.V3, speed: kit.V3, turns: f32, pulls: f32) -> kit.Voice {
    let v = kit.voice("motor", n).at(at).moving(speed).carries(2.5, 140.0)
    v.turn("fires", turns / 60.0).turn("load", pulls).turn("open", 0.8 + 4.2 * pulls * (0.35 + turns / 13500.0)).loud(0.42 + 0.58 * pulls)
}
```

`MOTOR` goes into the list `SOUNDS`, and `motor(..)` into `sounds`. Tyres that slide are a `.Triangle` near 700 turns that sways fast, with `.White` in a band; the wind is `.Pink` through a `.low` that opens with the speed.

## A receiver

`kit.station(name, kilohertz, place of its mast, metres)` and `kit.dialled(kit.Band {}, dial, STATIONS, comes)` are what a set makes of the stations in the air: which are heard on that place of the dial, how loud, how clear, the hiss between them
and the howl beside each. A diver's boat hears the harbour until a cape lies between; a night watchman turns past the police to a dance band; a walkie-talkie dies in the cellar. It makes no sound and keeps nothing: you say the voices.

```blood radio
const AIR: Vec<kit.Station> = [kit.station("watch", 640.0, kit.at(0.0, 30.0, 40.0), 60.0), kit.station("ship", 652.0, kit.at(-900.0, 20.0, 0.0), 400.0).by_night(0.3)]
/// What comes out of the set at `set`, with its dial there. `dark`: 0 by day, 1 by night, when far stations come down from the sky.
fn receiver(set: kit.V3, dial: f32, dark: f32) -> Vec<kit.Voice> needs { api.World } {
    // How strongly each comes in here: by distance, by what stands before its mast, by night.
    let comes = [s.arrives(set, kit.hill_over(s.at, set, 40.0), dark) for s in AIR]
    let on = kit.dialled(kit.Band {}, dial, AIR, comes)
    let out = [kit.voice("static", 0).at(set).loud(on.hiss)]
    for i in 0..AIR.len() {
        let c = on.stations[i]
        out.push(kit.voice(AIR[i].name, 0).at(set).loud(c.loud).bright(700.0 + 3500.0 * c.clear))
        if c.whistles > 0.004 { out.push(kit.voice("howl", i).at(set).turn("hz", c.whistle).loud(c.whistles * 0.4)) }
    }
    out
}
```

`hill_over` asks up to six rays: for many stations ask one a tick, and let what comes in glide.

## Time in music

`kit.tempo(120.0, 4)` is a value for your state: beats a minute, beats a bar, and its first beat is now. It is counted from the ticks, so it is right after a rewind and never slips from the picture.
`g.song.now()` is the beat it is with its part, `g.song.at(16.0)` the moment of one, `g.song.to_next(4.0)` how far it is to the next bar, `g.song.crosses(1.0)` true in the tick of each beat, `g.song.goes(140.0)` another speed from now on.

Music from layers is a loop over the sixteenths near now: say each a little before it comes, with `.on(g.song.at(beat))`, and it begins at its sample. `kit.note(60.0)` is a C, 12 more an octave up. In `mix`, `.beat(g.song)` tells `listen` your time: it
then says how far each voice was from its beat. This is what a tick of a drum and a bass looks like:

```blood tune
fn tune(song: kit.Tempo) -> Vec<kit.Voice> needs { api.World } {
    let (out, now): (Vec<kit.Voice>, f64) = ([], song.now())
    let first = std.f64.max((now - 1.0) * 4.0, 0.0).floor().to_u64()
    let i = first
    while i.to_f64() / 4.0 < now + 0.15 {
        let on = song.at(i.to_f64() / 4.0)
        if i % 4 == 0 { out.push(kit.voice("kick", i).on(on).once().in_group("drums").holds()) }
        if i % 4 == 2 { out.push(kit.voice("hat", i).on(on).once().in_group("drums").holds()) }
        // One that lasts is said for as long as it lasts.
        let plays = match i % 16 { 0 | 3 | 6 | 10 => true, _ => false }
        if plays && now < i.to_f64() / 4.0 + 0.4 { out.push(kit.voice("bass", i).on(on).turn("note", kit.note([33.0f32, 29.0, 36.0, 31.0][i / 16 % 4])).in_group("bass").holds()) }
        i += 1
    }
    out
}
```

```blood drums
    kit.made("kick", [kit.layer(.Sine).hz(150.0).slides(0.3, 0.07).dies(0.32).loud(0.9)])
    kit.made("hat", [kit.layer(.White).rises(0.001).dies(0.05).loud(0.2).high(7800.0, 0.8)])
    kit.made("bass", [kit.layer(.Saw).hz(1.0).by("note").falls(0.6, 0.12).loud(0.35).low(420.0, 2.0).goes(0.03)])
```

**A tempo can move.** `g.song = g.song.eases(148.0, 8.0)`, said once, is there in eight seconds, evenly; `goes` is there at once. Either way the beat it is stays the beat it is, and every moment you ask for reckons with it.

### Lines, sections, and what waits for its bar

The loop above is the plainest way, and all there is for a tune that a machine thinks up as it goes. For one that you write down there is less to say:

```blood lines
const BASS: kit.Score = kit.score("d2! - . d2 a2 . d2 . | c2! - . c2 g2 . c2 .", 0.5)
const BEAT: kit.Score = kit.score("x . x! . x x x! .", 0.5)

fn band(tune: kit.Tune, song: kit.Tempo) -> Vec<kit.Voice> needs { api.World } {
    let out: Vec<kit.Voice> = []
    for s in tune.sections(song) {
        for n in s.due(BASS) { out.push(n.voice("bass").in_group("bass")) }
        if s.what == 1 { for n in s.due(BEAT) { out.push(n.voice("hat").in_group("drums")) } }
    }
    out
}
```

**A line is text**: what stands between two spaces is a step of so many beats, here half a one. `d2` is a note, `f#4` and `bb3` too, `d3+f3+a3` three at once, `x` a hit, `-` lets the note before it go on, `.` is nothing, `!` is louder and `?` softer, and `|` is only there to be
read. A word that is none is refused by its name. Lines go round by themselves, each at its own length; `.then` puts one behind another, `.short(0.5)` makes its notes short. Make them in a `const`: then they are read once.

**What changes waits for its bar.** `g.tune = g.tune.goes_to(1, g.song, 4.0)` may be asked at any moment and in every tick: section 1 begins with the next bar of four, its lines from their beginning, and the one before ends there. 16.0 waits for the next four
bars, 0.0 for nothing. Until then you may ask for another, or take it back by asking for the one that plays. `g.tune.waits(g.song)` says how many beats it still is: time for a roll of the drum. The numbers are yours: name them.

**Fuller and emptier** is a second `kit.Tune` in your state whose number says how many play. Its lines should not begin again when one more joins, so count them from the song's beginning: `for s in g.full.sections(g.song) { for n in s.counts_from(0.0).due(BEAT) { .. } }`.
A section can be `.higher(2.0)`, `.swings(0.66)`, and `.hand(1)` is a second player of the same sound.

**Room for what must be heard**: a group goes down under as many as four others, each in its own way: `kit.group("music").under("voices", 6.0).quick(0.03, 0.5).under("blows", 8.0).quick(0.003, 0.1)`. While several sound it goes down by the most that one of them asks.

What it is not: there is no sheet to look at and no instrument ready made, and it never writes a note by itself.

## Tapped with the beat, and how late one hears

**What sounds is heard later than it was said**: a little by a wire, 150 thousandths of a second and more by headphones without one. `hand.late()` is what the machine says of itself, in seconds. No machine knows of the headphones, so
**let the player set the rest**. A press is then judged by when it was heard:

    let off = g.song.off(1.0, hand.ago("tap") ?? 0.5, hand.late() + g.delay)       // seconds from the nearest beat; below 0 is early

Draw what falls towards a line by `g.song.beat_at(kit.moment() - (hand.late() + g.delay).to_f64())`: then the picture waits for the ear.

How to let the player set it: play even clicks, let them tap along, and take the middle one of the last eight. Nothing else is asked of them. Six pieces, put into this yard under the key O. In `State` (`game.blood`):

```blood delay-state
    /// The player's own delay, in seconds; the small screen for it, its clicks, and what was tapped.
    delay: f32 = 0.0,
    sets: bool = false,
    clicks: kit.Tempo = kit.Tempo {},
    taps: Vec<f32> = [],
```

In `HANDS` (`feel.blood`) two more in `does`, and which keys they are:

```blood delay-does
kit.button("tap"), kit.button("delay"),
```

```blood delay-keys
            kit.by("tap", "J"), kit.by("delay", "O")
```

In `happens`, behind `g.say.begin()`:

```blood delay-tick
    let taps = kit.hand(HANDS, 0)
    if taps.pressed("delay") { g.sets = !g.sets; g.taps = []; g.clicks = kit.tempo(100.0, 4).begins_in(0.6) }
    if g.sets {
        if taps.pressed("tap") {
            g.taps.push(g.clicks.off(1.0, taps.ago("tap") ?? 0.5, taps.late()))
            if g.taps.len() > 8 { let _ = g.taps.remove(0) ?? 0.0 }
            if g.taps.len() >= 4 { let row = g.taps.clone(); row.sort_by { a, b => a.cmp(b) }; g.delay = std.f32.clamp(row[row.len() / 2], -0.2, 0.4) }
        }
        return
    }
```

In `sounds` (`sound.blood`), behind its first line, and `kit.made("tick", ..)` in the list:

```blood delay-sound
    if g.sets {
        let n = (g.clicks.now() + 0.12).floor()
        if n >= 0.0 { out.push(kit.voice("tick", n.to_u64()).on(g.clicks.at(n)).once()) }
        return out
    }
```

```blood delay-made
    kit.made("tick", [kit.layer(.Sine).hz(1400.0).dies(0.05).loud(0.6), kit.layer(.White).dies(0.01).loud(0.2).band(3000.0, 1.0)])
```

And what one sees (`words.blood`), just before the last line of `screen`: a sentence, the number, and a dot for each tap, where the middle is right on it:

```blood delay-screen
    if g.sets {
        out.marks.push(kit.on_screen("says", 0.5, 0.3, kit.words("Tap J with the clicks, as you hear them. O when it is steady.", LETTERS)))
        let row: Vec<kit.Part> = [kit.space(600.0, 50.0), kit.bar(1.0, 600.0, 3.0, PALE.thin(0.4), kit.CLEAR), kit.bar(1.0, 3.0, 40.0, AMBER, kit.CLEAR)]
        for t in g.taps { row.push(kit.disc(14.0, PALE.thin(0.7)).moved(std.f32.clamp(t * 1000.0, -300.0, 300.0), 0.0)) }
        out.marks.push(kit.on_screen("taps", 0.5, 0.48, kit.pile(row)))
        out.marks.push(kit.on_screen("delay", 0.5, 0.62, kit.words("${(g.delay * 1000.0).round().to_i64()} thousandths of a second", kit.Ink { size: 34.0, tone: AMBER, ..LETTERS })))
    }
```

A second of clicks before the first tap, slow enough to be counted, and the number in plain sight: a player who knows theirs wants to see it come out the same twice. Keep it with the other things a player sets.

## The engine's own noises, taken apart

`g.say.plays(.Thud, ..)`, `steps: 1.0` and `hum: 0.5` are there for a first evening. Each is a few layers, to be copied and made into something else:

```blood noises
pub const NOISES: Vec<kit.Sound> = [
    // A switch: a small hard thing in a box.
    kit.made("click", [kit.layer(.Sine).hz(1870.0).dies(0.06).loud(0.3), kit.layer(.Sine).hz(820.0).dies(0.10).loud(0.24), kit.layer(.Sine).hz(240.0).dies(0.14).loud(0.3), kit.layer(.White).rises(0.0005).dies(0.03).loud(0.4).band(2900.0, 0.5)])
    // Something heavy comes to rest.
    kit.made("thud", [kit.layer(.Sine).hz(54.0).dies(0.9).loud(0.5), kit.layer(.Sine).hz(91.0).dies(0.55).loud(0.3), kit.layer(.Sine).hz(163.0).dies(0.2).loud(0.16), kit.layer(.White).rises(0.002).dies(0.2).loud(0.5).band(270.0, 0.5)])
    // A small bell: its tones are no multiples of one another.
    kit.made("chime", [kit.layer(.Sine).hz(659.0).dies(5.0).loud(0.4), kit.layer(.Sine).hz(1318.6).dies(3.4).loud(0.22), kit.layer(.Sine).hz(1816.0).dies(2.9).loud(0.16), kit.layer(.Sine).hz(2794.0).dies(1.4).loud(0.08)])
    // Wood that gives: a tone that catches some thirty times a second, in a box that rings.
    kit.made("creak", [kit.layer(.Saw).hz(26.0).slides(1.8, 0.9).sways(3.3, 150.0).rises(0.3).dies(1.6).loud(1.6).band(420.0, 7.0), kit.layer(.Saw).hz(26.0).slides(1.8, 0.9).sways(3.3, 150.0).rises(0.3).dies(1.6).loud(1.4).band(1130.0, 9.0)])
    // Steam, or a match.
    kit.made("hiss", [kit.layer(.White).rises(0.03).dies(1.6).loud(0.4).band(4000.0, 0.4)])
    // An old lamp on the mains: twice fifty turns a second, and what comes above it.
    kit.made("hum", [kit.layer(.Sine).hz(100.0).loud(0.24).sways(0.7, 2.0), kit.layer(.Sine).hz(200.0).loud(0.13), kit.layer(.Sine).hz(300.0).loud(0.06), kit.layer(.Sine).hz(400.0).loud(0.04), kit.layer(.Sine).hz(600.0).loud(0.02), kit.layer(.Sine).hz(1200.0).loud(0.008)])
]
```

## Listen

`./duniya listen --ticks 600` opens no loudspeaker. `voices` has each voice in a line: from when to when, how loud where it was loudest, how high as it began and as it ended, how near it came, **what drowned it**, and how far from a beat it
began. `findings` is what is wrong: a click, a clipped top, one that nobody can hear, one that came late, one with no room. The picture has a lane for each voice. `--groups` writes each group alone as a file. `all` names a file with every number.

- A voice that is `drowned` is there for nobody. Move it to where nothing else is (`.band`, an octave), let the other go down under it, or leave it out.
- About 18 LUFS below nothing (`lufs: -18`) is loud, -30 is a quiet night. Leave room for what is loud once.
- What goes on for ever wears on whoever plays. Let it come and go.
- `rewind` and `listen` again: what has its moment (`.on`) has the same samples as the first time.

Times and how many: see what `step --help` says of the costs. A phone's app has no sound yet.
