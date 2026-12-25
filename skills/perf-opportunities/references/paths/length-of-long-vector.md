# Length of long vector

Problem: The length (2-norm) of a vector without squares that leave the number range.

Search words: hypot, nrm2

## Versions

- **A**: hypot after hypot
- **B**: a scale checked for each item
- **C**: the largest entry first, all divided by it
- **D** `eigen-063`: the largest entry first, all multiplied with a power of two
- **E** `eigen-062`: block by block, dividing by the largest of the block
- **F** `eigen-062` + `eigen-063`: block by block, power of two
- **G** `eigen-062` + `eigen-063`: the same in blocks of 256
- **H** `opus-030`: a plain sum of squares, checked at the end; the safe way only if the check fails
- **I**: a plain sum of squares, not safe. Goes wrong for some inputs.

## Go straight to

- use: values of ordinary size: **H** (`opus-030`). Gain over A 3.1-145x, B 1.24-18x, C 1.87-10x, D 1.76-4.0x, E 2.2-9.6x, F 1.53-4.0x, G 1.16-4.5x, I 0.79-1.01x. Slower than I in "4 floats, ordinary" (compiled with AVX-512).
- use: very large or very small values are common; size: a few values: **B**. Gain over A 0.64-3.8x, C 1.47-1.64x, D 1.12-1.63x, E 1.60-1.96x, F 1.22-1.84x, G 1.22-1.84x, H 1.77-5.5x. Slower than A in "4 floats, one of 1e200" (compiled for plain x86-64).
- use: very large or very small values are common; size: about 30 to millions of values: **D** (`eigen-063`). Gain over A 1.31-67x, B 1.22-25x, C 1.11-4.4x, E 1.13-4.6x, F 0.95-1.34x, G 1.00-1.37x, H 1.05-2.6x.
- use: very large or very small values are common; size: far larger than the caches: **G** (`eigen-062` + `eigen-063`). Gain over A 21-51x, B 3.3-8.8x, C 2.2-4.0x, D 0.96-1.69x, E 2.4-2.6x, F 1.03-1.34x, H 1.44-2.2x.
- Anything else: **H** (`opus-030`), the best over all measured cases without special needs. Gain over A 0.36-145x. Slower than A in "4 floats, one of 1e200" (compiled for plain x86-64).

## Notes

- See the path `sizes-of-complex-numbers` if there are many pairs, each with a length of its own.
- Infinity, NaN and subnormal numbers need a test first: the versions that scale can give NaN for infinity or miss a NaN, and a power of two fails if the largest value is subnormal.
- Not exactly the same result: within rounding (a billionth of the value); I only while no square leaves the number range.
