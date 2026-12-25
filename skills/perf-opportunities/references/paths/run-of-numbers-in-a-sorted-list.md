# Run of numbers in a sorted list

Problem: Find the first n numbers that follow each other without a gap in a sorted list without repeats.

Search words: consecutive, free list, page allocator, contiguous

## Versions

- **A**: a loop counts the length of the run and starts again at each gap
- **B** `lmdb-005`: the numbers at i and i + n - 1 are compared, with a plain index: no gap if they differ by n - 1
- **C** `lmdb-005`: the same over two slices of equal length, 32 places at a time without a branch for each
- **D** `mimalloc-004`: the same comparison; if it fails, a walk back from the far end finds the last gap, and the search goes on behind it

## Go straight to

- size: runs of 2 to about 8: **C** (`lmdb-005`). Gain over A 1.42-4.2x, B 1.29-4.2x, D 0.99-7.9x.
- size: runs of about 64; shape: a gap after nearly every number: **D** (`mimalloc-004`). Gain over A 7.4-17x, B 5.3-17x, C 2.7-7.9x.
- size: runs of about 64; shape: many stretches nearly as long as the run: **C** (`lmdb-005`). Gain over A 2.1-4.0x, B 1.36-3.9x, D 1.39-3.1x.
- Anything else: **C** (`lmdb-005`), the best over all measured cases without special needs. Gain over A 1.42-4.2x.

## Notes

- See the path `run-of-free-units-in-a-map` if the free numbers are bits.
- See the path `run-of-pages-in-a-free-list` if the numbers lie in many lists that are read one after the other.
- The list must be sorted and must hold no number twice. B to D do not notice it if that is not so, and give a wrong place.
