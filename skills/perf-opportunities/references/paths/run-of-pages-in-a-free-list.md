# Run of pages in a free list

Problem: Find n free pages in a row in the free lists of a file, or let the file grow.

Search words: freelist, page allocator, span, best fit

## Versions

- **A**: list after list is read and joined until a run is found, however many there are; neighbours are counted one by one
- **B** `lmdb-005`: the same, but only the entries i and i + n - 1 are compared: a run if they differ by n - 1
- **C** `lmdb-005`: one more list is read for a request; then the file grows. Not if the file must not become larger than needed, which was up to an eighth after 800 requests.
- **D** `lmdb-005`: at most 60 more lists are read for a request
- **E** `lmdb-048` + `lmdb-005`: at most 20 more lists for each page of the request
- **F** `lmdb-048` + `lmdb-005`: at most 60 more lists for each page of the request

## Go straight to

- size: all requests want one page: **A**. Gain over B 0.94-1.12x, C 0.95-1.09x, D 0.93-1.07x, E 1.04-1.18x, F 0.95-1.10x.
- shape: requests for several pages, and runs that are long enough are free: **C** (`lmdb-005`). Gain over A 1.12-2.7x, B 0.86-2.3x, D 0.95-2.3x, E 0.93-2.3x, F 0.84-2.3x. Slower than B in "items of 1 to 4 pages, 80 requests after a large delete" (compiled with AVX-512), F in "items of 1 to 4 pages, 80 requests after a large delete" (compiled for plain x86-64).
  - If the file must not become larger than needed, which was up to an eighth after 800 requests: **B** (`lmdb-005`). Gain over A 1.05-1.32x, D 1.00-1.12x, E 1.00-1.10x, F 0.95-1.01x.
- shape: some requests want more pages in a row than are free anywhere: **C** (`lmdb-005`). Gain over A 2137-12792x, B 1736-11480x, D 9.8-1001x, E 760-6864x, F 1700-11433x.
  - If the file must not become larger than needed, which was up to an eighth after 800 requests: **D** (`lmdb-005`). Gain over A 2.2-1298x, B 1.91-1124x, E 1.73-672x, F 1.87-1119x.
- use: the lists lie on a disk, and the number read counts (fewest lists): **C** (`lmdb-005`). Gain over A 1.00-148x, B 1.00-148x, D 1.00-19x, E 1.00-108x, F 1.00-148x.
  - If the file must not become larger than needed, which was up to an eighth after 800 requests: **D** (`lmdb-005`). Gain over A 1.00-37x, B 1.00-37x, E 1.00-27x, F 1.00-37x.
- use: the slowest request counts (fewest lists): **C** (`lmdb-005`). Gain over A 1.00-4992x, B 1.00-4992x, D 1.00-60x, E 1.00-2000x, F 1.00-4992x.
  - If the file must not become larger than needed, which was up to an eighth after 800 requests: **D** (`lmdb-005`). Gain over A 1.00-83x, B 1.00-83x, E 1.00-33x, F 1.00-83x.
- use: the size of the file counts (fewest pages): **A**. Gain over B 1.00x, C 1.00-1.12x, D 1.00-1.01x, E 1.00x, F 1.00x.
- Anything else: **D** (`lmdb-005`), the best over all measured cases without special needs. Gain over A 0.94-1298x.

## Notes

- See the path `run-of-free-units-in-a-map` if the free pages are kept as bits.
- See the path `run-of-numbers-in-a-sorted-list` if all free numbers lie in one sorted list.
- The lists lay in memory. On a disk each list is at least one read.
- Where enough free runs exist, the limits of D to F were never reached, and all three did what B does.
- A limit that grows with the request (E and F) does not help a large request that cannot be met: it still reads thousands of lists. Ask first whether a run of that length can exist, or take D.
- With D the file became at most a fiftieth larger than without a limit.
- Not exactly the same result: within the choice of the place: versions with a limit let the file grow sooner.
