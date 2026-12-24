# One record for each set bit

Problem: Write one record for each set bit of a word.

## Versions

- **A** `dolphin-173`: a loop over the set bits
- **B**: a test for each of the 64 places
- **C** `duckdb-095`: a record always written, the count grows by the bit
- **D** `croaring-034`: a table of positions for each byte
- **E** `croaring-034`: the same, empty bytes skipped
- **F** `polars-116`: full bytes handled as a range
- **G** `croaring-066`: a compress instruction on 16-bit lanes. Needs AVX-512.
- **H** `croaring-066`: a compress on bytes, only valid lanes stored. Needs AVX-512.

## Go straight to

- hits: up to 4 bits set: **G** (`croaring-066`). Gain over A 3.7x, B 23-25x, C 16-18x, D 2.6-4.4x, E 11-12x, F 8.5-8.7x, H 1.00-1.17x.
  - On a processor without AVX-512: **A** (`dolphin-173`). Gain over B 6.7x, C 4.3x, D 1.16x, E 3.1x, F 2.3x.
- hits: more than about 4 bits set: **G** (`croaring-066`). Gain over A 5.8-8.5x, B 31-88x, C 12-18x, D 2.6-5.2x, E 7.3-19x, F 3.6-17x, H 0.87-1.62x. Slower than H in "2 to 14 targets" (compiled with AVX-512).
  - On a processor without AVX-512: **D** (`croaring-034`). Gain over A 1.54-1.82x, B 6.1-17x, C 2.4-3.6x, E 1.58-4.3x, F 1.21-3.3x.
- Anything else: **D** (`croaring-034`), the best over all measured cases without special needs.

## Notes

- See the path `changed-places-of-a-small-board` if two arrays are compared.
- See the path `positions-of-matching-slots` if the positions come from a long table and not from single words.
- C to G write past the count: leave room for 64 records in C, 8 in D, E and F, a whole vector in G.
- G and H need VBMI2, which the first processors with AVX-512 lack.
