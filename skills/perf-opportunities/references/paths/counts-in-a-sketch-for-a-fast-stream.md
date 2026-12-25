# Counts in a sketch for a fast stream

Problem: Raise one cell in each of five rows of a counting sketch for every item of a stream.

Search words: count-min, heavy hitters, geometric, nitrosketch

## Versions

- **A**: five hashes for each item, one cell raised in each row
- **B** `tigerbeetle-028`: one hash for each item, from which the places in all five rows are made
- **C**: a random number for each cell decides whether it is raised. Not if the counts may not get less exact than the plain sketch makes them.
- **D**: one random number for each item, cut into five fields, one for each row. Not if the counts may not get less exact than the plain sketch makes them. Not if the chance is not 1/2, 1/4, 1/8 and so on.
- **E** `jemalloc-026`: the number of cells to skip is drawn from the geometric distribution, with a logarithm; a counter goes down with each item. Not if the counts may not get less exact than the plain sketch makes them.
- **F** `jemalloc-026`: the same number, but the loop jumps over the items of a batch to the next cell. Not if the counts may not get less exact than the plain sketch makes them. Not if the items come one at a time.
- **G** `jemalloc-026`: the same jump, the number comes from a table of 4,096 drawn ones. Not if the counts may not get less exact than the plain sketch makes them. Not if the items come one at a time.
- **H** `jemalloc-026`: the jump goes over whole items, and all five rows of the chosen item are raised. Not if the counts may not get less exact than the plain sketch makes them. Not if the items come one at a time.

## Go straight to

- size: sketch within the caches (80 KB); rate: one cell in 4 is raised: **G** (`jemalloc-026`). Gain over A 1.00-1.66x, B 1.33-1.49x, C 3.4x, D 1.90-1.97x, E 7.3x, F 6.4-6.9x, H 2.3-2.6x.
  - If the counts may not get less exact than the plain sketch makes them:
    - Compiled for plain x86-64: **B** (`tigerbeetle-028`). Gain over A 1.12x.
    - Compiled with AVX-512 allowed: **A**. Gain over B 1.33x.
- size: sketch within the caches (80 KB); rate: one cell in 64 is raised: **G** (`jemalloc-026`). Gain over A 14-24x, B 19-21x, C 16-17x, D 7.2-7.5x, E 7.9-8.3x, F 5.7-6.2x, H 2.5-2.6x.
  - If the counts may not get less exact than the plain sketch makes them:
    - Compiled for plain x86-64: **B** (`tigerbeetle-028`). Gain over A 1.13x.
    - Compiled with AVX-512 allowed: **A**. Gain over B 1.33x.
- size: sketch larger than the second cache (20 MB); rate: one cell in 4 is raised: **H** (`jemalloc-026`). Gain over A 1.69-2.3x, B 1.87-2.0x, C 2.2-2.4x, D 1.54-1.67x, E 3.0-3.2x, F 3.0-3.1x, G 1.33-1.64x.
  - If the counts may not get less exact than the plain sketch makes them:
    - Compiled for plain x86-64: **B** (`tigerbeetle-028`). Gain over A 1.24x.
    - Compiled with AVX-512 allowed: **A**. Gain over B 1.21x.
- size: sketch larger than the second cache (20 MB); rate: one cell in 64 is raised: **H** (`jemalloc-026`). Gain over A 8.8-12x, B 10x, C 4.2-4.8x, D 2.6-3.5x, E 2.1x, F 1.77-1.94x, G 1.27-1.33x.
  - If the counts may not get less exact than the plain sketch makes them:
    - Compiled for plain x86-64: **B** (`tigerbeetle-028`). Gain over A 1.18x.
    - Compiled with AVX-512 allowed: **A**. Gain over B 1.19x.
- Anything else: **A**, the best over all measured cases without special needs.

## Notes

- See the path `allocations-picked-for-a-profile` if single events are recorded instead of counted in a sketch.
- For the 50 most frequent of a million keys A and B were nearly exact. C to G were a little off with one cell in 4 and clearly more with one in 64; the error of H was clearly larger still. Rare keys are far less exact.
- The cells held signed counts, and the middle one of the five rows was the answer. If the sketch only adds (count-min) and a count must never be too low, C to H break that promise.
- In C to H a raised cell goes up by one divided by the chance (4 or 64).
- The table of G has a largest entry, so very long gaps never occur.
- Not exactly the same result: within the error of the sketch; C to H raise only some cells by a larger step, which adds an error of its own.
