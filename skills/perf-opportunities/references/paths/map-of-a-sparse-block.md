# Map of a sparse block

Problem: Make a map of clamped absolute values with a border from a block in which only the first diagonals hold anything.

Search words: dct, coefficient

## Versions

- **A**: every row of the block is converted
- **B** `ffmpeg-289`: the place of the last number in diagonal order bounds the rows that are converted
- **C** `ffmpeg-289`: the stage before hands on the last row that holds a number. Not if the stage before does not know the last row that holds a number.
- **D**: only the numbers of the scan list are converted, one by one, into a cleared map
- **E** `jpegturbo-052`: the list if it is short, else every row
- **F** `jpegturbo-079`: one bit for each number that is not zero; then from bit to bit

## Go straight to

- size: blocks of 8 x 8; rate: a few numbers at the start: **D**. Gain over A 1.90-1.91x, B 1.06x, C 0.95-1.03x, E 1.10-1.14x, F 1.34-2.1x.
- size: blocks of 8 x 8; rate: a tenth filled or more: **A**. Gain over B 1.10-1.30x, C 0.83-1.13x, D 1.00-3.3x, E 1.07-1.47x, F 1.56-7.9x. Slower than C in "map, 8 x 8, up to 10 percent: ns per number" (compiled with AVX-512).
- size: blocks of 16 x 16 or more; rate: up to a third filled: **B** (`ffmpeg-289`). Gain over A 1.33-3.7x, C 0.84-0.95x, D 0.92-4.1x, E 0.99-1.95x, F 2.0-11x. Slower than C in "map, 32 x 32, up to 2 percent: ns per number" (compiled for plain x86-64).
- size: blocks of 16 x 16 or more; rate: any part filled: **B** (`ffmpeg-289`). Gain over A 1.06-1.09x, C 0.92-0.99x, D 6.3-10x, E 1.09-1.11x, F 7.1-23x.
- Anything else: **B** (`ffmpeg-289`), the best over all measured cases without special needs. Gain over A 0.77-3.7x. Slower than A in "map, 8 x 8, up to 30 percent: ns per number" (compiled with AVX-512).

## Notes

- See the path `inverse-transform-of-few-numbers` if the block goes through the inverse transform.
- See the path `sum-over-a-sparse-block` if only the sum of the numbers is wanted.
- See the path `copy-of-a-sparse-block` if the block is only copied.
- See the path `places-of-the-few-nonzero-values` if a list of the places is wanted.
- B, D and E need the place of the last number. If the given place is too small, they drop numbers. A block without any number needs a test of its own.
- B is right only for a scan that goes diagonal by diagonal, not for one by rows or columns.
