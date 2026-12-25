# Small sorted node search

Problem: Find the first of the sorted 32-bit keys of a small node that is not below a given key.

Search words: b-tree, linear search, popcount

## Versions

- **A**: binary search with a branch at each step
- **B**: a loop over the keys that ends at the first one not below
- **C** `highway-077`: a plain loop over all places that counts the smaller keys, left to the compiler. Not if unused places cannot hold the largest value.
- **D** `highway-077`: the same count written with vector instructions (four keys at a time in SSE2, sixteen with AVX-512). Not if unused places cannot hold the largest value.
- **E** `capnp-021`: a fixed number of steps; each adds the comparison result times the step to the place. Not if unused places cannot hold the largest value.
- **F** `folly-044`: the branch-free binary search of the library over the filled places

## Go straight to

- size: 8 to 32 places; use: look-ups do not wait for each other; order: keys at random: **D** (`highway-077`). Gain over A 5.6-17x, B 3.6-11x, C 0.80-1.39x, E 1.04-2.9x, F 1.71-4.9x. Slower than C in "nodes of 32 places, 1 of them, random keys" (compiled with AVX-512).
  - If unused places cannot hold the largest value: **F** (`folly-044`). Gain over A 3.3-4.2x, B 2.1-2.5x.
- size: 8 to 32 places; use: look-ups do not wait for each other; order: keys rise: **D** (`highway-077`). Gain over A 1.14-4.1x, B 1.14-4.0x, C 0.80-1.32x, E 1.04-2.9x, F 1.71-4.9x. Slower than C in "nodes of 32 places, 1 of them, rising keys" (compiled with AVX-512).
  - If unused places cannot hold the largest value: **A**. Gain over B 0.64-1.58x, F 1.03-1.51x. Slower than B in "nodes of 8 places, 4,096 of them, rising keys" (compiled for plain x86-64).
- size: 64 places; use: look-ups do not wait for each other:
  - Compiled for plain x86-64: **E** (`capnp-021`). Gain over A 1.09-6.7x, B 2.5-4.9x, C 1.22-1.28x, D 1.28-1.30x, F 1.51-1.53x.
    - If unused places cannot hold the largest value: **F** (`folly-044`). Gain over A 0.72-4.4x, B 1.67-3.3x. Slower than A in "nodes of 64 places, 1 of them, rising keys" (compiled for plain x86-64).
  - Compiled with AVX-512 allowed: **C** (`highway-077`). Gain over A 2.5-13x, B 4.3-9.8x, D 0.95-1.30x, E 1.53-1.91x, F 2.4-3.0x.
    - If unused places cannot hold the largest value: **F** (`folly-044`). Gain over A 0.85-4.5x, B 1.48-3.3x. Slower than A in "nodes of 64 places, 1 of them, rising keys" (compiled with AVX-512).
- size: 256 places; use: look-ups do not wait for each other: **E** (`capnp-021`). Gain over A 0.88-5.6x, B 3.5-8.4x, C 1.22-3.5x, D 1.19-3.5x, F 1.40-1.47x. Slower than A in "nodes of 256 places, 1 of them, rising keys" (compiled with AVX-512).
  - If unused places cannot hold the largest value: **F** (`folly-044`). Gain over A 0.60-3.9x, B 2.4-6.0x. Slower than A in "nodes of 256 places, 1 of them, rising keys" (compiled with AVX-512).
- use: each look-up needs the answer of the last one; order: keys at random: **D** (`highway-077`). Gain over A 1.44-2.3x, B 1.18-1.48x, C 0.95-1.48x, E 1.15-1.56x, F 1.48-1.85x.
  - If unused places cannot hold the largest value: **B**. Gain over A 1.22-1.83x, F 1.20-1.43x.
- size: 8 or 16 places; use: each look-up needs the answer of the last one; order: keys rise: **B**. Gain over A 1.15-1.59x, C 1.20-3.5x, D 0.90-2.1x, E 1.51-2.5x, F 2.1-3.7x.
- size: 32 places or more; use: each look-up needs the answer of the last one; order: keys rise: **D** (`highway-077`). Gain over A 1.11-2.1x, B 1.25-2.1x, C 0.89-1.38x, E 1.01-1.79x, F 1.08-2.3x. Slower than C in "nodes of 256 places, 4,096 of them, rising keys, each lookup depends on the last" (compiled for plain x86-64).
  - If unused places cannot hold the largest value: **A**. Gain over B 0.89-1.37x, F 0.97-1.31x. Slower than B in "nodes of 32 places, 4,096 of them, rising keys, each lookup depends on the last" (compiled for plain x86-64).
- Anything else: **F** (`folly-044`), the best over all measured cases without special needs. Gain over A 0.43-4.5x. Slower than A in "nodes of 8 places, 4,096 of them, rising keys, each lookup depends on the last" (compiled with AVX-512).

## Notes

- See the path `width-of-search-nodes` if the number of places in a node can still be chosen.
- See the path `separators-of-a-tree-node` if the keys of the node are texts or share a beginning.
- E needs a power of two of places, the last of them always unused.
