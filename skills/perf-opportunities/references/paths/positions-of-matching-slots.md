# Positions of matching slots

Problem: List the positions of the used slots, or of the rows that pass a test.

Search words: selection vector, set bits, movemask, compress store

## Versions

- **A**: a branch for each slot
- **B** `duckdb-095`: the position always written, the count grows by the test
- **C** `abseil-006`: a mask for each group of slots, a loop over its set bits, stop at the known count
- **D** `polars-116`: a word of 64 flags at a time, full words as a range
- **E** `croaring-034`: a table of positions for each byte of the mask
- **F** `croaring-066`: a compress instruction. Needs AVX-512.

## Go straight to

- hits: any: **F** (`croaring-066`). Gain over A 2.2-27x, B 1.30-2.6x, C 2.0-6.4x, D 2.1-6.4x, E 2.1-4.8x.
  - On a processor without AVX-512: **B** (`duckdb-095`). Gain over A 1.39-13x, C 0.94-2.9x, D 1.01-2.9x, E 1.73-1.94x.

## Notes

- See the path `one-record-for-each-set-bit` if the flags are already bits in a word.
- See the path `changed-places-of-a-small-board` if two arrays are compared.
- See the path `positions-of-true-bytes` if the flags already lie in an array of bytes of 0 and 1: there the test is done and only the list is made.
- B, E and F write past the count: leave room for one more position in B, for 8 in E, for a whole vector in F.
