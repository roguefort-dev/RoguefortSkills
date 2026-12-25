# Function found for argument types

Problem: Find the function for the two argument types of a call; if there is none for these types, both are converted to a common type.

Search words: multiple dispatch, dispatch table, promotion, hash table

## Versions

- **A**: a hash table with entries only for the common type; other pairs are worked out at each call
- **B**: nothing is stored
- **C** `numpy-024`: a hash table in which the result is stored under the pair that was asked as well
- **D** `haproxy-080`: the last question is remembered in front of A
- **E** `numpy-024` + `duckdb-001`: an array with a place for every pair of types. Not if types have no small numbers.

## Go straight to

- use: some 20 calls, then the table is thrown away: **E** (`numpy-024` + `duckdb-001`). Gain over A 2.0-4.6x, B 0.91-1.47x, C 2.6-6.4x, D 2.1-4.9x.
  - If types have no small numbers: **B**. Gain over A 1.75-3.9x, C 2.0-6.9x, D 1.86-4.4x.
- use: thousands of calls with the same table, and the types change from call to call: **E** (`numpy-024` + `duckdb-001`). Gain over A 2.5-17x, B 2.3-15x, C 1.70-3.8x, D 3.3-17x.
  - If types have no small numbers: **C** (`numpy-024`). Gain over A 0.93-6.4x, B 0.81-5.6x, D 0.97-6.4x. Slower than B in "10000 calls, 400 pairs of types, 50% mixed, common type from a table" (compiled for plain x86-64).
- use: thousands of calls with the same table, and the same types come some 30 times in a row: **E** (`numpy-024` + `duckdb-001`). Gain over A 3.6-6.1x, B 2.6-7.5x, C 2.5-2.9x, D 1.38-1.89x.
  - If types have no small numbers: **D** (`haproxy-080`). Gain over A 2.5-3.9x, B 1.91-4.4x, C 1.33-2.0x.
- Anything else: **C** (`numpy-024`), the best over all measured cases without special needs. Gain over A 0.48-6.4x. Slower than A in "20 calls, 20 pairs of types, 50% mixed, common type from a table" (compiled with AVX-512).

## Notes

- Throw the stored results away when a function or a rule of conversion is added.
- The mark for an empty place in E must not be a possible result.
- Here the function for a common type is at hand at once. If it has to be built first, and that takes longer than a few searches in the table, B and E build it too often: take A, or C for many calls.
