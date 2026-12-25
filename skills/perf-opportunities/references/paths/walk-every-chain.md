# Walk every chain

Problem: Visit all nodes of a hash table with chains; the nodes of 64 bytes lie in random places.

Search words: linked list, iteration, pointer chasing, cache miss

## Versions

- **A**: one chain after the other, node by node
- **B** `redis-136`: the next node is requested before the present one is visited, and the first node of the next chain when a chain begins
- **C** `redis-137`: the same, and also the first node of the chain 16 places ahead and the second one of the chain 8 places ahead
- **D** `folly-058`: 8 chains in turns, one node of each; the next node is requested when a node is left. Not if the nodes must be visited chain by chain.
- **E** `folly-058`: 32 chains in turns. Not if the nodes must be visited chain by chain.
- **F** `pcsx2-289`: the entries of a bucket lie in one array that ends with an entry whose key is 0. Needs a storage order of its own.

## Go straight to

- size: 4,096 nodes; shape: 1 for each bucket: **E** (`folly-058`). Gain over A 1.38-2.6x, B 1.27-2.6x, C 1.70-3.6x, D 1.09-1.46x, F 1.40-2.7x.
  - If the nodes must be visited chain by chain: **A**. Gain over B 0.92-0.99x, C 1.23-1.43x, F 0.98-1.04x.
- size: 4,096 nodes; shape: 4 for each bucket: **E** (`folly-058`). Gain over A 1.11-2.6x, B 1.03-2.7x, C 1.03-2.8x, D 1.01-2.0x, F 1.01-1.69x.
  - If the nodes must be visited chain by chain: **F** (`pcsx2-289`). Gain over A 1.09-1.61x, B 1.02-1.62x, C 1.01-1.72x.
    - If the storage order is given: **A**. Gain over B 0.93-1.04x, C 0.93-1.07x.
- size: 65,536 nodes; shape: 1 for each bucket: **E** (`folly-058`). Gain over A 2.3-2.9x, B 1.84-2.7x, C 1.71-3.2x, D 1.22-1.59x, F 1.34-2.1x.
  - If the nodes must be visited chain by chain: **F** (`pcsx2-289`). Gain over A 1.38-1.75x, B 1.31-1.39x, C 1.25-1.52x.
    - If the storage order is given: **B** (`redis-136`). Gain over A 1.05-1.26x, C 0.90-1.16x. Slower than C in "65536 nodes, 1 per bucket, long visit" (compiled for plain x86-64).
- size: 65,536 nodes; shape: 4 for each bucket: **F** (`pcsx2-289`). Gain over A 2.8-4.7x, B 2.2-4.9x, C 2.0-4.4x, D 1.08-2.9x, E 1.09-1.64x.
  - If the storage order is given: **E** (`folly-058`). Gain over A 2.5-3.1x, B 2.0-3.2x, C 1.84-2.9x, D 0.99-1.81x.
    - If the nodes must be visited chain by chain: **C** (`redis-137`). Gain over A 1.05-1.37x, B 1.09-1.11x.
- size: 4 million nodes: **F** (`pcsx2-289`). Gain over A 2.8-17x, B 2.9-13x, C 2.4-9.5x, D 3.1-8.9x, E 1.87-5.0x.
  - If the storage order is given: **E** (`folly-058`). Gain over A 1.31-7.3x, B 1.37-5.6x, C 1.14-4.1x, D 1.44-2.1x.
    - If the nodes must be visited chain by chain: **C** (`redis-137`). Gain over A 1.14-2.5x, B 1.20-2.2x.
- Anything else: **C** (`redis-137`), the best over all measured cases without special needs. Gain over A 0.70-2.5x. Slower than A in "4096 nodes, 1 per bucket, short visit" (compiled with AVX-512).

## Notes

- See the path `walk-a-table-of-cache-line-buckets` if a bucket holds several pointers side by side.
- F: 0 cannot be a key, and an array has no room for a later entry unless places are left free. Its entries have 16 bytes, the nodes 64.
- B alone gained at most 1.3 times.
