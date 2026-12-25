# Limit for inlined functions

Problem: Compile code that is made of many small functions in layers, so that few calls are left in the hot loops.

Search words: abstraction, monomorphization, code size, force inline

## Versions

- **A**: the highest level of the compiler (opt-level 3) with its own limit
- **B**: opt-level 2
- **C**: opt-level 3 with a much smaller limit for inlining
- **D**: opt-level 3 with a limit about 4 times as large
- **E**: opt-level 3 with a limit about 9 times as large
- **F** `sqlite-093`: the small functions of the hot path are marked inline(always)
- **G** `hashbrown-039`: the small functions are marked inline, which raises the limit for them

## Go straight to

- use: the speed of the program counts: **F** (`sqlite-093`). Gain over A 1.11-1.24x, B 1.11-1.25x, C 1.21-1.43x, D 1.09-1.15x, E 1.02-1.09x, G 1.00-1.08x.
- use: the size of the program counts (fewest KB): **B**. Gain over A 1.03-1.04x, C 1.03x, D 1.65-1.69x, E 2.1-2.2x, F 2.0-2.1x, G 1.51-1.53x.
- use: the time to compile counts (fewest s to compile): **B**. Gain over A 1.00-1.05x, C 1.02-1.08x, D 1.78-1.83x, E 2.4-2.5x, F 1.89-1.96x, G 1.55-1.62x.

## Notes

- A larger limit applies to the whole program, a mark only to its function. Measure again after a change of the compiler.
