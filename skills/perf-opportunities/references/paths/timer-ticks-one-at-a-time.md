# Timer ticks one at a time

Problem: Advance a timer by several ticks, where switches tell what each tick has to do.

Search words: compile time, specialization, emulation, loop unswitching

## Versions

- **A**: a call for each tick; the switches are tested in each one
- **B**: one call; the number of ticks is an argument, and the loop is inside. Not if something looks at the timer or changes its switches between two ticks of a group.
- **C** `ares-094`: one call; number and switches are built in, and the switches are tested once outside. Not if the number of ticks is not a constant at the place of the call. Not if something looks at the timer or changes its switches between two ticks of a group.

## Go straight to

- size: 8 ticks at a time: **C** (`ares-094`). Gain over A 3.3-4.5x, B 1.15-1.54x.
  - If the number of ticks is not a constant at the place of the call: **B**. Gain over A 2.2-3.9x.
    - If something looks at the timer or changes its switches between two ticks of a group: **A**.

## Notes

- See the path `mode-known-by-the-caller` if there is one test and no loop.
- See the path `parts-that-are-stepped-until-they-catch-up` if the number of steps is known only when the part is asked.
