# Positions of matching slots

Problem: List the positions of the used slots, or of the rows that pass a test.

## Versions

- **A**: a branch for each slot
- **B** `duckdb-095`: the position always written, the count grows by the test
- **C** `abseil-006`: a mask for each group of slots, a loop over its set bits, stop at the known count
- **D** `polars-116`: a word of 64 flags at a time, full words as a range
- **E** `croaring-034`: a table of positions for each byte of the mask
- **F** `croaring-066`: a compress instruction

## Go straight to

- with AVX-512: **F** (`croaring-066`). Faster than A 2.0-28x, B 1.25-2.7x, C 1.96-6.4x, D 2.0-6.3x, E 1.94-5.0x.
- without AVX-512: **B** (`duckdb-095`). Faster than A 1.57-13x, C 1.08-2.9x, D 1.1-2.9x, E 1.45-1.92x.
- without AVX-512, about 1% used: **C** (`abseil-006`). Faster than A 1.17-1.61x, B 0.82-1.1x, D 0.99-1.09x, E 1.49-2.1x. Slower in some cases than B (most in "4000000 slots, 1% used", all instructions).
