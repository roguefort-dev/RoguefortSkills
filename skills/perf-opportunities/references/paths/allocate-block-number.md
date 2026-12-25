# Allocate block number

Problem: Give out the lowest free number from a bitmap of free blocks, and take numbers back in any order.

Search words: bit scan, ctz, find first set

## Versions

- **A**: the bitmap is searched from its first word every time for a word that is not zero
- **B**: the lowest word that may have a free block is remembered; a returned number moves it down
- **C** `tigerbeetle-130`: a second bitmap has one bit for each group of 8 words
- **D** `jemalloc-002`: a bit for each word on every level, up to a level of a single word

## Go straight to

- size: up to some 100,000 blocks, or millions of which few are free: **D** (`jemalloc-002`). Gain over A 1.76-77x, B 1.13-46x, C 0.99-1.76x.
- size: millions of blocks; hits: about half of them free: **B**. Gain over A 7.7-9.9x, C 1.93-2.8x, D 2.1-2.9x.
- Anything else: **D** (`jemalloc-002`), the best over all measured cases without special needs. Gain over A 1.76-77x.

## Notes

- See the path `any-free-block-number` if any free number will do.
- See the path `run-of-free-units-in-a-map` if several units in a row are wanted.
- When all blocks are taken, nothing is found: test for it first. B and D as measured would run past the end or give a number that does not exist.
- With several threads the levels must be changed under one lock, or a summary bit can be wrong for a moment.
