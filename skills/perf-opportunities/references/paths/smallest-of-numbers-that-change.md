# Smallest of numbers that change

Problem: Keep the place of the smallest number of an array of 64-bit numbers while single entries change.

Search words: tournament tree, segment tree

## Versions

- **A**: all entries are compared again for each question
- **B**: the same with 16 entries at a time, then a search for the first equal one. Needs AVX2.
- **C** `mesa-009`: each chunk of 32 entries stores the place of its smallest, or "unknown" after that one was raised
- **D** `mesa-009`: the same, and the values of these smallest entries lie side by side in an array
- **E** `duckdb-015`: a tree of places with 16 children for each node, repaired from the changed entry upwards
- **F** `tigerbeetle-003`: a tree of places with two children for each node, repaired in the same way

## Go straight to

- size: 64 entries; use: any entry changes: **D** (`mesa-009`). Gain over A 3.5-3.6x, B 2.4-2.5x, C 1.05-1.07x, E 2.7x, F 1.73-2.3x.
- size: 64 entries; use: the smallest is raised, alone or after two other changes:
  - Compiled for plain x86-64: **B**. Gain over A 1.44-1.63x, C 1.32-1.38x, D 1.33-1.40x, E 0.91-2.3x, F 1.12-1.66x.
    - On a processor without AVX2: **C** (`mesa-009`). Gain over A 1.04-1.23x, D 1.00-1.01x, E 0.69-1.63x, F 0.84-1.20x. Slower than E in "64 numbers, the smallest is raised: ns per step" (compiled for plain x86-64), F in "64 numbers, the smallest is raised: ns per step" (compiled for plain x86-64).
  - Compiled with AVX-512 allowed: **F** (`tigerbeetle-003`). Gain over A 1.66-2.4x, B 1.09-1.42x, C 1.61-1.93x, D 1.62-1.95x, E 1.34-2.6x.
- size: 1,024 entries: **F** (`tigerbeetle-003`). Gain over A 5.3-26x, B 1.32-7.6x, C 0.92-1.97x, D 0.96-2.1x, E 0.67-2.4x. Slower than E in "1024 numbers, the smallest is raised: ns per step" (compiled for plain x86-64).
- size: 16,384 entries or more:
  - Compiled for plain x86-64: **E** (`duckdb-015`). Gain over A 64-2787x, B 13-424x, C 3.5-148x, D 2.6-88x, F 0.79-1.63x. Slower than F in "16384 numbers, any entry changes: ns per step" (compiled for plain x86-64).
  - Compiled with AVX-512 allowed: **F** (`tigerbeetle-003`). Gain over A 196-5089x, B 47-885x, C 7.4-182x, D 7.5-158x, E 0.68-2.1x. Slower than E in "262144 numbers, the smallest is raised: ns per step" (compiled with AVX-512).
- Anything else: **F** (`tigerbeetle-003`), the best over all measured cases without special needs. Gain over A 0.87-5089x. Slower than A in "64 numbers, three changes for each question: ns per step" (compiled for plain x86-64).

## Notes

- Stop on the way up only if the winner of a node is another entry than the changed one and stays the same.
- Among equal entries all return the lowest place.
- The number of entries was a power of two. F needs up to one place of 4 bytes for each entry, E a fifteenth of that.
