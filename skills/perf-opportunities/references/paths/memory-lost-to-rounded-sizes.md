# Memory lost to rounded sizes

Problem: Choose the block sizes of an allocator, so that little is lost when a request is rounded up to the next one.

Search words: size class, fragmentation, internal fragmentation, slab

## Versions

- **A**: powers of two only
- **B** `postgresql-097`: powers of two and one block of 24 bytes
- **C** `postgresql-097`: powers of two and four sizes between them (24, 48, 96, 192)
- **D** `jemalloc-044`: two sizes in each doubling
- **E** `jemalloc-044`: four sizes in each doubling
- **F** `jemalloc-044`: four sizes in each doubling, and 24 bytes
- **G** `jemalloc-044`: eight sizes in each doubling

## Go straight to

- size: any (fewest bytes per byte): **G** (`jemalloc-044`). Gain over A 1.26-1.35x, B 1.24-1.35x, C 1.10-1.21x, D 1.09-1.15x, E 1.02-1.05x, F 1.01-1.05x. Each further size needs a free list of its own, whose blocks no other size can use.

## Notes

- See the path `size-class-of-a-request` if the block sizes are fixed and the search for the right one takes the time.
- See the path `room-behind-a-growing-array` if the lost room lies behind arrays that grow.
- Look at the sizes that the program really asks for: a single added size helps only if many requests fall just above a power of two.
- Blocks of a power of two can lie at multiples of their size; the sizes between them cannot (24 bytes: only at multiples of 8). Types that need more get another size.
- Not exactly the same result: within the unused rest behind each object: every request gets a block that is large enough.
