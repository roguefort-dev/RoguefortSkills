# One record for each set bit

Problem: Write one record for each set bit of a word.

Search words: set bits, bit scan, trailing zeros, bitboard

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

- hits: up to 4 bits set: **G** (`croaring-066`). Gain over A 3.7-3.9x, B 22-25x, C 16-18x, D 2.6-4.4x, E 11-12x, F 8.4-8.7x, H 0.99-1.13x.
  - On a processor without AVX-512: **A** (`dolphin-173`). Gain over B 6.5x, C 4.2x, D 1.14x, E 3.0x, F 2.2x.
- hits: more than about 4 bits set: **G** (`croaring-066`). Gain over A 5.7-8.6x, B 29-84x, C 12-18x, D 2.3-4.5x, E 7.2-19x, F 3.5-15x, H 0.86-1.62x. Slower than H in "2 to 14 targets" (compiled with AVX-512).
  - On a processor without AVX-512: **D** (`croaring-034`). Gain over A 1.53-2.3x, B 8.6-17x, C 2.8-3.6x, E 1.67-4.2x, F 1.26-4.2x.
- Anything else: **D** (`croaring-034`), the best over all measured cases without special needs. Gain over A 0.88-3.0x. Slower than A in "0 to 4 targets" (compiled for plain x86-64).

## Notes

- See the path `changed-places-of-a-small-board` if two arrays are compared.
- See the path `positions-of-matching-slots` if the positions come from a long table and not from single words.
- See the path `present-values-appended-to-an-output` if the values at the set bits are copied, for a whole column.
- See the path `positions-of-true-bytes` if the flags are bytes and only their positions are wanted.
- See the path `starts-of-words-in-a-text` if the masks still have to be made from the text.
- C to G write past the count: leave room for 64 records in C, 8 in D, E and F, a whole vector in G.
- G and H need VBMI2, which the first processors with AVX-512 lack.
