# Work limit for every step

Problem: Look for the next wanted item from each place of a list, and stop when a limit for all steps together is used up.

Search words: bounds check, countdown, regex, step budget, check once

## Versions

- **A**: the limit is a field in memory that is lowered and tested at every step
- **B** `hashbrown-032`: the limit is read into a register, counted down there, and written back at the end
- **C** `ares-114`: the search runs without a test; at its end the number of steps is taken off the limit. Not if no step may be done after the limit is used up.
- **D** `ares-114`: the same, and a search that ends at its first step returns without touching the limit. Not if no step may be done after the limit is used up.
- **E** `sqlite-092`: the first step is done at the place of the call; only for the rest the function with the limit in memory is called
- **F** `sqlite-092` + `ares-114`: the first step is done at the place of the call; the function for the rest takes its steps off the limit at its end. Not if no step may be done after the limit is used up.
- **G** `ares-114`: the whole search is done at the place of the call and its steps are taken off at the end. Not if no step may be done after the limit is used up.

## Go straight to

- hits: nearly every item is wanted: **E** (`sqlite-092`). Gain over A 3.8-3.9x, B 3.9x, C 3.8-3.9x, D 3.3x, F 0.99-1.01x, G 1.66-1.79x.
- hits: 1 item in 2 to 1 in 10 is wanted: **G** (`ares-114`). Gain over A 1.45-1.70x, B 1.45-1.70x, C 1.08-1.43x, D 1.06-1.34x, E 1.09-1.59x, F 0.98-1.15x.
  - If no step may be done after the limit is used up: **E** (`sqlite-092`). Gain over A 1.07-1.34x, B 1.06-1.36x.
- Anything else: **E** (`sqlite-092`), the best over all measured cases without special needs. Gain over A 1.07-3.9x.

## Notes

- See the path `tree-of-links-from-untrusted-data` if the limit protects a walk through hostile data.
- C, D, F and G can do one search more than the limit allows, up to the end of the list. That is safe only if the length of a list is bounded.
