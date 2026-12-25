# Value in constant list

Problem: Mark the rows of a column whose value is in a list of constants that is known only at run time.

Search words: in list, membership, perfect hash, sql

## Versions

- **A**: for each row a loop over the constants, which ends at the first hit
- **B**: the same loop without an early end: all comparisons are joined with OR
- **C**: the loops are swapped: for a block of 1,024 rows one constant after the other is compared with all of them, and the results are joined in a mask
- **D**: the constants are sorted once; for each row a binary search
- **E** `duckdb-042`: the constants are put into a hash table; for each row one lookup
- **F** `duckdb-042` + `sqlite-033`: the same, with a small set of bits in front of the table; a row whose bit is 0 is not looked up
- **G** `sqlite-002`: one bit for each number between the smallest and the largest constant; only for constants that lie close together
- **H** `sqlite-002`: 16-bit values: one bit for each of the 65,536 numbers
- **I**: 16-bit values: one byte for each of the 65,536 numbers

## Go straight to

- size: 4 constants, or 16 that are spread widely: **C**. Gain over A 3.3-40x, B 1.49-12x, D 1.52-8.5x, E 2.0-60x, F 1.87-53x, G 1.64-4.9x.
- size: 16 constants; shape: close together:
  - Compiled for plain x86-64: **G** (`sqlite-002`). Gain over A 7.8-8.0x, B 2.4-2.5x, C 1.64-1.66x, D 2.5x, E 7.9-8.2x, F 6.0-6.1x.
  - Compiled with AVX-512 allowed: **C**. Gain over A 17-18x, B 3.7-3.8x, D 4.8-5.0x, E 15-16x, F 11-12x, G 1.94-1.96x.
- size: 64 constants; shape: spread widely:
  - Compiled for plain x86-64: **D**. Gain over A 4.7-5.1x, B 1.72-1.84x, C 1.58-1.68x, E 1.16-2.4x, F 0.87-2.1x. Slower than F in "65536 values, 64 constants, 1% in" (compiled for plain x86-64).
  - Compiled with AVX-512 allowed: **C**. Gain over A 8.6-9.9x, B 1.29-1.31x, D 2.0-2.1x, E 2.6-4.8x, F 1.74-4.2x.
- size: 64 constants or more; shape: close together: **G** (`sqlite-002`). Gain over A 20-23x, B 2.8-8.4x, C 2.2-7.7x, D 4.4-16x, E 6.9-9.2x, F 6.2-6.9x.
- size: thousands of constants, spread widely; hits: at most half of the rows are in the list: **F** (`duckdb-042` + `sqlite-033`). Gain over D 1.75-4.9x, E 1.11-2.0x.
- size: thousands of constants, spread widely; hits: nearly all rows are in the list: **E** (`duckdb-042`). Gain over D 3.5-3.6x, F 1.12-1.39x.
- size: 1 to 4 constants; shape: 16-bit values: **C**. Gain over B 7.7-27x, E 34-244x, H 2.3-14x, I 1.68-23x.
- size: 64 constants or more, about 1,000 rows for a list; shape: 16-bit values: **H** (`sqlite-002`). Gain over B 6.2-7.0x, C 2.2-5.5x, E 7.1-20x, I 1.24-1.90x.
- size: 64 constants or more, about 65,000 rows for a list; shape: 16-bit values: **I**. Gain over B 9.3-12x, C 3.1-9.1x, E 24-30x, H 1.13-1.37x.
- Anything else: **E** (`duckdb-042`), the best over all measured cases without special needs. Gain over A 0.19-4.3x. Slower than A in "65536 values, 4 constants, 1% in" (compiled with AVX-512).

## Notes

- See the path `value-for-each-constant` if the constant that was hit decides which value comes out.
- Tables, bits and the sorted list were made anew for each list, and that is in the times. If one list serves many calls, make them once.
- A hash table needs a mark for an empty slot. If the mark can be a constant, keep that constant apart. If strangers choose the constants, the hash needs a secret start value, or all of them can fall on one place.
- 16-bit values with 5 to 63 constants were not measured; compare the byte table with the blocks of rows there.
