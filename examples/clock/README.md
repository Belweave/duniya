# Clock

A tower clock from behind its own face: 72 wheels that mesh, a pendulum, three hands, a hammer at a bell, two weights. It goes as long as it is wound, a tooth at each swing. In this folder: `duniya play`. Hold Space and wind it; A and D walk
round it. Left alone for four minutes it runs down and stands still, and that is no harm.

**What it is here for: many moving parts in few calls.** The model has 300 parts, of which 80 go their own way in every tick. The level's line names them (`.parts(..)`), `moves` in `clock.blood` says how each is turned, and the engine
draws all of them as one bunch (`pkg/gfx/README.md`, "Many moving parts, few calls"). The game does nothing for that.

The model is made by rule: `blood build --release props.maker.main -o made && ./made DIR` writes it (`pkg/props/src/made_machines.blood`).
