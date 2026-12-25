# Threads partition an array

Problem: Bring the items of a large array that pass a test to the left side and the others to the right.

Search words: parallel partition, quicksort, scatter

## Versions

- **A**: one thread copies into two lists, which are then joined. Takes more memory.
- **B**: one thread in place, from both ends, a swap for each misplaced pair. Not if the order inside the sides must be kept.
- **C**: one thread in place, a swap for every item, the border goes on by the result of the test, no branch. Not if the order inside the sides must be kept.
- **D** `embree-076`: each thread splits its own part as in C; then the pieces on the wrong side are swapped. Not if the order inside the sides must be kept.
- **E** `onetbb-004`: each thread takes a chunk of the front half and its mirror image in the back half and swaps between them; then the pieces on the wrong side are swapped. Not if the order inside the sides must be kept.
- **F** `mold-005`: each thread counts its part, then all write to their own places in a second array. Takes more memory.

## Go straight to

- threads: 1; hits: about half of the items go left: **C**. Gain over A 2.7-8.7x, B 1.01-6.0x, D 1.00-1.11x, E 1.03-6.2x, F 0.93-1.74x.
  - If the order inside the sides must be kept: **F** (`mold-005`). Gain over A 2.8-6.1x.
- threads: 1; hits: nearly all items go to one side: **B**. Gain over A 2.6-14x, C 1.28-6.2x, D 1.28-6.2x, E 0.73-1.39x, F 1.34-3.0x. Slower than E in "1 threads, 500000 items of 8 bytes, 2% go left" (compiled with AVX-512).
  - If the order inside the sides must be kept: **F** (`mold-005`). Gain over A 1.27-4.9x.
- threads: 4 or 8; size: items of 8 bytes; hits: about half of the items go left: **D** (`embree-076`). Gain over A 8.9-23x, B 6.3-15x, C 1.12-2.6x, E 1.05-2.9x, F 0.77-1.46x. Slower than F in "8 threads, 20000 items of 8 bytes, 50% go left" (compiled with AVX-512).
  - If the order inside the sides must be kept: **F** (`mold-005`). Gain over A 7.1-25x.
- threads: 4 or 8; hits: nearly all items go to one side, or items of 32 bytes: **E** (`onetbb-004`). Gain over A 3.4-33x, B 1.19-4.5x, C 2.3-13x, D 0.84-2.8x, F 0.99-5.2x. Slower than D in "8 threads, 20000 items of 8 bytes, 2% go left" (compiled for plain x86-64).
  - If the order inside the sides must be kept: **F** (`mold-005`). Gain over A 2.3-18x.

## Notes

- See the path `threads-filter-into-one-array` if only the items that pass are needed.
- Not exactly the same result: within the order inside the two sides: A and F keep it, the others do not.
