# One record for each set bit

Problem: Write one record for each set bit of a word.

## Versions

- **A** `dolphin-173`: a loop over the set bits
- **B**: a test for each of the 64 places
- **C** `duckdb-095`: a record always written, the count grows by the bit
- **D** `croaring-034`: a table of positions for each byte
- **E** `croaring-034`: the same, empty bytes skipped
- **F** `polars-116`: full bytes handled as a range
- **G** `croaring-066`: a compress instruction on 16-bit lanes
- **H** `croaring-066`: a compress on bytes, only valid lanes stored

## Go straight to

- with AVX-512: **G** (`croaring-066`). Faster than A 3.7-8.5x, B 23-88x, C 12-18x, D 2.6-5.2x, E 7.3-19x, F 3.6-17x, H 0.87-1.62x. Slower in some cases than H (most in "2 to 14 targets", all instructions).
- without AVX-512, more than about 4 bits set: **D** (`croaring-034`). Faster than A 1.54-3.2x, B 6.1-34x, C 2.4-6.7x, E 1.58-6.6x, F 1.21-6.6x.
- up to 4 bits set, build with AVX2 but without AVX-512: **D** (`croaring-034`). Faster than A 1.43x, B 8.6x, C 7.0x, E 4.3x, F 3.2x.
- up to 4 bits set, build without AVX2: **A** (`dolphin-173`). Faster than B 6.7x, C 4.3x, D 1.16x, E 3.1x, F 2.3x.
