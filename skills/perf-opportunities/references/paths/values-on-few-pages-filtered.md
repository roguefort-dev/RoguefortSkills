# Values on few pages filtered

Problem: Keep those addresses of a list that lie on a marked page.

Search words: page fault, write tracking, watch

## Versions

- **A**: the header of the page is read for each address
- **B** `duckdb-094`: the last page that was not marked is remembered and passed over
- **C** `duckdb-094`: the last page and its answer are remembered
- **D** `jemalloc-006`: a table of 64 pages with their answers
- **E** `sqlite-061`: one bit for each page number in one small map. Not if nobody can keep the map right when a page changes.

## Go straight to

- size: a few dozen pages; order: up to 6 addresses in a row on the same page: **E** (`sqlite-061`). Gain over A 1.00-2.5x, B 0.81-3.3x, C 1.44-2.8x, D 1.06-1.67x. Slower than B in "30 pages, 6 in a row, 2% young" (compiled with AVX-512).
  - If nobody can keep the map right when a page changes: **A**. Gain over B 0.74-1.53x, C 0.83-1.92x, D 0.60-1.48x. Slower than B in "30 pages, 1 in a row, 50% young" (compiled with AVX-512), C in "30 pages, 1 in a row, 50% young" (compiled for plain x86-64), D in "30 pages, 1 in a row, 50% young" (compiled with AVX-512).
- size: tens of thousands of pages; order: up to 6 addresses in a row on the same page: **E** (`sqlite-061`). Gain over A 1.45-2.6x, B 1.59-2.9x, C 1.55-2.8x, D 1.73-3.6x.
  - If nobody can keep the map right when a page changes: **A**. Gain over B 0.84-1.19x, C 1.01-1.46x, D 1.17-1.63x. Slower than B in "30,000 pages, 6 in a row, 2% young" (compiled with AVX-512).
- size: tens of thousands of pages; order: about 100 addresses in a row on the same page: **B** (`duckdb-094`). Gain over A 1.02-1.44x, C 0.99-1.82x, D 1.20-1.91x, E 0.84-1.13x. Slower than E in "30,000 pages, 100 in a row, 50% young" (compiled for plain x86-64).
- size: a few dozen pages; order: about 100 addresses in a row on the same page: **B** (`duckdb-094`). Gain over A 1.13-1.46x, C 1.12-2.2x, D 1.31-2.2x, E 1.11-1.44x.
- Anything else: **A**, the best over all measured cases without special needs.

## Notes

- See the path `state-machines-over-a-text` if most of the work can be passed over by the kind of the item.
- See the path `class-of-an-item-asked-again` if the class of an item must be computed and not read.
- The versions that remember need that no page changes its mark during the walk.
- To remember the last unmarked page was ahead of the map with a few dozen pages and about 100 addresses in a row on the same page, and with hardly any marked page also from 6 in a row on. With tens of thousands of pages it was ahead only with 100 in a row and hardly any marked page.
- With another page at each address, a few dozen pages and half of them marked, the times of the versions that remember the last page changed much from run to run. The map was ahead in each.
