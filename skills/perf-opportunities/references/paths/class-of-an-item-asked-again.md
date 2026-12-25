# Class of an item asked again

Problem: Rules look at the class of the items of a sequence from several places; the class comes from the id of the item by a list of ranges.

Search words: lookup, glyph

## Versions

- **A**: a binary search in the ranges at every look
- **B** `nginx-070`: the class is kept in a spare byte of the item at the first look
- **C** `dolphin-080`: the classes of all items are stored in one pass before the rules
- **D** `jemalloc-006`: a small cache of 256 entries by the low bits of the id
- **E** `duckdb-094`: the last id and its class are kept
- **F** `duckstation-099`: a table by the high bits of the id leads to blocks by the low bits; equal blocks are stored once. Not if no table can be made ahead, because the ranges change all the time or the ids are too wide.

## Go straight to

- rate: each item is looked at once or not at all; shape: few different ids: **F** (`duckstation-099`). Gain over A 2.9-11x, B 3.1-11x, C 3.9-89x, D 1.25-3.2x, E 2.9-9.7x.
  - If no table can be made ahead, because the ranges change all the time or the ids are too wide: **D** (`jemalloc-006`). Gain over A 2.3-4.0x, B 2.3-4.1x, C 3.1-35x, E 2.3-4.0x.
- rate: each item is looked at once or not at all; shape: many different ids: **F** (`duckstation-099`). Gain over A 4.1-16x, B 4.0-15x, C 5.0-139x, D 4.4-15x, E 4.3-14x.
  - If no table can be made ahead, because the ranges change all the time or the ids are too wide: **A**. Gain over B 0.68-1.19x, C 1.07-9.5x, D 0.71-1.08x, E 0.92-1.08x. Slower than B in "600 ranges, 3000 items, scattered ids, 1 looks at each, ns per question" (compiled with AVX-512), D in "600 ranges, 3000 items, scattered ids, 1 looks at each, ns per question" (compiled with AVX-512).
- rate: 2 to 4 looks at each item; shape: few different ids: **F** (`duckstation-099`). Gain over A 2.4-11x, B 2.0-4.7x, C 1.62-3.7x, D 0.92-2.7x, E 2.2-11x.
  - If no table can be made ahead, because the ranges change all the time or the ids are too wide: **D** (`jemalloc-006`). Gain over A 2.4-5.6x, B 1.60-3.4x, C 1.09-2.9x, E 2.4-5.0x.
- rate: 2 to 4 looks at each item; shape: many different ids: **F** (`duckstation-099`). Gain over A 2.5-15x, B 1.99-5.8x, C 1.54-4.8x, D 2.1-11x, E 2.2-15x.
  - If no table can be made ahead, because the ranges change all the time or the ids are too wide: **C** (`dolphin-080`). Gain over A 1.64-3.3x, B 1.16-1.52x, D 1.27-2.8x, E 1.46-3.1x.
- rate: about 20 looks at each item: **F** (`duckstation-099`). Gain over A 5.9-20x, B 1.27-2.0x, C 0.90-1.65x, D 2.1-15x, E 6.1-19x. Slower than C in "12 ranges, 3000 items, scattered ids, 20 looks at each, ns per question" (compiled for plain x86-64).
  - If no table can be made ahead, because the ranges change all the time or the ids are too wide: **C** (`dolphin-080`). Gain over A 6.4-12x, B 1.21-1.42x, D 2.2-9.0x, E 6.7-11x.
- Anything else: **D** (`jemalloc-006`), the best over all measured cases without special needs. Gain over A 0.88-5.6x. Slower than A in "12 ranges, 3000 items, scattered ids, 20 looks at each, ns per question" (compiled with AVX-512).

## Notes

- See the path `class-of-a-character-in-any-script` for the choice of the table when the ids are characters.
- See the path `values-on-few-pages-filtered` if the answer is a mark in the header of a page.
- B and C must be told when the id of an item changes: clear its byte or store the new class.
- The mark for "not looked at yet" must not be a class, nor the empty entry of D a real id.
- F: an id behind the end of the table must be caught first; the search says "no class" for it.
- If the ranges change, D and E must forget what they hold, and the table of F must be made again.
