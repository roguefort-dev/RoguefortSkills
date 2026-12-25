# Numbers packed into ten or twelve bits

Problem: Pack numbers of 4 to 12 bits into memory without gaps.

Search words: bit packing, frame of reference

## Versions

- **A**: one routine for every width that collects the bits and writes them byte by byte
- **B**: one routine for every width that collects the bits in a 64-bit word
- **C** `highway-063`: the same routine, compiled once for each width as a constant
- **D** `highway-063`: for each width a routine written by hand for a group of numbers that fills whole bytes, with fixed shifts
- **E** `highway-063` + `duckdb-070`: 32 numbers at a time into words of 32 bits, one instance for each width, with the 32 steps written out

## Go straight to

- shape: one width of 4, 5, 10 or 12 bits:
  - Compiled for plain x86-64: **E** (`highway-063` + `duckdb-070`). Gain over A 3.9-6.9x, B 2.7-4.0x, C 2.7-3.9x, D 0.94-1.97x.
  - Compiled with AVX-512 allowed: **D** (`highway-063`). Gain over A 11-22x, B 7.6-16x, C 8.4-14x, E 2.0-3.4x.
- shape: a width of 11 bits, so that a number can touch three bytes: **E** (`highway-063` + `duckdb-070`). Gain over A 4.9-7.4x, B 2.5-3.4x, C 2.6-3.7x, D 1.03-1.33x.
- shape: blocks of 256 numbers with a width of their own:
  - Compiled for plain x86-64: **E** (`highway-063` + `duckdb-070`). Gain over A 5.1x, B 3.0x, C 3.0x, D 1.32x.
  - Compiled with AVX-512 allowed: **D** (`highway-063`). Gain over A 11x, B 5.9x, C 5.9x, E 1.68x.
- Anything else: **D** (`highway-063`), the best over all measured cases without special needs. Gain over A 2.9-22x.

## Notes

- See the path `numbers-of-ten-or-twelve-bits` if the numbers are unpacked.
- No number may have more bits than the width. Mask it if that can happen.
- D and E work on whole groups of numbers; the rest needs A, B or C.
- Write out the 32 steps of E (a macro or generated code). As a loop, the compiler may read and write the words in memory at every step, and E gets slower than B.
