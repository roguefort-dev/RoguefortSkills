# Take one of the largest

Problem: The free space of many blocks changes all the time; now and then take a block with a lot of free space.

Search words: bucket, free list, segregated, priority queue

## Versions

- **A**: all blocks are looked at, and the place of the largest one is kept
- **B**: the largest value is found first, then its place
- **C** `jemalloc-008`: the largest block is remembered; all are looked at again only if it has shrunk
- **D** `envoy-021`: a list for each power of two; each change takes a block out and puts it in again. Not exact.
- **E** `envoy-021` + `jemalloc-008`: the same, but a block is moved only if its power of two has changed. Not exact.
- **F** `mimalloc-031` + `envoy-021`: four lists for each doubling. Not exact.
- **G**: a binary heap in which each block knows its place
- **H**: a tree ordered by the free space

## Go straight to

- size: about 100 blocks; rate: about 100 changes for each block that is taken or asked for: **B**. Gain over A 1.13-1.15x, C 1.32-1.41x, D 2.9x, E 3.0-3.1x, F 5.2-5.3x, G 6.6-6.9x, H 29-36x.
- use: the block is taken and full afterwards; size: about 100 blocks; rate: about one change for each block: **D** (`envoy-021`). Gain over A 5.4x, B 3.6-3.9x, C 3.6-3.9x, E 1.00-1.06x, F 1.16-1.25x, G 1.37-1.49x, H 11-14x.
  - If the result must be exact: **G**. Gain over A 3.6-3.9x, B 2.4-2.9x, C 2.4-2.8x, H 7.9-9.3x.
- use: the block is taken and full afterwards; size: 10,000 blocks or more: **D** (`envoy-021`). Gain over A 6.7-14291x, B 2.2-6799x, C 2.3-6766x, E 0.82-1.23x, F 1.02-1.68x, G 3.1-7.1x, H 17-30x. Slower than E in "1000000 blocks, 1 changes for each taken" (compiled for plain x86-64).
  - If the result must be exact: **G**. Gain over A 2.2-2010x, B 0.70-988x, C 0.72-984x, H 2.4-9.4x. Slower than B in "10000 blocks, 100 changes for each taken" (compiled with AVX-512), C in "10000 blocks, 100 changes for each taken" (compiled with AVX-512).
- use: the largest block is only asked for and keeps its space; size: 100 to 10,000 blocks; rate: about one change for each question: **C** (`jemalloc-008`). Gain over A 12-1208x, B 7.4-719x, D 2.2-2.3x, E 2.4x, F 3.1-3.8x, G 4.4-5.9x, H 19-45x.
- use: the largest block is only asked for and keeps its space; size: about 10,000 blocks; rate: about 100 changes for each question: **C** (`jemalloc-008`). Gain over A 14-15x, B 4.0-8.3x, D 2.1-2.2x, E 2.1x, F 2.7-2.9x, G 6.4-6.6x, H 43-49x.
- Anything else: **G**, the best over all measured cases without special needs. Gain over A 0.17-2010x. Slower than A in "100 blocks, 100 changes for each taken" (compiled with AVX-512).

## Notes

- See the path `take-nearly-the-largest` if an entry is taken out, grows and is put back.
- See the path `histogram-slot-of-a-value` if the question is how the number of the list is worked out.
- If the block is taken and full afterwards, C has to search after each one. It gains where the largest block often stays the largest.
- Which of D and E is faster changes between runs.
- Not exactly the same result: within the size: D and E give a block with more than half, F one with more than four fifths of the largest space.
