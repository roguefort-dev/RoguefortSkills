# Intersect two sorted lists

Problem: Find the common entries of two sorted lists.

Search words: galloping, posting list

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
  - Compiled for plain x86-64: **G** (`croaring-060`). Gain over A 2.2-8.1x, B 4.3-5.3x, C 1.21-8.9x, D 1.24-8.3x, E 3.6-9.2x, F 2.1-8.9x, H 1.52-1.54x, I 0.92-1.54x.
    - If a list may hold the same value twice: **A**. Gain over B 0.61-2.1x, D 0.56-1.13x. Slower than B in "even, 1048576 and 1048576 entries" (compiled for plain x86-64), D in "runs, 1024 and 4096 entries" (compiled for plain x86-64).
  - Compiled with AVX-512 allowed: **I** (`croaring-060` + `croaring-042`). Gain over A 1.28-6.0x, B 2.5-4.1x, C 0.93-6.7x, D 1.18-6.6x, E 2.4-6.4x, F 1.61-6.8x, G 1.36-1.77x, H 0.96-1.23x.
    - If a list may hold the same value twice: **A**. Gain over B 0.61-2.4x, D 0.75-1.28x. Slower than B in "even, 65536 and 65536 entries" (compiled with AVX-512), D in "runs, 1024 and 4096 entries" (compiled with AVX-512).
- shape: one list 16 to 64 times longer, entries spread evenly: **E**. Gain over A 2.5-7.7x, B 4.7-19x, C 1.04-3.1x, D 2.2-4.0x, F 3.5-7.8x, G 0.86-7.7x, H 1.33-5.7x, I 0.85-4.3x. Slower than G in "even, 65536 and 1048576 entries" (compiled for plain x86-64), I in "even, 256 and 4096 entries" (compiled for plain x86-64).
  - If a list may hold the same value twice: **D** (`croaring-003`). Gain over A 0.76-3.4x, B 1.42-8.2x. Slower than A in "even, 256 and 4096 entries" (compiled with AVX-512).
- shape: one list 16 to 64 times longer, entries in runs:
  - Compiled for plain x86-64: **D** (`croaring-003`). Gain over A 2.7-19x, B 6.5-49x, C 0.92-1.05x, E 2.5-5.1x, F 1.84-3.4x, G 1.27-8.8x, H 1.93-14x, I 1.29-8.4x.
  - Compiled with AVX-512 allowed: **C** (`croaring-003`). Gain over A 2.9-17x, B 6.9-44x, D 0.99-1.18x, E 2.6-4.6x, F 1.61-3.2x, G 3.1-19x, H 2.1-13x, I 1.84-11x.
    - If a list may hold the same value twice: **D** (`croaring-003`). Gain over A 2.5-15x, B 6.0-40x.
- shape: one list about 1,000 times longer: **C** (`croaring-003`). Gain over A 44-303x, B 118-808x, D 0.92-1.75x, E 1.02-9.5x, F 1.83-15x, G 27-524x, H 36-526x, I 25-523x.
  - If a list may hold the same value twice: **D** (`croaring-003`). Gain over A 28-330x, B 74-879x.
- Anything else: **D** (`croaring-003`), the best over all measured cases without special needs. Gain over A 0.76-330x. Slower than A in "even, 256 and 4096 entries" (compiled with AVX-512).

## Notes

- See the path `common-ids-of-several-lists` if there are three lists or more.
- See the path `take-excluded-ids-out` if the entries that are not in the second list are wanted.
- A value that stands twice in the shorter list is given twice by C, E and F, but once by the walks A, B and D if the longer list holds it once.
- G, H and I write 8 entries at a time: leave room for 8 after the result.
