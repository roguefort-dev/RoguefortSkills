# Free blocks in an order nobody can guess

Problem: Link the free blocks of a memory region in an order that an attacker cannot foresee.

Search words: freelist, hardening, random number

## Versions

- **A**: a full shuffle of all blocks
- **B** `mimalloc-025`: 64 streams, each walked in order; a random number picks the stream of the next block. Not if a chance of 1 in 64 to guess the next block is too high.
- **C** `mimalloc-025`: the same with 4 streams. Not if a chance of 1 in 4 to guess the next block is too high.
- **D** `highway-013`: the next block is (block + step) modulo the number of blocks, with a random start and a random step. Not if somebody who knows two neighbours of the list must not know the whole order.

## Go straight to

- size: 64 blocks of 64 bytes: **D** (`highway-013`). Gain over A 1.40-1.41x, B 2.2x, C 1.15-1.16x.
  - If somebody who knows two neighbours of the list must not know the whole order: **C** (`mimalloc-025`). Gain over A 1.22x, B 1.88x.
    - If a chance of 1 in 4 to guess the next block is too high: **A**. Gain over B 1.54-1.55x.
- size: 1,024 blocks or more: **C** (`mimalloc-025`). Gain over A 2.0-19x, B 1.60-5.4x, D 1.33-10x.
  - If a chance of 1 in 4 to guess the next block is too high: **B** (`mimalloc-025`). Gain over A 1.07-3.5x, D 0.71-1.89x. Slower than D in "1024 blocks of 64 bytes, 64 KB: link and take all" (compiled for plain x86-64).
    - If a chance of 1 in 64 to guess the next block is too high: **D** (`highway-013`). Gain over A 1.35-1.88x.
      - If somebody who knows two neighbours of the list must not know the whole order: **A**.
- Anything else: **A**, the best over all measured cases without special needs.

## Notes

- With 64 blocks the 64 streams are only 32 of two blocks.
- The step in D must have no common factor with the number of blocks.
- The shuffle needs a list of all blocks, 4 bytes for each.
- Against an attacker the random numbers must be secret and hard to work out from earlier ones. The program uses a fast generator that is not.
- Not exactly the same result: within the protection: see the conditions of each version.
