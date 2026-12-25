# Tree of boxes built once

Problem: Build a tree over a list of boxes that is complete, and find all boxes that meet a window.

Search words: r-tree, hilbert, bulk loading, spatial index, implicit

## Versions

- **A**: every node is an object of its own with a list of its children; the levels are built one after the other
- **B** `pebble-053` + `duckdb-079`: all nodes stand in one array that grows, and refer to each other by 32-bit numbers
- **C** `skia-100`: the nodes are counted first; one array has room for all of them, and the place of the children follows from the place of the node
- **D** `duckdb-019` + `skia-100`: the boxes are sorted into strips first, by one direction and then by the other; then the tree is built as in C. Not if the boxes must be found in the order of the list.

## Go straight to

- use: the time for building counts: **C** (`skia-100`). Gain over A 5.8-69x, B 1.67-3.1x, D 3.1-30x.
- use: many queries; shape: neighbours in the list lie near each other, as in drawing order, or there are only about 20 boxes: **B** (`pebble-053` + `duckdb-079`). Gain over A 0.90-2.0x, C 1.02-1.33x, D 0.83-1.06x. Slower than D in "50000 boxes, drawing order, query, ns per query" (compiled for plain x86-64).
- use: many queries; shape: the list is in any order; size: about 1,000 boxes or more: **D** (`duckdb-019` + `skia-100`). Gain over A 7.4-48x, B 4.3-17x, C 5.2-20x.
  - If the boxes must be found in the order of the list: **B** (`pebble-053` + `duckdb-079`). Gain over A 1.72-2.9x, C 1.17-1.23x.
- Anything else: **C** (`skia-100`), the best over all measured cases without special needs. Gain over A 0.83-69x. Slower than A in "20 boxes, drawing order, query, ns per query" (compiled with AVX-512).

## Notes

- Each node has six children. A query looked for a window with about 1% of the area.
- If the list is in any order, sorting first pays after some tens of queries. In drawing order it needs more than 1,500 queries with 50,000 boxes.
- C and D are for lists that are complete: a single box cannot be added later without a new build.
- Not exactly the same result: within the order of the boxes that are found.
