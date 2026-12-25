# Width of search nodes

Problem: Find the first key that is not below x in a sorted array that rarely changes.

Search words: lower_bound, eytzinger, b-tree

## Versions

- **A**: the array is halved again and again
- **B**: the same, written with two ends and a test
- **C** `croaring-035`: halved down to 65 keys, then these are read one by one
- **D** `folly-044`: halved without a branch, both next middles are fetched ahead
- **E** `tigerbeetle-011`: the keys lie in breadth-first order: the children of place k are 2k and 2k + 1. Needs a storage order of its own.
- **F** `tigerbeetle-011`: the same, the descendants four levels down are fetched ahead. Needs a storage order of its own.
- **G** `embree-020` + `highway-077`: nodes of 4 keys; the smaller keys of a node are counted with a vector. Needs a storage order of its own.
- **H** `embree-020` + `highway-077`: nodes of 8 keys. Needs a storage order of its own.
- **I** `embree-020` + `highway-077`: nodes of 16 keys, a cache line, counted with vectors. Needs a storage order of its own.
- **J** `embree-020` + `highway-077`: nodes of 16 keys, counted by a plain loop. Needs a storage order of its own.

## Go straight to

- size: up to about 4,000 keys; use: searches that do not depend on each other:
  - Compiled for plain x86-64: **I** (`embree-020` + `highway-077`). Gain over A 0.99-1.29x, B 4.7-6.7x, C 4.5-5.8x, D 1.20-1.50x, E 1.04-1.29x, F 1.30-1.44x, G 2.5-3.4x, H 1.59-4.2x, J 1.37-1.51x.
    - If the storage order is given: **A**. Gain over B 4.8-5.2x, C 3.6-5.0x, D 1.16-1.21x.
  - Compiled with AVX-512 allowed: **J** (`embree-020` + `highway-077`). Gain over A 1.41-2.2x, B 7.0-12x, C 6.4-8.2x, D 1.54-2.4x, E 1.47-2.2x, F 1.86-2.4x, G 4.1-4.8x, H 2.1-6.8x, I 1.30-1.38x.
    - If the storage order is given: **A**. Gain over B 5.0-5.5x, C 3.1-5.2x, D 1.09-1.11x.
- size: up to about 4,000 keys; use: each search needs the last answer:
  - Compiled for plain x86-64: **I** (`embree-020` + `highway-077`). Gain over A 1.30-1.50x, B 2.1-2.2x, C 1.61-2.2x, D 1.18-1.38x, E 1.28-1.43x, F 1.28-1.43x, G 1.54-1.60x, H 1.27-2.0x, J 1.34-1.38x.
    - If the storage order is given: **A**. Gain over B 1.36-1.70x, C 1.07-1.62x, D 0.91-0.92x.
  - Compiled with AVX-512 allowed: **J** (`embree-020` + `highway-077`). Gain over A 1.60-1.77x, B 2.6-2.8x, C 1.63-2.5x, D 1.41-1.63x, E 1.57-1.66x, F 1.57-1.69x, G 1.95-2.1x, H 1.50-2.2x, I 1.09-1.18x.
    - If the storage order is given: **D** (`folly-044`). Gain over A 1.08-1.13x, B 1.57-1.96x, C 1.00-1.78x.
- size: 65,000 keys or more; use: searches that do not depend on each other:
  - Compiled for plain x86-64: **F** (`tigerbeetle-011`). Gain over A 1.16-2.7x, B 4.3-4.8x, C 4.0-4.7x, D 1.43-2.2x, E 0.93-2.1x, G 1.97-2.7x, H 1.32-1.79x, I 0.81-1.30x, J 1.23-1.32x. Slower than I in "65535 keys, independent searches" (compiled for plain x86-64).
    - If the storage order is given: **A**. Gain over B 1.77-3.7x, C 1.58-3.5x, D 0.80-1.23x. Slower than D in "16777215 keys, independent searches" (compiled for plain x86-64).
  - Compiled with AVX-512 allowed: **J** (`embree-020` + `highway-077`). Gain over A 1.95-3.9x, B 6.9-7.4x, C 6.3-7.0x, D 2.4-3.2x, E 1.59-2.9x, F 1.57-1.74x, G 3.2-3.3x, H 2.1-2.6x, I 1.32-1.50x.
    - If the storage order is given: **A**. Gain over B 1.83-3.8x, C 1.62-3.6x, D 0.83-1.25x. Slower than D in "16777215 keys, independent searches" (compiled with AVX-512).
- size: 65,000 keys or more; use: each search needs the last answer:
  - Compiled for plain x86-64: **F** (`tigerbeetle-011`). Gain over A 1.56-2.5x, B 2.1-2.4x, C 1.84-2.5x, D 1.37-1.81x, E 1.30-2.2x, G 1.29-1.65x, H 1.11-1.33x, I 0.87-1.07x, J 0.98-1.20x. Slower than I in "65535 keys, each needs the last answer" (compiled for plain x86-64).
    - If the storage order is given: **D** (`folly-044`). Gain over A 1.14-1.40x, B 1.33-1.60x, C 1.14-1.51x.
  - Compiled with AVX-512 allowed: **J** (`embree-020` + `highway-077`). Gain over A 2.1-2.9x, B 2.7-3.0x, C 2.3-2.9x, D 1.93-2.1x, E 1.78-2.7x, F 1.18-1.39x, G 1.80-2.0x, H 1.45-1.61x, I 1.11-1.32x.
    - If the storage order is given: **D** (`folly-044`). Gain over A 1.10-1.41x, B 1.33-1.56x, C 1.12-1.48x.
- Anything else: **A**, the best over all measured cases without special needs.

## Notes

- See the path `search-in-append-only-index` if the array grows at its end, or lookups come near its end or in rising order.
- See the path `small-sorted-node-search` if the width is given and only the search inside a node is open.
- E to J give the key; if its place in the sorted order is needed, store it beside the key.
- Free places in the last nodes hold the greatest number: treat it apart if it can be a key.
