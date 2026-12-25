# Cheapest of several strategies

Problem: Try several strategies on the whole input and take the one with the lowest cost.

Search words: heuristics, cost model

## Versions

- **A**: every strategy runs to the end, then the costs are compared
- **B** `croaring-022`: a run stops as soon as its cost is above the lowest one so far
- **C** `x264-013`: all run on the first eighth of the input; only those within a quarter of the best run on all of it. Not exact.
- **D** `x264-013` + `croaring-022`: the short trial, and the full runs stop above the lowest cost. Not exact.

## Go straight to

- size: about 200 steps for each run: **B** (`croaring-022`). Gain over A 1.08-1.83x, C 0.88-2.0x, D 0.84-1.21x. Slower than C in "200 uses, 8 registers, far apart, usual winner last" (compiled with AVX-512), D in "200 uses, 8 registers, far apart, usual winner last" (compiled with AVX-512).
- size: thousands of steps for each run: **C** (`x264-013`). Gain over A 2.1-3.1x, B 1.27-2.1x, D 0.96-1.01x.
  - If the result must be exact: **B** (`croaring-022`). Gain over A 1.11-2.4x.
- Anything else: **B** (`croaring-022`), the best over all measured cases without special needs. Gain over A 1.08-2.4x.

## Notes

- B needs a cost that only grows during a run.
- Put the strategy that wins most often first: the others then stop earlier.
- The trial is only as good as the start of the input stands for the rest.
- Not exactly the same result: within the choice: C and D may take a strategy that is not the cheapest.
