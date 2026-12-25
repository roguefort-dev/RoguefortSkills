# Bit sets of every block

Problem: Give every block of a program three sets of bits of one size, all cleared.

Search words: allocator, dataflow, liveness

## Versions

- **A**: three allocations for each block
- **B** `sqlite-069`: one allocation for each block, cut into its three sets
- **C** `jpegturbo-072`: chunks of up to 64 KB, each with the sets of many blocks, and a list of addresses
- **D** `jpegturbo-072`: one allocation for all sets; the place is worked out from the number of the block
- **E** `jpegturbo-072`: one allocation for all sets; three addresses are kept for each block

## Go straight to

- size: up to about 1 MB for all sets; shape: sets of up to 16 words: **D** (`jpegturbo-072`). Gain over A 6.0-19x, B 2.7-6.3x, C 0.78-1.39x, E 0.95-1.50x. Slower than C in "20000 blocks, 2 words, used" (compiled for plain x86-64).
- size: up to about 1 MB for all sets; shape: sets of about 100 words: **D** (`jpegturbo-072`). Gain over A 3.3-4.7x, B 1.52-1.77x, C 1.09-1.26x, E 1.00-1.05x.
- size: more than 1 MB for all sets: **C** (`jpegturbo-072`). Gain over A 2.8-8.8x, B 1.74-3.5x, D 2.8-7.3x, E 2.7-7.4x.
- use: the number of calls of the allocator counts (fewest calls): **D** (`jpegturbo-072`). Gain over A 61-60000x, B 21-20000x, C 3.0-120x, E 2.0x.
- Anything else: **C** (`jpegturbo-072`), the best over all measured cases without special needs. Gain over A 2.8-17x.

## Notes

- Above about 1 MB the allocator of Windows gives fresh pages for each block of memory, and their first use costs more than the calls that are saved; chunks mostly stay below that. Measure this again on other systems.
- From some tens of KB on, the allocator of Windows can also give pages back at each free and fetch them again at the next allocation: in 3 of 48 runs C, D and E then took about 250 instead of 40 to 50 ns for each block (20 blocks, 100 words). Keep the memory and clear it if the sets are made again and again.
- C, D and E can give the sets back only all together, or a chunk at a time.
- Test the product of blocks, sets and words for overflow before one large allocation.
