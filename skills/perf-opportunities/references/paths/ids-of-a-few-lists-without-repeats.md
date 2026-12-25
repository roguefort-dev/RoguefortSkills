# Ids of a few lists without repeats

Problem: Join a few short lists of numbers into one list without repeats, in the order in which the numbers come.

Search words: union, linear search

## Versions

- **A**: each number is compared with everything that is already in the output, with a branch for each comparison
- **B** `mesa-015`: the first list is copied as a block; numbers of the others are compared only with what was in the output before their list began. Not if one of the lists can hold a number twice.
- **C**: every number is compared with the whole output, in blocks of 16 without a branch inside a block
- **D** `mesa-015`: the first list copied, the others compared only with the earlier lists, in blocks of 16. Not if one of the lists can hold a number twice.
- **E** `duckdb-001`: one bit for each possible number says whether it is in the output; afterwards the bits are cleared by a walk over the output. Not if the numbers have no small upper bound.
- **F** `lucene-101`: compared in blocks of 16 like D while the output is short, one bit for each possible number once it holds more than 32. Not if one of the lists can hold a number twice. Not if the numbers have no small upper bound.

## Go straight to

- shape: one list: **B** (`mesa-015`). Gain over A 1.71-878x, C 1.35-177x, D 1.00-1.56x, E 1.95-23x, F 1.00-2.5x.
  - If one of the lists can hold a number twice: **E** (`duckdb-001`). Gain over A 0.88-38x, C 0.69-7.8x. Slower than A in "1 lists of 4, few seen before" (compiled for plain x86-64), C in "1 lists of 4, few seen before" (compiled with AVX-512).
    - If the numbers have no small upper bound: **C**. Gain over A 1.21-5.4x.
- shape: two lists; size: about 4 numbers in each: **B** (`mesa-015`). Gain over A 1.27-1.49x, C 1.10-1.43x, D 0.97-1.10x, E 1.23-1.34x, F 1.01-1.05x.
  - If one of the lists can hold a number twice: **C**. Gain over A 0.95-1.35x, E 0.92-1.14x.
- shape: two lists or more; size: about 30 numbers or more in all: **E** (`duckdb-001`). Gain over A 2.7-78x, B 2.7-70x, C 2.0-17x, D 1.61-15x, F 0.85-2.3x. Slower than F in "2 lists of 400, few seen before" (compiled for plain x86-64).
  - If the numbers have no small upper bound: **D** (`mesa-015`). Gain over A 1.21-11x, B 1.26-6.6x, C 1.00-2.2x.
    - If one of the lists can hold a number twice: **C**. Gain over A 1.19-5.2x.
- Anything else: **C**, the best over all measured cases without special needs. Gain over A 0.95-5.4x.

## Notes

- See the path `distinct-values-of-many-lists` if there are many lists, or if the result must be sorted.
- E and F were measured with numbers below 4,096, so the bits take 512 bytes. A number above the bound must be refused or needs a larger array.
