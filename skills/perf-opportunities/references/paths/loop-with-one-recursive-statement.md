# Loop with one recursive statement

Problem: Process a block of samples with a statement that needs its last result and with work that does not.

Search words: loop fission, recurrence

## Versions

- **A**: one loop; the state is written back to its object at each sample
- **B** `kfr-022`: one loop; the state is held in local variables until the block ends
- **C**: pieces of 32 samples, still one loop
- **D**: pieces of 32 samples, two loops: the work in front of the recursive statement has a loop of its own
- **E** `opus-095`: pieces of 32 samples, three loops: work in front, recursive statement, work behind
- **F** `duckdb-114`: three loops over the whole block, with lists as long as the block between them

## Go straight to

- size: blocks of a single sample: **A**. Gain over B 0.93-1.01x, C 1.12-1.20x, D 1.70-2.2x, E 1.54-2.5x, F 1.25-1.96x.
- size: blocks of 16 samples or more; use: a few additions and products beside the recursion: **F** (`duckdb-114`). Gain over A 2.1-2.5x, B 0.88-1.07x, C 0.88-1.07x, D 0.85-1.42x, E 0.85-1.54x. Slower than B in "light work, blocks of 64" (compiled with AVX-512), C in "light work, blocks of 64" (compiled with AVX-512), D in "light work, blocks of 64" (compiled with AVX-512), E in "light work, blocks of 64" (compiled with AVX-512).
- size: blocks of 16 samples or more; use: a short polynomial beside the recursion: **E** (`opus-095`). Gain over A 2.3-2.6x, B 1.09-1.15x, C 1.11-1.16x, D 1.04-1.09x, F 0.98-1.23x.
- size: blocks of 16 samples or more; use: divisions, roots or long formulas beside the recursion: **E** (`opus-095`). Gain over A 2.6-3.5x, B 2.5-3.5x, C 2.5-3.5x, D 1.51-2.1x, F 0.82-1.59x. Slower than F in "heavy work, blocks of 77" (compiled with AVX-512).
- Anything else: **E** (`opus-095`), the best over all measured cases without special needs. Gain over A 0.40-3.5x. Slower than A in "light work, blocks of 1" (compiled for plain x86-64).
