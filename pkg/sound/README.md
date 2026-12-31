# sound

A mixer that is a plain function from what plays to samples, and a judge that says what is wrong with a sound to one who cannot hear it.
It opens no device and no file, reads no clock and is granted nothing (`caps: []`).
The [grey room](../walk/README.md#what-is-heard) is the first to use it. The device is `Speakers` in [`pkg/host/src/sound.blood`](../host/src/sound.blood), with an example at its head.
Most of it is a port: [COPIED.md](COPIED.md) says of what, and what was changed.

**Nobody has listened to it.** What is proved is proved by numbers.

```sh
blood test pkg/sound                    # makes no sound
python3 pkg/sound/tools/plant.py        # plants 62 faults here and in the way to the device, each of which a test must catch
pkg/sound/tools/listen.sh FILE.wav      # what is wrong with it, and a picture of it in pkg/sound/out
pkg/sound/tools/listen.sh --scene FILE.wav      # footsteps round you in a stone room, half of them behind a wall that opens
tools/quiet.sh run python3 pkg/sound/tools/time.py      # how long a block takes with 64 placed voices
DUNIYA_OPEN_SOUND=1 blood test pkg/host -k DUNIYA_OPEN_SOUND    # opens the Mac's real output and plays zeros
```

```blood
let m = sound.Mixer.new()                                        // asks for all the memory a block needs
let step = m.add(sound.wav_decode("step", bytes)?)               // once, at load
let v = m.play(step, sound.Play { place: .Some(sound.Place { pos }) })
m.move_to(v, pos, velocity)                                      // once a tick or a frame
m.listener = sound.Listener { pos: ears, forward }
m.occlude { from, to => if wall_between(from, to) { 0.8 } else { 0.0 } }
m.render(mut out)                                                // left and right by turns, 48 kHz, as many as `out` holds
let report = sound.analyse(m.record("ten seconds", 10.0))        // and its text(), and its problems()
```

| Name | What it is |
|---|---|
| `Clip` | Recorded sound: one channel or two, a rate, loop points, and where it came from. `looped(fade)` makes a seamless loop of it, `fade`, `scale`, `resampled`, `to_mono`. |
| `wav_decode`, `wav_encode` | WAV in (8 to 32 bits, float, A-law, mu-law, two kinds of ADPCM, any number of channels) and out (16, 24, float). A broken file is refused in words. |
| `qoa_encode`, `decode`, `unpacking` | A clip packed to a fifth of a 16-bit WAV, for a game's page, and back. `decode` reads either kind, by its first four bytes. `unpacking` and `step(frames)` read one while a game plays on: a piece asks for no memory. |
| `reel`, `Mixer.add_long`, `wants`, `brings` | A long sound: it stays packed in its file (QOA) and is read in parts of 5,120 samples while it plays. The mixer says which part it wants next, whoever has the file brings it. The store of read parts is as large as what is heard at once needs; a voice nobody hears wants nothing. |
| `Mixer.add`, `play`, `play_at` | A clip kept, and a voice of it. `Play` says bus, gain, pitch, pan, priority, loop, the exact sample to start on (`at`), where in the sound (`from`), fade and place. |
| `Voice` | A slot and the how-manieth voice in it. After its sound has ended every call with it does nothing. `stop`, `pause`, `set_gain`, `set_pitch`, `set_pan`, `move_to`, `set_place`, `playing`, `level`. |
| `Place`, `Listener` | Where a sound is, how it spreads (a point, a ball, a box, a line, a cone) and dies away; where the ears are and how wide the head. `Mixer.others` are more of them at the same loudspeakers: each sound is heard by the nearest. |
| `occlude`, `muffle` | How much stands between the ears and a voice, 0 to 1: asked of a ray function, or told by a world that worked it out on its tick. |
| `Room`, `ReverbZone`, `Surface` | A room by its size and what it is made of. The two that matter most to the ears ring, and blend. |
| `MASTER MUSIC EFFECTS SPEECH AMBIENCE`, `bus` | Buses with a fader, `mute`, `solo`, `send`, `duck` and effects (`add_fx`: equaliser, compressor, limiter, reverb, delay, chorus, distortion). Speech lowers music by 8 dB and ambience by 5. Buses that feed each other in a circle are refused. |
| `render`, `record`, `now` | Samples; the same as a clip; and the clock, in samples. |
| `counts`, `meter`, `text` | What the mixer is doing, for a reader without ears. |
| `analyse` | A `Report`: loudness (ITU-R BS.1770-4), peak and true peak, bands, pitch, onsets, clicks, clipping, silences, stereo. `problems()` says the faults in words, `text()` everything. |
| `spectrogram`, `sheet` | A `Picture` of a sound, or of many: the wave, and below it which pitches when. |

## What holds

- A sound starts on its exact sample.
- What comes out is the same to the bit however the time is cut into calls. So a tape renders to the same sound every time.
- It is the same to the bit on an M3 and on an Intel under Linux, in both kinds of build (`bits_tests.blood`: each curve that it takes from `std` by itself, and a
  mix with every effect). In a browser it is held to what an ear can tell, and nothing in the world may depend on it anywhere.
- Nothing that leaves is above -1 dB, whatever plays and whatever the faders say.
- Beginning inside a sound, stopping, pausing, jumping away and giving way make no click. Each is tried alone, where the wave is high.
- A block asks for no memory, also when a voice starts, one is stolen or rooms change. Adding a clip, a bus, an effect or a zone does.
- Where nothing plays, every sample is exactly 0.
- A block with 64 placed voices, all moving in a stone room, takes 99 us at the median of five rounds, 101 in the slowest, on a MacBook Air M3 when it
  was quiet: under 4 percent of the 2,667 us it lasts, on one core. Rays to walls are not in it, and no single block was timed.
- 512 voices can play and 64 are mixed. The rest keep their time and come back.

## Weak

- The head is modelled, not measured: one shape for everybody, and only its size changes.
- One line to each sound: a sound behind a wall is muffled and does not come through the door beside it.
- True peak is found with a curve through four samples, not with the filter of the standard. On the scene it says -2.0 dB where `ffmpeg` finds -1.4;
  the loudness is the same, -23.8 LUFS. So the -1 dB of the limiter is of the samples, and between them the wave can go a little higher.
- A room that is changed while it rings (`outside`, or a zone's `room`) glides to its new size and bends the pitch of what rings. Going from one
  zone to another does not.
- The order in which the ring's counter and its samples are written is held by reading the code. No test can see it wrong.
- A clip that was added stays until the mixer goes, whole in memory: 23 MB a minute in stereo. What is longer than some seconds is better a long sound (`add_long`).
- A page loads the file of a long sound whole and keeps it packed: only what is unpacked is small there.
- The spectrogram and the numbers do not say whether a sound is good, or the right one.
