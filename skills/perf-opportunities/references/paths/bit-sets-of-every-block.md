# Bit sets of every block

Problem: Give every block of a program three sets of bits of one size, all cleared.

## Versions

- **A**: three allocations for each block
- **B** `sqlite-069`: one allocation for each block, cut into its three sets
- **C** `jpegturbo-072`: chunks of up to 64 KB, each with the sets of many blocks, and a list of addresses
- **D** `jpegturbo-072`: one allocation for all sets; the place is worked out from the number of the block
- **E** `jpegturbo-072`: one allocation for all sets; three addresses are kept for each block

## Go straight to

- size: up to about 1 MB for all sets; shape: sets of up to 16 words: **D** (`jpegturbo-072`). Gain over A 6.4-17x, B 2.7-5.9x, C 0.76-1.70x, E 0.91-1.44x. Slower than C in "20000 blocks, 2 words, used" (compiled with AVX-512).
- size: up to about 1 MB for all sets; shape: sets of about 100 words:
  - Compiled for plain x86-64: **D** (`jpegturbo-072`). Gain over A 3.1x, B 1.60x, C 1.11x, E 1.09x.
  - Compiled with AVX-512 allowed: **B** (`sqlite-069`). Gain over A 1.87x, C 3.5x, D 3.2x, E 3.3x.
- size: more than 1 MB for all sets: **C** (`jpegturbo-072`). Gain over A 1.34-8.1x, B 1.27-3.3x, D 2.7-6.6x, E 2.8-6.7x.
- use: the number of calls of the allocator counts (fewest calls): **D** (`jpegturbo-072`). Gain over A 61-60000x, B 21-20000x, C 3.0-120x, E 2.0x.
- Anything else: **C** (`jpegturbo-072`), the best over all measured cases without special needs.

## Notes

- Above about 1 MB the allocator of Windows gives fresh pages for each block of memory, and their first use costs more than the calls that are saved; chunks stay below that. Measure this again on other systems.
- C, D and E can give the sets back only all together, or a chunk at a time.
- Test the product of blocks, sets and words for overflow before one large allocation.
