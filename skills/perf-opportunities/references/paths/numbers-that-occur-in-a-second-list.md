# Numbers that occur in a second list

Problem: Say for each number of a long list whether it occurs in a second list.

Search words: semi-join, in list, membership

## Versions

- **A**: a hash set of the second list
- **B** `duckdb-001`: a table with a yes or no for each number between the smallest and the largest of the second list, behind a test for the range
- **C** `duckdb-001`: the same table without a branch: numbers outside lead to one more entry that says no
- **D** `duckdb-001` + `dolphin-286`: the same with one bit for each number
- **E** `duckdb-001`: no table: the whole first list is compared with one number of the second list after the other
- **F** `folly-044`: the second list is sorted, and each number is looked up by a binary search without branches
- **G**: both lists are sorted together, and equal neighbours are marked

## Go straight to

- size: up to about 20 numbers in the second list; shape: they lie close together: **C** (`duckdb-001`). Gain over A 12-15x, B 2.9-5.7x, D 2.1-2.4x, E 0.53-21x, F 2.8-8.0x, G 40-72x. Slower than E in "1000 numbers in 3, narrow range" (compiled with AVX-512).
- size: 100 numbers or more in the second list; shape: they lie close together: **C** (`duckdb-001`). Gain over A 11-18x, B 1.39-2.2x, D 1.51-2.4x, E 11-67x, F 8.8-33x, G 36-71x.
- size: up to about 20 numbers in the second list; shape: they are spread widely:
  - Compiled for plain x86-64: **F** (`folly-044`). Gain over A 2.4-6.0x, E 0.95-2.7x, G 8.9-22x.
  - Compiled with AVX-512 allowed: **E** (`duckdb-001`). Gain over A 5.2-31x, F 1.97-5.2x, G 18-106x.
- size: 100 to 1,000 numbers in the second list; shape: they are spread widely: **F** (`folly-044`). Gain over A 1.27-1.78x, E 1.24-7.0x, G 3.8-4.2x.
- size: about 100,000 numbers in the second list; shape: they are spread widely: **A**. Gain over F 1.76-1.89x, G 2.9x.
- Anything else: **F** (`folly-044`), the best over all measured cases without special needs. Gain over A 0.36-6.6x. Slower than A in "1000000 numbers in 100000, narrow range" (compiled with AVX-512).

## Notes

- See the path `is-each-id-in-a-small-set` if the same set is asked again and again and has only a few ids.
- Make a table only if its range is at most a few times as long as both lists together. Compute the range with more than 64 bits, or it can overflow.
