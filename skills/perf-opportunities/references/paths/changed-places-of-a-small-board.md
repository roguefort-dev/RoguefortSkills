# Changed places of a small board

Problem: List the places where two byte arrays of the same length differ.

Search words: mismatch, movemask, memcmp

## Versions

- **A**: a test and a branch for each byte
- **B** `duckdb-095`: the place is always written, the count grows by the result of the test
- **C** `redis-130`: words of 8 bytes, equal words skipped
- **D** `simdjson-067`: vector compare to a bit mask, then a loop over the set bits
- **E** `croaring-034`: mask, then a table of positions for each byte of it
- **F** `croaring-066`: mask, then a compress instruction. Needs AVX-512.

## Go straight to

- hits: few or no places differ: **D** (`simdjson-067`). Gain over A 6.7-29x, B 5.4-22x, C 1.74-4.1x, E 0.99-4.9x, F 0.63-1.61x. Slower than F in "16,384 bytes, 0% differ" (compiled for plain x86-64).
- hits: a tenth of the places or more differ: **F** (`croaring-066`). Gain over A 19-50x, B 6.7-9.3x, C 11-25x, D 3.0-8.6x, E 2.3-3.6x.
  - On a processor without AVX-512: **E** (`croaring-034`). Gain over A 5.4-12x, B 1.89-2.1x, C 3.2-5.4x, D 0.86-1.93x. Slower than D in "6 to 14 of 64 differ" (compiled for plain x86-64).
- Anything else: **D** (`simdjson-067`), the best over all measured cases without special needs. Gain over A 5.5-29x.

## Notes

- See the path `positions-of-true-bytes` if the flags are bytes in a long array.
- A length that is no multiple of the word or vector needs the loop of A for the rest.
- B, E and F write past the count: leave room for one more place in B, for 8 in E, for a whole vector in F.
- The compress of bytes in F needs VBMI2, which the first processors with AVX-512 lack.
