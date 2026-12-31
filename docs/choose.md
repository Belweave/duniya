# Is this the right engine for you?

Asked as: which engine, is this the right engine, should I use duniya, limits, what is missing, what does it not have, compare engines, consoles, platforms, supported platforms

Read this before you begin, so that you do not lose a week. It says what is, at the end of December 2026. [status.md](status.md) has each thing with the command that shows it.

## Not this one, if

| You need | Because | Rather |
|---|---|---|
| **Windows, or a program for Linux** | an app is made for Macs with Apple silicon only. Everybody else gets a page in a browser with WebGPU | Godot, Unity, Unreal |
| **a console, Steam, an app store** | none of it is there: no build, no achievements, no signing | Unity, Unreal; Godot by way of partners |
| **a game on phones now** | an iPhone app ran on Apple's simulator only, silent; Android has none; a page has been tried with made-up fingers and in no hand | Unity, Godot |
| **people who play together over the net** | there is no line between two machines yet. Several on one sofa: yes | any of them |
| **a flat game** of sprites and tiles | there are none. A game of solid things seen from the side: [yes](how/side-view.md) | Godot, GameMaker, Phaser |
| **progress that is kept** overnight | a finished game writes nothing down yet. There is [a code to write down](how/saving.md) | any of them |
| **an editor to click in** | there is none. All is text and commands | Unity, Godot, Unreal |
| **a store of things to buy** | none. Models come as `.glb` and `.fbx` from anywhere, one line each | Unity, Unreal |
| **the picture of a large film** | no light that bounces, no faces that move, no hair, no cloth that is simulated | Unreal |
| **a hero of your own modelling** | whoever is played is the engine's figure in clothes of yours, or no person at all | any of them |
| **something finished by many before you** | early pre-alpha. A handful of small games, and words may still change | any of them |
| to be sure of **help at night** | few people know it. There are the pages, and `duniya guide` | Unity, Godot |

## This one, if

- you make something **of three dimensions, small and your own**, for people with a Mac or a browser of the last two years;
- you **work with a coding agent**, or like to work in text: everything is a file or a command, every answer says what it did and what nobody checked, and a picture comes with a report that a program can read;
- it matters that **the same hands give the same game**: a race against your own ghost, a puzzle that is judged, a fault that must be found again, a test of a whole play;
- you want to **change rules while the world goes on**, and go back a minute to try it otherwise;
- you want **all of it open, in one language**, to read and to change, MIT, with nothing to pay and nobody to ask.

## Nobody knows yet

- How it runs on a phone in the hand.
- How it is with a real gamepad for an evening: most of it was driven by scripts.
- How large a game can get. One large one is being made at this moment.
- Safari and Firefox: pages were tried in Chrome.
- Whether you will like Blood. It is a new language. Take an hour with `blood guide` first.

## Find out in ten minutes

```sh
bin/duniya new ../try-it && cd ../try-it
./duniya load && ./duniya look       # open the picture
./duniya guide YOUR GAME'S HARDEST PART IN YOUR OWN WORDS
```

If the guide has nothing for your hardest part, and [status.md](status.md) says "What does not" to it, believe them, and take another engine this time. Coming from one? [What is what](from/README.md).
