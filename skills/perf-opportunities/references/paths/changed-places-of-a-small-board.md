# Changed places of a small board

Problem: List the places where two byte arrays of the same length differ.

## Versions

- **A**: a test and a branch for each byte
- **B** `duckdb-095`: the place is always written, the count grows by the result of the test
- **C** `redis-130`: words of 8 bytes, equal words skipped
- **D** `simdjson-067`: vector compare to a bit mask, then a loop over the set bits
- **E** `croaring-034`: mask, then a table of positions for each byte of it
- **F** `croaring-066`: mask, then a compress instruction. Needs AVX-512.

## Go straight to

- hits: few or no places differ: **D** (`simdjson-067`). Gain over A 6.6-30x, B 5.3-22x, C 1.73-4.1x, E 1.00-4.8x, F 0.65-1.60x. Slower than F in "16,384 bytes, 0% differ" (compiled for plain x86-64).
- hits: a tenth of the places or more differ: **F** (`croaring-066`). Gain over A 18-50x, B 6.4-9.0x, C 11-25x, D 2.7-8.7x, E 2.2-3.5x.
  - On a processor without AVX-512: **E** (`croaring-034`). Gain over A 5.2-13x, B 1.90-2.2x, C 3.1-5.5x, D 0.76-1.96x. Slower than D in "6 to 14 of 64 differ" (compiled for plain x86-64).
- Anything else: **D** (`simdjson-067`), the best over all measured cases without special needs.

## Notes

- A length that is no multiple of the word or vector needs the loop of A for the rest.
- B, E and F write past the count: leave room for one more place in B, for 8 in E, for a whole vector in F.
- The compress of bytes in F needs VBMI2, which the first processors with AVX-512 lack.
