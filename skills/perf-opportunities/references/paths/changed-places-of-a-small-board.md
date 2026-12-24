# Changed places of a small board

Problem: List the places where two short byte arrays differ.

## Versions

- **A**: a test and a branch for each byte
- **B** `duckdb-095`: the place is always written, the count grows by the result of the test
- **C** `redis-130`: words of 8 bytes, equal words skipped
- **D** `simdjson-067`: vector compare to a bit mask, then a loop over the set bits
- **E** `croaring-034`: mask, then a table of positions for each byte of it
- **F** `croaring-066`: mask, then a compress instruction

## Go straight to

- with AVX-512: **F** (`croaring-066`). Faster than A 5.6-50x, B 5.8-22x, C 1.08-25x, D 0.62-8.7x, E 0.99-4.1x. Slower in some cases than D (most in "no place differs", plain x86-64). When nearly always nothing differs, D is as good.
- without AVX-512, few places differ: **D** (`simdjson-067`). Faster than A 6.6-30x, B 5.3-22x, C 1.73-4.1x, E 1.0-4.8x.
- without AVX-512, many places differ: **E** (`croaring-034`). Faster than A 5.2-23x, B 1.9-4.1x, C 3.1-10x, D 0.76-3.6x. Slower in some cases than D (most in "6 to 14 of 64 differ", plain x86-64).
