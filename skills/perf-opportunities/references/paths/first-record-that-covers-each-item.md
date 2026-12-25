# First record that covers each item

Problem: For each item find the first range in a list that covers it.

Search words: interval, sweep

## Versions

- **A**: each item walks the ranges from the start
- **B** `harfbuzz-025`: the open items stand in an ordered tree; each range takes out the items that it covers. Not if an item can occur twice.
- **C** `harfbuzz-025`: the open items stand in a sorted list, each with a link to the next open one; the links are shortened on the way. Not if the items do not come in rising order.
- **D** `harfbuzz-025`: one bit for each item that is still open. Not if the items do not come in rising order.
- **E** `kafka-011`: the ranges are sorted by their start; one sweep with a heap of the open ranges, smallest number on top. Not if the items do not come in rising order.
- **F** `duckdb-001`: an array with a place for every possible item, filled from the last range to the first. Not if the items are not whole numbers below a small limit.

## Go straight to

- size: up to about 1,000 items; shape: many long ranges, so that one of the first covers an item: **A**. Gain over B 3.6-9.2x, C 1.33-24x, D 2.3-42x, E 1.77-85x, F 14-1291x.
- size: about 20 items; shape: some ten ranges: **A**. Gain over B 3.6-4.5x, C 0.99-1.13x, D 1.13-1.33x, E 1.57-1.89x, F 28-42x.
- size: about 20 items; shape: about 1,000 short ranges: **C** (`harfbuzz-025`). Gain over A 4.1-6.7x, B 3.9-4.0x, D 1.43-1.45x, E 7.7-7.9x, F 2.1-2.2x.
  - If the items do not come in rising order: **F** (`duckdb-001`). Gain over A 1.98-3.1x, B 1.81-1.97x.
    - If the items are not whole numbers below a small limit: **B** (`harfbuzz-025`). Gain over A 1.00-1.70x.
      - If an item can occur twice: **A**.
- size: about 20 items; shape: some 20,000 short ranges: **D** (`harfbuzz-025`). Gain over A 3.8-4.6x, B 3.0-3.3x, C 1.52-1.54x, E 7.8-8.4x, F 1.23-1.27x.
  - If the items do not come in rising order: **F** (`duckdb-001`). Gain over A 3.0-3.8x, B 2.5-2.6x.
    - If the items are not whole numbers below a small limit: **B** (`harfbuzz-025`). Gain over A 1.16-1.53x.
      - If an item can occur twice: **A**.
- size: about 1,000 items; shape: some ten ranges: **D** (`harfbuzz-025`). Gain over A 3.0-4.2x, B 13-15x, C 1.27x, E 1.68-1.78x, F 4.0-5.4x.
  - If the items do not come in rising order: **A**. Gain over B 3.1-5.0x, F 0.95-1.81x.
- size: about 1,000 items; shape: many short ranges: **F** (`duckdb-001`). Gain over A 39-152x, B 6.0-7.3x, C 1.31-2.4x, D 1.93-2.5x, E 2.2-6.2x.
  - If the items are not whole numbers below a small limit: **C** (`harfbuzz-025`). Gain over A 26-64x, B 2.5-5.0x, D 0.94-1.48x, E 1.68-2.6x.
    - If the items do not come in rising order: **B** (`harfbuzz-025`). Gain over A 5.4-25x.
      - If an item can occur twice: **A**.
- size: about 30,000 items; shape: some ten ranges: **D** (`harfbuzz-025`). Gain over A 2.8-4.2x, B 18-20x, C 1.58-1.74x, E 1.53-1.84x, F 1.44-1.57x.
  - If the items do not come in rising order: **F** (`duckdb-001`). Gain over A 1.95-2.7x, B 11-14x.
    - If the items are not whole numbers below a small limit: **A**. Gain over B 4.2-7.3x.
- size: about 30,000 items; shape: many short ranges: **F** (`duckdb-001`). Gain over A 123-284x, B 12-17x, C 1.51-5.1x, D 1.04-5.7x, E 1.21-4.9x.
  - If the items are not whole numbers below a small limit: **D** (`harfbuzz-025`). Gain over A 118-178x, B 2.9-12x, C 0.90-1.45x, E 0.87-1.17x. Slower than C in "30000 items, 20,000 of up to 5, ns per item" (compiled with AVX-512), E in "30000 items, 20,000 of up to 5, ns per item" (compiled with AVX-512).
    - If the items do not come in rising order: **B** (`harfbuzz-025`). Gain over A 10-17x.
- size: about 30,000 items; shape: many long ranges: **E** (`kafka-011`). Gain over A 1.99-2.8x, B 9.7-9.9x, C 1.65-1.91x, D 1.20-1.26x, F 2.5-3.8x.
  - If the items do not come in rising order:
    - Compiled for plain x86-64: **A**. Gain over B 5.0x, F 1.89x.
    - Compiled with AVX-512 allowed: **F** (`duckdb-001`). Gain over A 1.16x, B 4.0x.
      - If the items are not whole numbers below a small limit: **A**. Gain over B 3.4x.

## Notes

- See the path `entry-at-a-position-in-runs` if the ranges are runs that follow each other without holes.
- See the path `stored-files-without-a-reader` if names are compared for being equal and there are no ranges.
- Leave out ranges that end before they begin: B and F can fail on them.
