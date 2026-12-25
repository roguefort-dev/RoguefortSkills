# Free blocks just below a common size

Problem: A heap looks for a free block that is large enough among free blocks of all sizes, while blocks are taken and given back.

Search words: allocator, size class, best fit, first fit, segregated list

## Versions

- **A**: one list of all free blocks, searched to its end for the smallest one that fits
- **B**: one list, the first block that fits is taken
- **C**: a list for each class of sizes, each class four times as large as the one before; a common size such as 4,096 is the largest size of its class
- **D** `dpdk-101`: the same classes, but a common size is the smallest size of its class, so every block in the list fits
- **E** `jemalloc-001` + `jemalloc-044`: four classes for each doubling, one bit for each list that is not empty; the search begins with the first class whose blocks all fit

## Go straight to

- size: about 100 blocks in use; shape: most requests have one common size, or all: **D** (`dpdk-101`). Gain over A 5.9-11x, B 3.6-6.0x, C 6.2-7.5x, E 1.08-1.20x.
- size: about 100 blocks in use; shape: many different sizes: **B**. Gain over A 2.7-3.3x, C 1.29-1.39x, D 1.04-1.23x, E 1.15-1.28x.
- size: thousands of blocks in use; shape: most requests have one common size, or all: **D** (`dpdk-101`). Gain over A 60-200x, B 56-63x, C 60-132x, E 0.89-0.99x. Slower than E in "2000 blocks held, 4,096 bytes at multiples of 4,096, and 30% small ones" (compiled with AVX-512).
- size: thousands of blocks in use; shape: many different sizes: **E** (`jemalloc-001` + `jemalloc-044`). Gain over A 24-36x, B 12-16x, C 4.3-10x, D 2.9-4.3x.
- Anything else: **E** (`jemalloc-001` + `jemalloc-044`), the best over all measured cases without special needs. Gain over A 2.3-224x.

## Notes

- See the path `next-size-class-with-a-free-block` if all blocks of a list have the same size and only the next filled list is wanted.
- See the path `buffers-of-mixed-sizes` if whole buffers are kept in pools and never cut or joined.
- The search must count what the block really needs: with a header or an alignment in the request, a block of exactly the common size can still be too small.
- Memory: with many sizes B stretched the used region most; D and E stayed closer to A, E closest.
- Not exactly the same result: within which free block is taken, and so within the memory that is lost between blocks.
