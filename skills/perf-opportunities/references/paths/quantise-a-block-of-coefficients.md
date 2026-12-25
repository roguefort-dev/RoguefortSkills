# Quantise a block of coefficients

Problem: Divide the numbers of a block by a step (as a product and a shift), write them all, and count up to the last one that is not zero in scan order.

Search words: quantization, eob, last nonzero, encoder

## Versions

- **A**: one number after the other, with the place of the last one that is not zero kept on the way
- **B** `jpegturbo-042`: each number is compared with the limit first; only those above it are multiplied
- **C**: eight at once; the position plus one is kept where the result is not zero, 0 elsewhere, and the largest is taken. Needs AVX2.
- **D** `svtav1-092`: the same with the position, and -1 where the result is zero. Needs AVX2.
- **E** `x264-098`: eight at once; afterwards a loop goes back through the scan order to the last result that is not zero. Needs AVX2.
- **F** `svtav1-090`: from the end of the block, groups that lie below the limit are only cleared; the rest as D. Needs AVX2.
- **G** `svtav1-092` + `ffmpeg-289`: only the rows that can hold anything are worked on, as in D. Not if the stage before cannot say which rows hold anything, or if the output is not already clear. Needs AVX2.

## Go straight to

- hits: results that are not zero lie in the first tenth of the diagonals, or, in a block of 32 x 32, in the first half: **G** (`svtav1-092` + `ffmpeg-289`). Gain over A 3.0-25x, B 7.5-27x, C 1.21-3.8x, D 1.19-3.8x, E 3.4-12x, F 1.06-2.0x.
  - If the stage before cannot say which rows hold anything, or if the output is not already clear: **F** (`svtav1-090`). Gain over A 2.1-24x, B 5.2-23x, C 0.98-1.96x, D 0.98-1.93x, E 2.8-6.2x.
    - On a processor without AVX2: **A**. Gain over B 0.97-1.20x.
- hits: they reach half of a block of 16 x 16, or the whole block: **D** (`svtav1-092`). Gain over A 2.1-36x, B 17-36x, C 0.99-1.04x, E 1.96-2.6x, F 1.07-1.36x, G 0.94-0.99x.
  - On a processor without AVX2: **A**. Gain over B 0.95-1.01x.
- Anything else: **A**, the best over all measured cases without special needs.

## Notes

- The product of a rounded number and the factor must fit in 32 bits for C to G; the numbers here had 15 bits.
- G is wrong if a row behind the bound holds a number, or if the output behind it still holds old results.
- The limit must be exactly the smallest number whose rounded result is not zero, or B to G give other results than A.
