# Sum that is compared with a limit

Problem: Tell whether a sum of many terms is above a limit, where some terms are cheap and the others expensive.

Search words: pruning, bounding

## Versions

- **A**: the whole sum is made, then compared
- **B** `meshopt-042`: the cheap terms are added first; the answer is given at once if the largest possible rest cannot change it. Not if no proven bound for the expensive terms is known.
- **C** `meshopt-042` + `croaring-022` + `pebble-015` + `faiss-008`: the same, and the expensive part is made in eight steps with a test after each, using the bound of what is left. Not if no proven bound for the expensive terms is known.
- **D** `stockfish-021`: the cheap terms are added first; if their sum is not close to the limit, only the first 64 of the 512 products are added, else all. Not exact.
- **E** `meshopt-042` + `stockfish-021`: as B; for the questions that the cheap terms do not decide as D. Not exact. Not if no proven bound for the expensive terms is known.

## Go straight to

- hits: the cheap terms decide nearly all questions (95 of 100); size: 256 KB of rows:
  - Compiled for plain x86-64: **C** (`meshopt-042` + `croaring-022` + `pebble-015` + `faiss-008`). Gain over A 13x, B 1.49x, D 1.77x, E 0.97x.
    - If no proven bound for the expensive terms is known: **D** (`stockfish-021`). Gain over A 7.2x.
      - If the result must be exact: **A**.
  - Compiled with AVX-512 allowed: **D** (`stockfish-021`). Gain over A 7.6x, B 2.7x, C 2.2x, E 2.2x.
    - If the result must be exact: **C** (`meshopt-042` + `croaring-022` + `pebble-015` + `faiss-008`). Gain over A 3.5x, B 1.23x.
      - If no proven bound for the expensive terms is known: **A**.
- hits: the cheap terms decide half of the questions or fewer; size: 256 KB of rows: **D** (`stockfish-021`). Gain over A 6.2-6.8x, B 3.8-6.1x, C 1.96-7.0x, E 1.01-2.5x.
  - If the result must be exact: **C** (`meshopt-042` + `croaring-022` + `pebble-015` + `faiss-008`). Gain over A 0.88-3.4x, B 0.87-1.94x. Slower than A in "clear in 5%, rows in 256 KB" (compiled with AVX-512), B in "clear in 5%, rows in 256 KB" (compiled with AVX-512).
    - If no proven bound for the expensive terms is known: **A**.
- hits: the cheap terms decide half of the questions or more; size: 64 MB of rows: **E** (`meshopt-042` + `stockfish-021`). Gain over A 4.8-19x, B 1.48-3.9x, C 1.09-2.9x, D 1.37-6.5x.
  - If the result must be exact: **C** (`meshopt-042` + `croaring-022` + `pebble-015` + `faiss-008`). Gain over A 2.3-18x, B 1.07-1.58x.
    - If no proven bound for the expensive terms is known: **A**.
- hits: the cheap terms decide few questions (5 of 100); size: 64 MB of rows: **D** (`stockfish-021`). Gain over A 2.8-4.8x, B 2.7-4.3x, C 1.65-3.3x, E 0.95-1.00x.
  - If the result must be exact: **C** (`meshopt-042` + `croaring-022` + `pebble-015` + `faiss-008`). Gain over A 1.44-1.71x, B 1.31-1.63x.
    - If no proven bound for the expensive terms is known: **A**.
- Anything else: **A**, the best over all measured cases without special needs.

## Notes

- See the path `best-of-a-list-by-a-costly-score` if the best of several is wanted.
- See the path `error-sum-with-a-limit` if the limit is the best sum so far.
- With rows in the cache, the build with AVX-512 and few questions decided early, the tests cost C more than they saved.
- The bound must hold for every input. With floats leave room for the rounding, or an answer close to the limit can be wrong.
- NaN in a term makes each comparison false: test for it before if it can occur.
- How often D and E are wrong depends on how well the short sum foretells the whole one. Count it on your own inputs before you use it.
- Not exactly the same result: within wrong answers: A to C are exact; D and E gave 0.02 to 0.47 wrong ones in 100.
