# Window with the lowest sum

Problem: The smallest sum of W neighbours in a long series of whole numbers.

Search words: running sum, moving average, lower bound, pruning

## Versions

- **A**: each window is added up anew
- **B** `kfr-004`: the sum moves on: plus the value that enters, minus the one that leaves
- **C** `brotli-017`: running totals are stored first, each window is a difference of two. Takes more memory.
- **D** `golang-038`: the stored smallest value of each 64 neighbours times W is a lower bound for a section; sections in the order of their bounds, windows added anew, until a bound is too high. Not if the smallest value of each block is not stored.
- **E** `golang-038` + `kfr-004`: the same with a moving sum inside a section. Not if the smallest value of each block is not stored.
- **F** `golang-038` + `kfr-004`: the same, the sections in a heap instead of sorted. Not if the smallest value of each block is not stored.
- **G** `golang-038` + `kfr-004`: the sections in the order of the series, those with a bound above the best sum are left out. Not if the smallest value of each block is not stored.

## Go straight to

- size: windows of 8 to 64 values; shape: quiet with a few dips, or a slow wave: **G** (`golang-038` + `kfr-004`). Gain over A 5.4-226x, B 2.7-21x, C 1.61-24x, D 1.07-11x, E 0.78-10x, F 0.73-7.6x. Slower than E in "4096 values, width 64, quiet with dips" (compiled for plain x86-64), F in "4096 values, width 64, quiet with dips" (compiled for plain x86-64).
  - If the smallest value of each block is not stored:
    - Compiled for plain x86-64: **B** (`kfr-004`). Gain over A 2.3-13x, C 1.26x.
    - Compiled with AVX-512 allowed: **C** (`brotli-017`). Gain over A 3.0-9.2x, B 1.74-1.82x.
      - If memory is tight: **B** (`kfr-004`). Gain over A 1.71-5.2x.
- size: windows of 8 to 64 values; shape: random, or all nearly equal but no window is as low as its bound:
  - Compiled for plain x86-64: **B** (`kfr-004`). Gain over A 2.3-13x, C 1.26-1.27x, D 2.7-14x, E 1.02-1.77x, F 1.33-2.4x, G 0.98-1.28x.
  - Compiled with AVX-512 allowed: **C** (`brotli-017`). Gain over A 3.0-9.2x, B 1.74-1.82x, D 3.4-11x, E 1.84-3.1x, F 2.6-4.7x, G 1.83-2.2x.
    - If memory is tight: **B** (`kfr-004`). Gain over A 1.70-5.1x, D 1.96-5.9x, E 1.04-1.70x, F 1.47-2.6x, G 1.04-1.26x.
- size: windows of about 8 values in a series of hundreds of thousands; shape: few different values, so that some windows hold only the smallest one:
  - Compiled for plain x86-64: **G** (`golang-038` + `kfr-004`). Gain over A 9.1x, B 3.9x, C 5.0x, D 3.4x, E 1.06x, F 1.43x.
    - If the smallest value of each block is not stored: **B** (`kfr-004`). Gain over A 2.3x, C 1.26x.
  - Compiled with AVX-512 allowed: **F** (`golang-038` + `kfr-004`). Gain over A 14x, B 8.3x, C 4.6x, D 1.11x, E 2.2x, G 1.78x.
    - If the smallest value of each block is not stored: **C** (`brotli-017`). Gain over A 3.1x, B 1.82x.
      - If memory is tight: **B** (`kfr-004`). Gain over A 1.72x.
- size: windows of about 1,000 values:
  - Compiled for plain x86-64: **B** (`kfr-004`). Gain over A 179-195x, C 1.26-1.55x, E 1.47-4.5x, F 1.57-5.5x, G 1.30-4.1x.
  - Compiled with AVX-512 allowed: **C** (`brotli-017`). Gain over A 86-87x, B 1.47-1.82x, E 1.41-4.9x, F 1.51-6.3x, G 1.16-4.2x.
    - If memory is tight: **B** (`kfr-004`). Gain over A 58-59x, E 0.96-2.7x, F 1.02-3.4x, G 0.73-2.3x. Slower than G in "524288 values, width 1000, slow wave" (compiled with AVX-512).
- Anything else: **B** (`kfr-004`), the best over all measured cases without special needs. Gain over A 1.70-195x.

## Notes

- See the path `sums-over-image-windows` if the sums over a window of an image are all needed.
- See the path `mean-and-deviation-over-image-windows` if mean and deviation over a square are needed.
- The blocks of the bounds must be longer than the window, or the bounds exclude little. In floats the moving sum rounds: add it anew at times.
- D to G stop early only if a window comes near its bound. The time to make the smallest value of each block is not in the figures.
