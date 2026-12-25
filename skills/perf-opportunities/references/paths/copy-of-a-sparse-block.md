# Copy of a sparse block

Problem: Copy a block in which only the first diagonals hold anything.

Search words: dct, zigzag, idct

## Versions

- **A**: the whole block is copied
- **B** `tigerbeetle-054`: one number, the upper half, or the whole block, chosen by the place of the last number in diagonal order
- **C** `tigerbeetle-054` + `ffmpeg-289`: rows up to the last diagonal that holds a number
- **D**: the target is cleared, then the numbers of the scan list are copied one by one

## Go straight to

- size: blocks of 8 x 8; rate: a few numbers at the start: **B** (`tigerbeetle-054`). Gain over A 1.45-1.51x, C 1.25-1.33x, D 1.91-2.0x.
- size: blocks of 8 x 8; rate: a tenth filled or more: **A**. Gain over B 1.25-1.86x, C 1.97-2.6x, D 2.1-4.1x.
- size: blocks of 16 x 16: **B** (`tigerbeetle-054`). Gain over A 0.95-1.32x, C 1.42-2.1x, D 1.23-6.4x.
- size: blocks of 32 x 32: **C** (`tigerbeetle-054` + `ffmpeg-289`). Gain over A 0.96-3.0x, B 0.97-1.87x, D 1.80-8.0x.
- Anything else: **A**, the best over all measured cases without special needs.

## Notes

- See the path `map-of-a-sparse-block` if the values are changed on the way.
- See the path `sum-over-a-sparse-block` if only the sum is wanted.
- B may take the upper half only if the last number lies before the first place of the lower half in diagonal order. For blocks of 8, 16 and 32 lines that place is number 15, 45 and 153. A limit of a quarter of all places is a little too high and loses numbers.
- B to D need the place of the last number. C is right only for a scan that goes diagonal by diagonal, and a block without any number needs a test of its own.
- Not exactly the same result: within what stands behind the last number in diagonal order; the reader must not look there.
