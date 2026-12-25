# Values under one of two rules

Problem: Compute for each number of a list one of two formulas; a comparison decides which.

Search words: loop unswitching, blend

## Versions

- **A**: a branch for each number
- **B** `duckdb-095`: number by number: both sides are computed and joined by arithmetic with the comparison. Not if a side may trap, or does more than compute a number.
- **C** `duckdb-021`: first a list of the numbers for each side, then one loop with vectors for each list. Needs AVX2.
- **D** `duckdb-095`: vectors: both sides are computed for all lanes, a mask picks the result. Needs AVX2. Not if a side may trap, or does more than compute a number.
- **E** `duckdb-095` + `box2d-030`: the same, but if all lanes agree only that side is computed. Needs AVX2. Not if a side may trap, or does more than compute a number.
- **F** `kfr-019`: vectors: the mask picks the coefficients, and one formula is computed. Needs AVX2. Not if a side may trap, or does more than compute a number. Not if the two formulas differ in more than their constants.

## Go straight to

- use: both formulas take one step; hits: any: **D** (`duckdb-095`). Gain over A 10-41x, B 9.1-19x, C 1.92-35x, E 0.92-1.89x.
  - On a processor without AVX2: **A**. Gain over B 0.30-1.61x. Slower than B in "both cheap, 1 of 2 at random: ns per number" (compiled for plain x86-64).
- use: both formulas are long; hits: both sides about equally often, at random: **F** (`kfr-019`). Gain over A 8.6-9.2x, B 9.6-11x, C 3.3-3.7x, D 1.22-1.39x, E 1.24-1.41x.
  - On a processor without AVX2: **A**. Gain over B 1.23x.
- use: both formulas are long; hits: one side rare, or long runs of the same side: **E** (`duckdb-095` + `box2d-030`). Gain over A 7.6-8.6x, B 13-16x, C 1.07-4.7x, D 1.62-1.97x, F 1.29-1.41x.
  - On a processor without AVX2: **A**. Gain over B 1.82-1.87x.
- use: one formula takes one step, the other is long; hits: any: **E** (`duckdb-095` + `box2d-030`). Gain over A 4.3-12x, B 7.8-201x, C 1.24-7.6x, D 0.97-25x.
  - On a processor without AVX2: **A**. Gain over B 1.84-17x.
- Anything else: **A**, the best over all measured cases without special needs.

## Notes

- See the path `value-limited-in-a-loop` if the two sides are just two numbers.
- No version used a fused multiply-add, which would round in another way.
- A side that is not picked is computed all the same: division by zero or a root of a negative number must do no harm there.
- The versions with vectors were written with 8 lanes of AVX2. With 4 lanes they need less than that; this was not timed.
- Without AVX2, if both formulas take one step and both sides come about equally often at random, joining by arithmetic was clearly ahead of the branch.
