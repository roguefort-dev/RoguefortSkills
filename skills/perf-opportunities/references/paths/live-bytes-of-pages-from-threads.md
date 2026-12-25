# Live bytes of pages from threads

Problem: Threads that find live objects add the size of each one to a counter of its page.

Search words: garbage collector, per-thread, mark, live bytes

## Versions

- **A**: an atomic addition for each object
- **B** `duckdb-094`: page and sum of the last objects are kept; an atomic addition only when the page changes
- **C** `v8-174`: a small table in each thread collects the sums of 64 pages; an entry that is pushed out is added to its page
- **D** `v8-174`: the same with 1,024 entries
- **E** `haproxy-103`: a counter for every page in each thread, added up at the end. Takes more memory.

## Go straight to

- threads: 1; shape: neighbouring objects lie on different pages; size: up to a few thousand pages: **E** (`haproxy-103`). Gain over A 4.3-5.3x, B 4.1-4.6x, C 1.45-4.8x, D 1.48-4.5x.
  - If memory is tight: **D** (`v8-174`). Gain over A 0.96-3.6x, B 0.91-3.1x, C 0.98-1.09x.
- threads: 1; shape: neighbouring objects lie on different pages; size: about 100,000 pages: **C** (`v8-174`). Gain over A 1.10-1.11x, B 1.05-1.08x, D 1.42-1.44x, E 1.09-1.11x.
- threads: 1; shape: about a dozen objects in a row on one page: **B** (`duckdb-094`). Gain over A 2.3-3.2x, C 1.34-1.70x, D 1.37-1.82x, E 0.97-2.4x.
- threads: 4 or more; size: up to a few thousand pages: **E** (`haproxy-103`). Gain over A 4.0-152x, B 0.98-147x, C 1.26-7.2x, D 1.27-3.2x.
  - If memory is tight: **D** (`v8-174`). Gain over A 2.5-103x, B 0.68-99x, C 0.96-2.4x. Slower than B in "3,000 pages, about 12 in a row, 4 threads" (compiled for plain x86-64).
- threads: 4 or more; size: about 100,000 pages; shape: neighbouring objects lie on different pages: **E** (`haproxy-103`). Gain over A 2.3-3.4x, B 2.1-3.3x, C 1.03-1.91x, D 1.03-1.27x.
  - If memory is tight: **D** (`v8-174`). Gain over A 2.1-3.2x, B 1.93-3.2x, C 0.92-1.85x.
- threads: 4 or more; size: about 100,000 pages; shape: about a dozen objects in a row on one page: **B** (`duckdb-094`). Gain over A 1.99-3.7x, C 1.37-1.66x, D 1.12-1.73x, E 1.31-2.2x.
- Anything else: **D** (`v8-174`), the best over all measured cases without special needs. Gain over A 0.77-103x. Slower than A in "100,000 pages, 1 in a row, 1 threads" (compiled with AVX-512).

## Notes

- In all versions but A the counters are right only after each thread has written out what it kept.
- The counters of two threads must not share a cache line.
