# Sum over a sparse block

Problem: Add up the absolute values of a block in which only the first diagonals hold anything.

Search words: satd, hadamard, dct

## Versions

- **A**: every number of the block, 8 at a time
- **B**: only the numbers of the scan list, one by one
- **C** `jpegturbo-052`: the list if it is short, else every number
- **D** `ffmpeg-289`: rows up to the last diagonal that holds a number, 8 at a time
- **E**: the numbers of the scan list, 8 at once with a gather. Needs AVX2.
- **F** `jpegturbo-052`: the list with a gather if it is short, else every number. Needs AVX2.

## Go straight to

- rate: a few numbers at the start: **B**. Gain over A 1.35-9.2x, C 0.99-1.11x, D 1.03-1.45x, E 0.76-1.07x, F 0.82-1.26x. Slower than E in "sum, 32 x 32, up to 2 percent: ns per number" (compiled for plain x86-64), F in "sum, 32 x 32, up to 2 percent: ns per number" (compiled with AVX-512).
- size: blocks of 8 x 8; rate: a tenth filled or more: **A**. Gain over B 1.65-4.7x, C 1.14-1.91x, D 2.1-2.7x, E 1.68-3.9x, F 1.14-1.94x.
- size: blocks of 16 x 16 or more; rate: a tenth filled or more: **D** (`ffmpeg-289`). Gain over A 1.03-3.3x, B 1.27-5.3x, C 1.01-1.68x, E 0.84-3.6x, F 1.01-1.61x. Slower than E in "sum, 32 x 32, up to 10 percent: ns per number" (compiled with AVX-512).
- Anything else: **C** (`jpegturbo-052`), the best over all measured cases without special needs. Gain over A 0.52-9.3x. Slower than A in "sum, 8 x 8, up to 10 percent: ns per number" (compiled with AVX-512).

## Notes

- See the path `inverse-transform-of-few-numbers` if the block goes through the inverse transform.
- See the path `map-of-a-sparse-block` if a map of all values is wanted.
- See the path `copy-of-a-sparse-block` if the block is only copied.
- See the path `transformed-difference-of-blocks` if the numbers are not there yet: the difference of two blocks has to be transformed first.
- A gather of 16-bit numbers reads two bytes too many: take care at both ends of the block.
- An absolute value of 16 bits, as in A and D, makes 32767 out of -32768. The lists count it right.
- B to F need the place of the last number, and a block without any number needs a test of its own. D is right only for a scan that goes diagonal by diagonal.
- Not exactly the same result: within one for each number that is -32768; the same for all others.
