# Intersect two sorted lists

Problem: Find the common entries of two sorted lists.

## Versions

- **A**: one walk through both lists with branches
- **B**: one walk without branches
- **C** `croaring-003`: the longer list is searched with doubled steps from the last place. Not if a list may hold the same value twice.
- **D** `croaring-003`: a walk that starts to skip ahead after 8 losses in a row
- **E**: before looking into a block of the longer list, its last entry is compared with the wanted one; the whole block is skipped while it is smaller. Not if a list may hold the same value twice.
- **F** `sqlite-015`: a few steps, then a search. Not if a list may hold the same value twice.
- **G** `croaring-060`: blocks of 8 compared all with all, no branches. Not if a list may hold the same value twice. Needs AVX2.
- **H** `croaring-060`: blocks of 8, with branches. Not if a list may hold the same value twice. Needs AVX2.
- **I** `croaring-060` + `croaring-042`: blocks of 8, one loop body for each outcome. Not if a list may hold the same value twice. Needs AVX2.

## Go straight to

- shape: lists of similar length (up to about 4 to 1):
  - Compiled for plain x86-64: **G** (`croaring-060`). Gain over A 2.2-8.1x, B 4.2-5.3x, C 1.23-8.9x, D 1.26-8.2x, E 3.6-9.0x, F 2.1-9.0x, H 1.51-1.54x, I 0.92-1.51x.
    - If a list may hold the same value twice: **A**. Gain over B 0.60-2.2x, D 0.58-1.13x. Slower than B in "even, 1048576 and 1048576 entries" (compiled for plain x86-64), D in "runs, 1024 and 4096 entries" (compiled for plain x86-64).
  - Compiled with AVX-512 allowed: **H** (`croaring-060`). Gain over A 1.32-5.0x, B 2.6-3.4x, C 0.76-5.6x, D 0.99-5.5x, E 2.2-5.5x, F 1.33-5.6x, G 1.42-1.50x, I 0.83-1.04x. Slower than C in "runs, 1024 and 4096 entries" (compiled with AVX-512), I in "runs, 1024 and 4096 entries" (compiled with AVX-512).
    - If a list may hold the same value twice: **A**. Gain over B 0.61-2.3x, D 0.75-1.31x. Slower than B in "even, 1048576 and 1048576 entries" (compiled with AVX-512), D in "runs, 1024 and 4096 entries" (compiled with AVX-512).
- shape: one list 16 to 64 times longer, entries spread evenly: **E**. Gain over A 2.5-7.6x, B 4.7-19x, C 1.09-3.1x, D 2.4-4.0x, F 3.5-7.9x, G 0.86-8.3x, H 1.32-5.3x, I 0.86-4.3x. Slower than G in "even, 65536 and 1048576 entries" (compiled for plain x86-64), I in "even, 256 and 4096 entries" (compiled for plain x86-64).
  - If a list may hold the same value twice: **D** (`croaring-003`). Gain over A 0.77-3.1x, B 1.43-7.6x. Slower than A in "even, 256 and 4096 entries" (compiled for plain x86-64).
- shape: one list 16 to 64 times longer, entries in runs:
  - Compiled for plain x86-64: **D** (`croaring-003`). Gain over A 2.6-19x, B 6.2-48x, C 0.92-1.05x, E 2.4-5.2x, F 1.72-3.5x, G 1.22-8.8x, H 1.88-14x, I 1.26-8.2x.
  - Compiled with AVX-512 allowed: **C** (`croaring-003`). Gain over A 2.7-17x, B 6.7-44x, D 0.98-1.19x, E 2.5-4.5x, F 1.66-3.1x, G 3.0-19x, H 2.1-13x, I 1.77-10x.
    - If a list may hold the same value twice: **D** (`croaring-003`). Gain over A 2.4-16x, B 5.7-42x.
- shape: one list about 1,000 times longer: **C** (`croaring-003`). Gain over A 45-300x, B 121-801x, D 0.87-1.80x, E 1.05-9.6x, F 1.95-14x, G 25-545x, H 38-545x, I 23-545x. Slower than D in "runs, 1024 and 1048576 entries" (compiled for plain x86-64).
  - If a list may hold the same value twice: **D** (`croaring-003`). Gain over A 27-346x, B 70-924x.
- Anything else: **D** (`croaring-003`), the best over all measured cases without special needs.

## Notes

- See the path `common-ids-of-several-lists` if there are three lists or more.
- See the path `take-excluded-ids-out` if the entries that are not in the second list are wanted.
- A value that stands twice in the shorter list is given twice by C, E and F, but once by the walks A, B and D if the longer list holds it once.
- G, H and I write 8 entries at a time: leave room for 8 after the result.
