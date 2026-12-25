# Parts that are stepped until they catch up

Problem: A main loop brings several parts up to the present time; each has to do some steps, and is called through a pointer.

Search words: tick, function call, virtual call, scheduler

## Versions

- **A**: a call for each step, until the part has caught up
- **B** `ares-083`: one call; the loop over the steps is inside the part. Not if something looks at a part, or changes its switches, between two of its steps.
- **C** `ares-094` + `ares-083`: one call; the switches of the part are tested once, and each kind has a loop of its own. Not if something looks at a part, or changes its switches, between two of its steps.

## Go straight to

- size: the parts are asked after 1 to 4 ticks: **B** (`ares-083`). Gain over A 1.01-1.12x, C 0.93-0.95x.
  - If something looks at a part, or changes its switches, between two of its steps: **A**.
- size: the parts are asked after 64 ticks or more: **C** (`ares-094` + `ares-083`). Gain over A 3.0-5.0x, B 1.13-1.22x.
  - If something looks at a part, or changes its switches, between two of its steps: **A**.
- Anything else: **A**, the best over all measured cases without special needs.

## Notes

- See the path `timer-ticks-one-at-a-time` if the number of steps is a constant at the place of the call.
- See the path `mode-known-by-the-caller` if there is one test and no loop.
- After 1 to 4 ticks all three are close to each other: B and C pay only if a part often has many steps to make up.
- A step was a few operations. The longer a step takes, the less the call matters.
