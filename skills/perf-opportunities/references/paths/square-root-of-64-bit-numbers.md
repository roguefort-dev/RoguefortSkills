# Square root of 64 bit numbers

Problem: Compute the rounded-down square root of whole numbers of 64 bits.

Search words: isqrt, floating point, newton, clz

## Versions

- **A**: steps of Newton with a division each, from a power of two that is not below the root, until nothing changes
- **B**: one bit of the result for each step
- **C** `cmsisdsp-002`: shifted into a fixed range, a first estimate from a table of 192 bytes, two steps with a division, then one test and correction
- **D** `cmsisdsp-002`: the same with a table of the inverse root and steps without a division
- **E** `ffmpeg-069` + `cmsisdsp-002`: a table of all results below 65,536; larger numbers as in C. Takes more memory.
- **F**: the root instruction for 64-bit floats, limited to 32 bits, then one test and correction
- **G**: the function for whole numbers of the standard library

## Go straight to

- size: numbers below 2^16: **E** (`ffmpeg-069` + `cmsisdsp-002`). Gain over A 3.6-21x, B 4.4-30x, C 3.5-7.9x, D 5.0-16x, F 2.5-4.4x, G 3.0-7.2x.
  - If memory is tight: **F**. Gain over A 0.81-8.2x, B 1.00-12x, C 0.82-3.2x, D 1.12-6.4x, G 0.71-2.9x. Slower than A in "numbers below 2^16, each waits for the last root" (compiled for plain x86-64), C in "numbers below 2^16, each waits for the last root" (compiled for plain x86-64), G in "numbers below 2^16, each waits for the last root" (compiled for plain x86-64).
- size: numbers of 2^16 and more, or of all sizes; use: many roots that do not depend on each other: **F**. Gain over A 4.1-14x, B 8.3-26x, C 1.44-3.2x, D 2.7-6.6x, E 1.22-3.1x, G 4.7-11x.
- size: numbers of 2^16 and more; use: each number depends on the root before: **C** (`cmsisdsp-002`). Gain over A 0.88-1.54x, B 2.2-3.1x, D 1.37-1.46x, E 0.99-1.00x, F 1.02-1.22x, G 1.83-1.84x. Slower than A in "numbers near 2^64, each waits for the last root" (compiled for plain x86-64).
- size: numbers of all sizes, a quarter of them below 2^16; use: each number depends on the root before: **E** (`ffmpeg-069` + `cmsisdsp-002`). Gain over A 1.94-2.0x, B 2.8-3.0x, C 1.26-1.27x, D 1.76-1.86x, F 1.29-1.56x, G 2.1-2.2x.
  - If memory is tight: **C** (`cmsisdsp-002`). Gain over A 1.52-1.60x, B 2.2-2.4x, D 1.38-1.48x, F 1.03-1.23x, G 1.69-1.71x.
- Anything else: **F**, the best over all measured cases without special needs. Gain over A 0.72-14x. Slower than A in "numbers near 2^64, each waits for the last root" (compiled for plain x86-64).

## Notes

- See the path `integer-square-root` if the numbers have 32 bits.
- See the path `rough-root-of-whole-numbers` if an estimate is enough.
- In F the largest inputs round up to 2^32 as a float. The limit before the test is needed, or the square overflows.
- For numbers near 2^64 that depend on each other A is the quickest, since its first guess is already close there.
- E needs a table of 64 KB, which was in the cache here.
