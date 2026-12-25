# Set of texts behind pointers

Problem: A set of texts that lie elsewhere, each behind a pointer with its length in front; ask whether a text is in the set.

Search words: hash table, inline length, tag, fingerprint, pointer chasing

## Versions

- **A**: a chain for each bucket, a node from the allocator for each text
- **B**: chains, all nodes in one array, linked by their numbers
- **C** `duckdb-007`: the last link of a chain is the pointer to the text itself, without a node; a bit of the link tells the two forms apart
- **D** `duckdb-007`: the same, with 16 bits of the hash in the upper bits of the pointer. Not if the upper 16 bits of a pointer are not free.
- **E** `duckdb-007` + `dragonfly-057`: the same, and a text goes into an empty neighbour bucket before a node is made. Not if the upper 16 bits of a pointer are not free.
- **F** `dragonfly-003`: 8 slots from the home slot on are compared at once by the hash bits in the pointers; empty slots do not end the search, a small second table takes what finds no room. Not if the upper 16 bits of a pointer are not free.
- **G** `duckdb-007`: slots with pointer and 16 hash bits, tried one after the other up to an empty one; at most half full. Not if the upper 16 bits of a pointer are not free.
- **H** `duckdb-007`: the same, up to 3/4 full. Not if the upper 16 bits of a pointer are not free.
- **I** `duckdb-060`: each slot holds the length, the first 7 bytes and the pointer; at most half full
- **J** `abseil-081`: a byte of the hash for each slot in a row of its own, 16 compared at once
- **K** `valkey-071`: a bucket is one cache line with 7 pointers, a byte of the hash for each and a mask of the used ones; full lines link to a further one
- **L** `valkey-071`: the same, with enough buckets for at most 4 texts in each on average

## Go straight to

- use: look-ups count: **L** (`valkey-071`). Gain over A 1.69-2.8x, B 1.36-2.5x, C 1.68-2.7x, D 1.46-2.6x, E 1.37-3.5x, F 0.97-1.41x, G 0.99-2.2x, H 0.96-3.4x, I 1.04-2.3x, J 0.82-1.59x, K 0.90-1.64x. Slower than J in "100000 texts, random starts, found" (compiled for plain x86-64).
- use: building and freeing the set counts; size: up to a few thousand texts: **G** (`duckdb-007`). Gain over A 10-11x, B 1.37x, C 3.9-4.3x, D 4.0-4.2x, E 2.4x, F 1.21-1.22x, H 1.13-1.17x, I 1.20-1.23x, J 1.85-2.1x, K 1.72-1.76x, L 1.85-3.4x.
  - If the upper 16 bits of a pointer are not free: **I** (`duckdb-060`). Gain over A 8.5-9.2x, B 1.11-1.15x, C 3.2-3.6x, J 1.55-1.70x, K 1.43-1.44x, L 1.50-2.9x.
- use: building and freeing the set counts; size: about 100,000 texts: **B**. Gain over A 4.3-5.1x, C 1.94-2.3x, D 2.1-2.3x, E 1.69-1.79x, F 1.38-1.48x, G 1.24-1.35x, H 1.22-1.32x, I 1.13-1.24x, J 1.31-1.47x, K 1.11-1.26x, L 1.69-1.91x.
- Anything else: **L** (`valkey-071`), the best over all measured cases without special needs. Gain over A 1.69-5.7x.

## Notes

- See the path `short-text-keys-in-a-table` if each different text gets a number and its hash may be kept.
- The table of H, when it is nearly 3/4 full, takes the least memory for each text, that of J and K not much more; A and I take the most.
- These hashes have no secret start value: if strangers choose the texts, they can make all of them collide.
- The hash and the comparison of all versions were made for texts of 8 to 32 bytes: longer and shorter texts need others. I also has only one byte for the length, and an empty text looks like an empty slot.
- Only J tests while building whether a text is already there; the others were given different texts and need a look-up first if texts can come twice.
- G, H, I and the second table of F need at least one empty slot, or the search for an absent text never ends.
