# Total over a long moving window

Problem: The total of the last W values is asked for again and again while the window moves over a long list.

Search words: rolling sum, ring buffer, sliding window, moving average

## Versions

- **A**: all values of the window are added
- **B** `duckdb-014`: the last total that was added in full is kept; the values that came are added and those that left are subtracted, unless the window moved by more than half its width
- **C** `kfr-004`: the running total moves with the window step by step and is added anew after 1,024 moves
- **D** `brotli-017`: running totals from the start of the list are stored; a total is the difference of two. Not if the values are floats. Takes more memory. Not if no table can be kept beside the list.
- **E** `duckdb-015`: a tree of the totals of pairs. Takes more memory. Not if no table can be kept beside the list.
- **F** `duckdb-015`: a tree of the totals of 16 values each. Not if no table can be kept beside the list.
- **G** `duckdb-046`: a stored total for every 1,024 values; the values at both ends are added one by one. Not if no table can be kept beside the list.

## Go straight to

- size: a window of about 16 values: **D** (`brotli-017`). Gain over A 1.62-4.6x, B 2.7-7.8x, C 2.8-6.4x, E 2.9-7.1x, F 2.9-7.5x, G 2.8-8.4x.
  - If the values are floats: **A**. Gain over B 1.59-2.1x, C 1.31-1.75x, E 1.42-2.8x, F 1.60-1.90x, G 1.58-1.87x.
- size: a window of about 1,000 values; order: the window moves by less than its width: **D** (`brotli-017`). Gain over A 48-233x, B 28-101x, C 5.1-6.5x, E 10-20x, F 10-20x, G 50-241x.
  - If the values are floats: **C** (`kfr-004`). Gain over A 8.4-38x, B 4.9-17x, E 1.76-3.2x, F 1.94-3.3x, G 8.6-39x.
- size: a window of about 1,000 values; order: the window moves by its whole width: **D** (`brotli-017`). Gain over A 40-62x, B 39-49x, C 39-58x, E 16-24x, F 13-20x, G 37-52x.
  - If the values are floats: **F** (`duckdb-015`). Gain over A 3.0-3.1x, B 2.4-2.9x, C 2.9x, E 1.20-1.21x, G 2.6-2.8x.
    - If no table can be kept beside the list: **B** (`duckdb-014`). Gain over A 1.01-1.27x, C 0.99-1.19x.
- size: a window of 100,000 values or more; order: the window moves by less than its width: **D** (`brotli-017`). Gain over A 4340-446056x, B 279-47856x, C 249-51286x, E 14-25x, F 14-26x, G 73-390x.
  - If the values are floats:
    - Compiled for plain x86-64: **F** (`duckdb-015`). Gain over A 597-24480x, B 19-2985x, C 18-2815x, E 0.97-1.10x, G 7.5-21x.
      - If no table can be kept beside the list: **C** (`kfr-004`). Gain over A 7.2-39x, B 0.93-8.0x.
    - Compiled with AVX-512 allowed: **E** (`duckdb-015`). Gain over A 320-20115x, B 15-2188x, C 15-2194x, F 0.96-1.32x, G 4.1-18x.
      - If memory is tight: **F** (`duckdb-015`). Gain over A 319-15934x, B 11-2064x, C 11-1738x, G 3.1-14x.
        - If no table can be kept beside the list: **C** (`kfr-004`). Gain over A 7.0-34x, B 1.00-7.5x.
- size: a window of 100,000 values or more; order: the window moves far or to any place: **D** (`brotli-017`). Gain over A 5428-302208x, B 5774-282495x, C 6592-284544x, E 16-26x, F 15-20x, G 60-250x.
  - If the values are floats: **F** (`duckdb-015`). Gain over A 355-19222x, B 377-16969x, C 431-17092x, E 1.04-1.30x, G 3.9-16x.
    - If no table can be kept beside the list: **A**. Gain over B 0.84-1.06x, C 0.87-1.21x. Slower than B in "window 4000000, end moves by any place" (compiled for plain x86-64), C in "window 4000000, end moves by any place" (compiled for plain x86-64).
- Anything else: **C** (`kfr-004`), the best over all measured cases without special needs. Gain over A 0.57-39x. Slower than A in "window 16, end moves by W" (compiled with AVX-512).

## Notes

- See the path `sums-over-image-windows` if the window has two dimensions.
- See the path `mean-and-deviation-over-image-windows` if mean and deviation over a square are needed.
- See the path `window-with-the-lowest-sum` if only the smallest of all sums is wanted.
- See the path `noise-from-rows-at-halving-rates` if each step replaces one of a few numbers, and not the oldest one.
- See the path `sliding-sum-with-bad-values` if some values are NaN or infinite.
- See the path `spectrum-after-each-new-sample` if the frequencies of the window are wanted.
- See the path `levels-over-several-window-lengths` if several window lengths are asked for and the windows move by whole steps.
- In floats the difference of two large running totals (D) loses digits, and one NaN or infinity spoils all that follows; the trees and the stored totals (E, F, G) only add.
- Values added at the end extend the tables; the time to make them is not in the figures.
- A value that changes after it was added must be corrected in the kept total and in every table entry that holds it.
- In B and C a NaN or infinity spoils the total until it is added anew, also after the value has left the window.
- Not exactly the same result: within rounding if the values are floats; the same for whole numbers.
