# Integer square root

Problem: Compute the rounded-down square root of whole numbers of up to 32 bits.

Search words: isqrt, newton, floating point, clz

## Versions

- **A**: one bit of the result for each step, started at the highest bit that can be set
- **B**: steps of Newton with a division in each
- **C** `cmsisdsp-002`: shifted to a fixed range, a first estimate from a table of 192 numbers, one step of Newton, the last bit put right by a test
- **D**: the square root instruction for floats of 64 bits, then rounded down
- **E**: the function for whole numbers of the standard library
- **F**: one bit for each step, always 16 steps without a branch
- **G** `ffmpeg-069`: a table with all 65,536 results for inputs of 16 bits. Takes more memory.

## Go straight to

- size: inputs of 16 bits; use: a whole array: **G** (`ffmpeg-069`). Gain over A 20-21x, B 23-29x, C 4.0-24x, D 2.4-6.1x, E 7.6-8.4x, F 3.3-15x.
  - If memory is tight: **D**. Gain over A 3.4-8.4x, B 4.7-9.6x, C 1.60-4.0x, E 1.37-3.1x, F 1.35-2.5x.
- size: inputs of up to 32 bits; use: a whole array: **D**. Gain over A 5.0-13x, B 5.6-12x, C 1.60-4.0x, E 2.3-7.1x, F 1.35-2.4x.
- size: inputs of up to 32 bits; use: each input depends on the last result: **C** (`cmsisdsp-002`). Gain over A 1.25-3.8x, B 1.32-3.3x, D 1.00-2.2x, E 1.28-3.1x, F 1.95-4.3x.
- size: inputs of 16 bits; use: each input depends on the last result: **G** (`ffmpeg-069`). Gain over A 2.9x, B 3.7-3.8x, C 1.46-3.3x, D 3.3x, E 3.1-3.2x, F 6.3-6.4x.
  - If memory is tight:
    - Compiled for plain x86-64: **A**. Gain over B 1.29x, C 1.13x, D 1.13x, E 1.09x, F 2.2x.
    - Compiled with AVX-512 allowed: **C** (`cmsisdsp-002`). Gain over A 1.97x, B 2.5x, D 2.2x, E 2.1x, F 4.3x.
- Anything else: **D**, the best over all measured cases without special needs. Gain over A 0.88-13x. Slower than A in "4096 16-bit inputs, each needs the last result" (compiled with AVX-512).

## Notes

- See the path `square-root-of-64-bit-numbers` if the numbers have 64 bits.
- See the path `rough-root-of-whole-numbers` if an estimate is enough.
- D is exact only because a float of 64 bits holds every input of 32 bits. For inputs of 64 bits the result needs a correction, and a float of 32 bits is not enough even here.
- The table of G takes 64 KB of the cache.
