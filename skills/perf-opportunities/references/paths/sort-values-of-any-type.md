# Sort values of any type

Problem: Sort a list of references to values whose type is only known at run time: whole numbers, floats, texts or pairs. Equal values keep their order.

Search words: specialization, comparator, timsort, type check

## Versions

- **A**: the comparison looks at the types of both values each time
- **B** `sqlite-113`: one look over the list finds out whether all values have one type; then the comparison made for that type is used
- **C** `postgresql-011` + `pebble-047`: 8 bytes that sort like the value stand beside each reference; the values are compared only if these are equal
- **D** `duckdb-113`: only the plain numbers and their places in the list are sorted, then the references are written in that order

## Go straight to

- size: up to 1,000 values; shape: all whole numbers, or all floats: **B** (`sqlite-113`). Gain over A 1.09-3.1x, C 0.93-1.32x, D 1.09-1.59x.
- size: 100,000 values; shape: all whole numbers, or all floats; order: random: **D** (`duckdb-113`). Gain over A 1.82-3.6x, B 1.11-1.16x, C 0.87-1.06x. Slower than C in "floats, 100000" (compiled for plain x86-64).
- shape: texts that mostly differ in their first 8 bytes: **C** (`postgresql-011` + `pebble-047`). Gain over A 1.51-4.6x, B 1.39-4.6x.
- shape: texts that share their first 8 bytes or more:
  - Compiled for plain x86-64: **A**. Gain over B 0.86-1.08x, C 1.03-1.16x. Slower than B in "texts that begin alike, 10" (compiled for plain x86-64).
  - Compiled with AVX-512 allowed: **B** (`sqlite-113`). Gain over A 1.06-1.19x, C 1.19-1.29x.
- shape: pairs of a number and a text: **B** (`sqlite-113`). Gain over A 0.95-1.33x, C 0.86-1.08x. Slower than C in "pairs of number and text, 100000" (compiled for plain x86-64).
- shape: whole numbers and floats mixed: **C** (`postgresql-011` + `pebble-047`). Gain over A 1.37-4.5x, B 1.37-4.3x.
- size: 100,000 values; shape: all whole numbers; order: rising but for one value in 20: **B** (`sqlite-113`). Gain over A 1.91-1.95x, C 0.94-0.97x, D 1.11-1.16x.
- Anything else: **C** (`postgresql-011` + `pebble-047`), the best over all measured cases without special needs. Gain over A 0.83-4.6x. Slower than A in "whole numbers nearly in order, 10" (compiled with AVX-512).

## Notes

- See the path `sort-keys-that-begin-alike` if all values are texts with a shared beginning.
- None of the versions can order a missing number (NaN). Decide where it goes before you sort.
- D stands only for lists of plain numbers.
- Whole numbers beyond 2^53 lose digits when they are compared with floats, in every version. The order can then depend on the version.
- With texts that begin alike, find the shared beginning first and put the 8 bytes behind it beside the reference.
