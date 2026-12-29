# What was copied

From [bones-games-engine](https://github.com/spacemandev-git/bones-games-engine), commit `f7b737521dd5558f94588f183bf20d7a9a57db25` of 28 December 2026, MIT, copyright (c) 2026 spacemandev: the reckoning of
`engine/vehicle`. Its notice is [LICENSE-BONES](LICENSE-BONES) in full.

| Here | From there | What became of it |
|---|---|---|
| `src/drives.blood` | `tyre.blood`, `car.blood`, `tank.blood`, `hover.blood`, `body.blood` | The tyre (Pacejka's curve, the bent tread, the load), the spring, the drive from motor to wheel, a tie of two shafts, anti-lock, the belt, the small steps |
| `src/floats.blood` | `boat.blood`, `foil.blood` | A hull in columns, the drag of its own waves, fins, a screw, a sail |
| `src/flies.blood` | `plane.blood`, `copter.blood` | A wing in panels, what a rotor lifts, how it is held, who flies it |
| `src/course.blood` | `driver.blood` | The smooth line, a driver's line, its pace, who drives along it |

**What was changed.** One object that is a car, a boat or a plane was taken apart into parts that a game puts together, and what is set in an object's description is a value of the game's. Ahead is +z and +x lies at the
left, as everywhere here. Angles are degrees. Every sine, root and arctangent is `core.maths`'s, and no power, exponent or cube root of `std` decides anything. The body is the engine's own, pushed by a force through the
whole tick. A wheel feels for the ground with a ball and not a ray; its stop takes a blow and gives little of it back; a tread can keep its hold in a slide. A driver's line knows how much road is left on either
side; nobody gets on by cutting across; who flies stops pulling before the wing lets go.

**Left there:** the arcade kart (its drift is a rule and not a tyre), the motorcycle, stability control, what draws, marks and kits, the presets.
