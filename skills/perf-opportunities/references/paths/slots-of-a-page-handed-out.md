# Slots of a page handed out

Problem: Hand out the free slots of a page one after the other; a bitmap from the last clean-up says which slots are in use.

Search words: ctz, slab, span, allocator

## Versions

- **A**: the marks are tested one after the other, from the slot that was given out last
- **B** `croaring-031`: the rest of the current word, inverted, is kept beside the page; its lowest set bit is the next slot
- **C** `jemalloc-002`: a bitmap of the free slots; the lowest set bit of its current word is the next slot and is cleared there
- **D** `jemalloc-003`: all free slots of a word are written into a small array at once and taken from it
- **E** `jemalloc-047`: all free slots of the page are written into a stack when the page is begun
- **F** `haproxy-059` + `jolt-053`: when the page is begun, each free slot gets the address of the next one, and taking a slot follows this list. Not if free slots may not be written or are smaller than a pointer.

## Go straight to

- rate: up to half of the slots are free: **C** (`jemalloc-002`). Gain over A 1.15-3.3x, B 0.97-1.13x, D 1.03-1.37x, E 0.90-1.21x, F 0.86-1.13x. Slower than E in "in cache, 5% free, single" (compiled for plain x86-64), F in "in cache, 5% free, single" (compiled with AVX-512).
- rate: nearly all slots are free: **A**. Gain over B 0.96-1.13x, C 0.98-1.06x, D 1.06-1.11x, E 1.19-1.20x, F 1.00-1.18x.
- Anything else: **C** (`jemalloc-002`), the best over all measured cases without special needs. Gain over A 0.95-3.3x.

## Notes

- See the path `filled-slots-in-table-order` if all marked slots are visited in one go.
- All versions work on the marks as they were when the page was begun. A slot that becomes free later is found only after the next clean-up.
- Measured with pages of 512 slots of 16 to 256 bytes, eight kinds in turn, one thread. The preparation of each new page is part of the times.
