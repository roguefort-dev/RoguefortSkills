# Lines to be changed

Problem: Read and change records that lie scattered in memory, in an order that is known in advance.

Search words: cache miss, non-temporal

## Versions

- **A**: no prefetch
- **B** `ffmpeg-094`: the record 8 steps ahead is prefetched for reading
- **C** `embree-034` + `ffmpeg-094`: the record 8 steps ahead is prefetched for writing

## Go straight to

- threads: 1; size: all records in the cache: **A**. Gain over B 1.15-1.19x, C 1.22-1.24x.
- threads: 1; size: more records than the cache holds: **B** (`ffmpeg-094`). Gain over A 1.09-1.15x, C 1.03-1.06x.
- threads: 4 or more that change the same records in turn; size: all records in the caches: **C** (`embree-034` + `ffmpeg-094`). Gain over A 1.29-2.7x, B 1.08-1.56x.
- threads: 4 or more that change the same records in turn; size: more records than the caches hold: **B** (`ffmpeg-094`). Gain over A 1.07-1.15x, C 1.02-1.05x.
- Anything else: **C** (`embree-034` + `ffmpeg-094`), the best over all measured cases without special needs. Gain over A 0.81-2.7x. Slower than A in "1 threads, 2000 nodes, ns per node" (compiled with AVX-512).

## Notes

- See the path `table-slot-known-before-the-work` if one slot is read after some work and its number is known before.
