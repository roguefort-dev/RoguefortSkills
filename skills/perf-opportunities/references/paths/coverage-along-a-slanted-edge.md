# Coverage along a slanted edge

Problem: Find how much of each pixel of a row lies to the right of a slanted border.

Search words: anti-aliasing, rasterizer, signed area, glyph

## Versions

- **A**: the border is tested in 4 lines of the row for every pixel, the mean is taken
- **B** `kfr-007`: 4 lines, but only for pixels that the border touches; the others are filled with 0 or 1
- **C** `kfr-007`: the same with 16 lines
- **D** `harfbuzz-148` + `kfr-007`: the exact area from a formula, only for pixels that the border touches, with a division for each
- **E** `harfbuzz-148` + `kfr-007`: the same with one division for the row, and a short way if one pixel is touched
- **F** `harfbuzz-148`: the exact area for every pixel of the row
- **G** `kfr-007`: 1 line, only for pixels that the border touches. Not exact.

## Go straight to

- shape: borders of any slope; use: the time counts:
  - Compiled for plain x86-64: **G** (`kfr-007`). Gain over A 13-30x, B 1.38-2.5x, C 3.1-7.9x, D 1.06-1.73x, E 0.88-1.51x, F 7.0-16x. Slower than E in "nearly upright, 0.05 pixels per row, ns per row" (compiled for plain x86-64).
    - If the result must be exact: **E** (`harfbuzz-148` + `kfr-007`). Gain over A 8.4-34x, B 1.29-1.63x, C 3.0-5.2x, D 1.13-1.20x, F 4.6-19x.
  - Compiled with AVX-512 allowed: **E** (`harfbuzz-148` + `kfr-007`). Gain over A 6.6-19x, B 1.18-1.75x, C 3.4-4.1x, D 1.02-1.11x, F 2.4-7.0x, G 0.63-1.69x. Slower than G in "40 pixels per row, ns per row" (compiled with AVX-512).
- shape: borders of any slope; use: the smallest error counts (fewest steps): **D** (`harfbuzz-148` + `kfr-007`). Gain over A 613-398609x, B 613-398609x, C 31-55695x, E 1.06-75x, F 1.00-1.22x, G 9559-4332609x.

## Notes

- See the path `upright-edges-of-a-clip` if all edges are upright.
- See the path `coverage-of-a-filled-outline` if the shape is an outline of many edges.
- A border that is nearly upright makes the divisor of the formula nearly 0: treat it as upright, as D to F do. Just above that limit F loses digits in long rows, since it subtracts large numbers for every pixel.
- Not exactly the same result: within the error of the method: A and B are off by up to about a ninth of the full value with flat borders, C much less, G by up to about half, D to F are exact up to rounding.
