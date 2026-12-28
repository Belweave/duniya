# {{NAME}}

A small game made with [Duniya](https://github.com/Belweave/duniya): a yard at night, a gate, and a light behind it.

```sh
./duniya play      # opens a window. W A S D and the mouse, E at the gate, Escape for the menu
./duniya app       # makes out/{{NAME}}.app, which needs nothing else (on a Mac)
```

The files to change are in `game/src/`, and [AGENTS.md](AGENTS.md) says how, for a person as well as for an agent.

`./duniya` calls the engine where it lies on this machine. In a copy of this folder on another one, run the engine's own `bin/duniya` from here.
