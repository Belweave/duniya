# My own song in the background

Asked as: my own song, music, background music, play a song, mp3, ogg, wav, soundtrack, loop music, play a sound file

A WAV file in `sounds/`, one line in the level, and it goes round for ever, everywhere as loud. A line of the game turns it down.

```blood
// level.blood, into `kit.Level`:
        sounds: [kit.sound("song", "sounds/song.wav").everywhere().loud(0.6)]

// game.blood, into `State`:
    /// How far the music is up, 0 to 1.
    music: f32 = 0.0,

// game.blood, at the end of `happens`:
    // It comes up in four seconds, and goes down in one before the open gate.
    kit.fade(mut g.music, !g.opened, 4.0, 1.0)
    g.say.loud(LEVEL, "song", 0.15 + 0.85 * g.music)
```

```sh
./duniya swap
./duniya step 300
./duniya listen --ticks 300   # says song
```

**You need not hear it to know:** `listen` says how loud it is, whether it clicks at its seam and what drowned it, and draws it.

**MP3 and OGG are not read.** `ffmpeg -i song.mp3 -ar 48000 sounds/song.wav` makes a WAV. A minute of it is 11 MB: a long one is packed to a fifth and read while it plays, `kit.sound("song", "sounds/song.qoa").long()`, by
`pkg/host/sound_tool pack song.wav song.qoa` in the engine's folder.

**To change:** once and at a place: `g.say.plays_own(LEVEL, "bell", kit.at(0.0, 3.0, 6.0), 1.0)`, with `kit.sound("bell", "sounds/bell.wav")`. From a thing: `.on("gate")`. Another song from the next bar on, layers that come in, a tune with no file at all:
`SOUND.md` of the new game, and `kit.score("d3 f3 a3 .", 0.5)`.

**What can go wrong:** a gap at the seam is in the file: MP3 puts silence at both ends, so cut it. In a browser there is no sound before the first click. An app and a page want `sounds/CREDITS.txt`: whose song is it?
On Linux there is no loudspeaker for a game yet: `listen` writes what would be heard.
