# Registers given before the steps are ordered

Problem: A compiler gives registers to the values of straight code, and afterwards puts the steps into an order with few waits.

Search words: instruction scheduling, false dependency

## Versions

- **A**: a value gets the lowest free register
- **B** `mesa-063`: the search for a free register goes on behind the one that was given last, round and round
- **C** `haproxy-061`: a value gets the register that became free last

## Go straight to

- use: the time of the finished code counts (fewest cycles): **B** (`mesa-063`). Gain over A 1.32-1.94x, C 1.10-1.91x.
- use: the number of registers in use counts (fewest registers): **A**. Gain over B 1.80-32x, C 1.00x.
- use: the time of the compiler counts: **A**. Gain over B 0.96-1.54x, C 1.12-1.69x.

## Notes

- Only the time to give out the registers was timed. The cycles come from a model: one step begins in each cycle, a load takes 12, a multiplication 4.
- Two values in one register keep their steps in place; B gives the later ordering more freedom because a register is used again later.
- A processor that renames registers by itself gains little from B. If steps are ordered before registers are given out, B is not needed.
- B breaks the free registers into pieces: values that need several neighbours may find no room.
- Not exactly the same result: within the choice of registers: the code computes the same, but with other registers and in another order of the steps.
