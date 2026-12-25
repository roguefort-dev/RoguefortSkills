# Items that cover a row

Problem: List the items whose range of rows covers a given row, in the order of the items.

Search words: interval, sweep, line table, linked list

## Versions

- **A**: every item is tested for each row
- **B** `libjxl-009`: an interval tree: items that cross the middle row are in a node, sorted by start and by end, the others in two subtrees
- **C** `harfbuzz-144`: a list for every row, made beforehand by a counting pass. Takes more memory.
- **D** `ppsspp-259`: items sorted by start; a search goes back by the longest short item, and the few long ones are in a list of their own
- **E** `kafka-011` + `brotli-002`: a list of active items: an item enters at its first row and leaves after its last. Not if rows are not asked one after the other from the first to the last.

## Go straight to

- order: rows are asked in any order; size: thousands of rows: **C** (`harfbuzz-144`). Gain over A 6.0-880x, B 6.2-39x, D 5.5-54x.
  - If memory is tight: **B** (`libjxl-009`). Gain over A 0.95-35x, D 0.69-2.0x. Slower than D in "100 items, short items, rows in any order: ns per query" (compiled with AVX-512).
- order: rows are asked in any order; size: a million rows; shape: few items are long: **B** (`libjxl-009`). Gain over A 7.5-9.0x, D 1.24-1.30x.
- order: rows are asked in any order; size: a million rows; shape: many items are long: **A**. Gain over B 1.19-1.52x, D 1.57-1.87x.
- order: all rows are asked in order, the time to build counts: **E** (`kafka-011` + `brotli-002`). Gain over A 2.3-43x, B 3.6-12x, C 0.49-3.1x, D 3.3-11x. Slower than C in "5000 items, short items, build and all rows in order: ns per row" (compiled with AVX-512).
  - If rows are not asked one after the other from the first to the last: **C** (`harfbuzz-144`). Gain over A 1.17-87x, B 1.96-10x, D 2.2-7.0x.
    - If memory is tight: **D** (`ppsspp-259`). Gain over A 0.48-12x, B 0.78-1.56x. Slower than A in "1000 items, half are long, build and all rows in order: ns per row" (compiled for plain x86-64), B in "1000 items, half are long, build and all rows in order: ns per row" (compiled with AVX-512).
- use: memory counts (fewest numbers): **B** (`libjxl-009`). Gain over C 29-6365x.
- Anything else: **B** (`libjxl-009`), the best over all measured cases without special needs. Gain over A 0.55-35x. Slower than A in "1000 items, half are long, build and all rows in order: ns per row" (compiled for plain x86-64).

## Notes

- See the path `items-that-cross-each-row` if all rows are visited in order and the order of the items in a row does not matter.
- With a million rows and long items C stores a number for each row of each item. It was not measured there.
- For rows in any order, the time to make the tree, the lists or the sorted starts is not in the figures.
- C needs items that lie inside the first and last row. Cut them to these rows first.
