# Day that turns into night

Asked as: day and night, day night cycle, time of day, sunset, sunrise, night falls, dawn, change the lighting, dark

![the yard at noon and at half past ten in the evening](pictures/day-and-night.webp)

The look is numbers: a sun, how high it stands, the sky, how dark the shadows are. A **change** is another such set of numbers, and the game says in every tick how far it has come over: 0 is day, 1 is night.

```blood
// light.blood, into `changes`:
        kit.Change { name: "day", look: DAY }

// light.blood, above `LIGHT`:
/// Noon over the yard. The yard's own NIGHT is what is there when the change is at 0.
const DAY: kit.Look = kit.Look {
    sun: kit.rgb(2.8, 2.5, 2.0), sun_high: 52.0, sun_way: 150.0, sun_seen: 4.0
    above: kit.rgb(0.40, 0.50, 0.66), below: kit.rgb(0.20, 0.18, 0.15), sky: kit.rgb(0.40, 0.56, 0.80)
    lamps: 0.0, rain: 0.0, air: 0.004, mist: 0.0, exposure: 0.75
    ..NIGHT
}

// light.blood, into the look:
    // The moon, where the sun is by day: from one to the other it goes along the sky.
    sun: kit.rgb(0.05, 0.07, 0.12)
    sun_high: 8.0
    sun_way: 250.0

// game.blood, into `State`:
    /// What hour it is, 0 to 24. The game begins at three in the afternoon.
    hour: f32 = 15.0,

// game.blood, at the end of `happens`:
    // A day in eight minutes: 24 hours in 480 seconds of 60 ticks.
    g.hour = (g.hour + 24.0 / (480.0 * 60.0)) % 24.0
    g.say.dims(LIGHT, "day", daylight(g.hour))

// day.blood, a new file:
namespace game

/// 0 at night, 1 by day, and an hour and a half between at dawn and at dusk.
fn daylight(hour: f32) -> f32 { kit.eased(std.f32.clamp((hour - 5.5) / 1.5, 0.0, 1.0) * std.f32.clamp((20.5 - hour) / 1.5, 0.0, 1.0)) }
```

```sh
./duniya swap
./duniya step 1
./duniya look
./duniya step 6000
./duniya game-state hour --least 19.9 --most 20.1
./duniya look
```

**To change:** a dusk that is red wants a third look, `kit.Change { name: "dusk", .. }`, said for the hour around it. A sky painted by a function or a file, that lights the place, and clouds that live: `duniya guide a sky`. The hour can be asked anywhere: people who go home at eight are an `if g.hour > 20.0`.
**A change that comes by itself,** once: `kit.Change { look: .., from: 300.0, over: 120.0 }`, five minutes from the start and over two.

**What can go wrong:** the light decides nothing. Whether a guard sees somebody in the dark is a rule of yours: `kit.lamp_shines_at(..)`, `duniya guide asking the world`. A whole day in one minute shows the shadows creep: that is right, and looks wrong.
