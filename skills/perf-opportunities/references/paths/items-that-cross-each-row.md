# Items that cross each row

Problem: Visit, for every row of an image, the items that reach into this row.

Search words: scanline, bucket, sweep, active edge, sprite

## Versions

- **A**: the items sorted by first row; each row goes through the sorted list from its start until an item begins later
- **B**: each row tests all items. Not if the items of a row must be visited in the order of their first rows.
- **C** `kafka-011`: the items sorted by first row, and a list of active items that is packed at each row
- **D** `brotli-002`: a linked list of items for each first row instead of the sort, and the list of active items
- **E** `brotli-002` + `entt-002`: the linked lists; the active list holds copies of the items and is read from its end, so that a finished item is replaced by the last one. Not if the items of a row must be visited in the order of their first rows.
- **F**: a counting sort by first row, and a list of active items
- **G** `harfbuzz-144`: a list for each row of all items that reach into it, made beforehand. Not if the items of a row must be visited in the order of their first rows.
- **H**: no list by rows: each item is followed through its own rows. Not if the items of a row must be visited in the order of their first rows. Not if a row must be finished before the next one begins.

## Go straight to

- shape: items of a few rows: **H**. Gain over A 8.0-178x, B 24-510x, C 4.4-15x, D 2.4-9.0x, E 2.5-8.6x, F 2.3-10x, G 2.9-9.5x.
  - If the items of a row must be visited in the order of their first rows: **D** (`brotli-002`). Gain over A 2.8-21x, C 1.46-2.2x, F 0.95-1.14x.
- shape: items over a tenth of the rows or more: **H**. Gain over A 1.99-36x, B 1.82-43x, C 2.2-17x, D 2.1-17x, E 1.55-12x, F 2.0-19x, G 2.3-19x.
  - If the items of a row must be visited in the order of their first rows: **D** (`brotli-002`). Gain over A 0.69-3.0x, C 0.93-1.48x, F 0.95-1.35x. Slower than A in "100 rows, 8 items over half of the rows, each visit adds to 16 cells, ns per row" (compiled with AVX-512).
- Anything else: **D** (`brotli-002`), the best over all measured cases without special needs. Gain over A 0.69-21x. Slower than A in "100 rows, 8 items over half of the rows, each visit adds to 16 cells, ns per row" (compiled with AVX-512).

## Notes

- See the path `items-that-cover-a-row` if rows are asked in any order, or the items must come in the order of their numbers.
- See the path `segments-that-cross` if the crossings between the segments are wanted.
- Items with the same first row come in any order in A and C, in reversed order in D, and in their old order in F. B and G keep the old order for all items of a row.
- Cut the items to the rows of the image first. D to G use the rows as places in a table, and H also visits rows outside the image.
- A visit was one sum here, or an addition to 16 cells of the row. The largest gains of H belong to the sum, which the compiler turns into vector code.
- Not exactly the same result: within the order in which the items of a row are visited.
