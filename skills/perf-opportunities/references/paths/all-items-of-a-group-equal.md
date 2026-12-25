# All items of a group equal

Problem: Are all 32-bit numbers of a block equal?

Search words: broadcast, uniform

## Versions

- **A**: each number is compared with the first one, with an exit at the first difference
- **B**: the block without its first number is compared with the block without its last one (a library compare)
- **C**: each number is XORed with the first one, all differences are joined with OR and tested once at the end
- **D** `ispc-051`: the first number is spread over a vector; each vector of the block is compared with it, with an exit after each. Needs AVX2.
- **E** `memchr-021`: the same with the differences of four vectors joined before each exit. Needs AVX2.
- **F** `highway-082`: the smallest and the largest number are found in vectors; all are equal if both are. Needs AVX2.

## Go straight to

- hits: most blocks differ within the first few numbers: **A**. Gain over B 1.30-1.83x, C 1.25-49x, D 1.09-1.24x, E 1.08-1.27x, F 1.09-42x.
- hits: most blocks are equal or nearly; size: about 16 numbers:
  - Compiled for plain x86-64: **C**. Gain over A 1.96-3.6x, B 1.82-3.4x, D 0.96-2.5x, E 3.2-4.1x, F 1.12x.
  - Compiled with AVX-512 allowed: **F** (`highway-082`). Gain over A 1.98-3.9x, B 2.1-3.7x, C 1.16-1.17x, D 1.00-2.8x, E 3.2-4.1x.
- hits: most blocks are equal or nearly; size: hundreds of numbers or more:
  - Compiled for plain x86-64: **E** (`memchr-021`). Gain over A 5.8-6.8x, B 1.27-1.85x, C 1.20-2.4x, D 1.90-2.1x, F 1.01-2.0x.
    - On a processor without AVX2: **B**. Gain over A 3.1-5.3x, C 0.85-1.51x. Slower than C in "block of 256, all equal: ns per block" (compiled for plain x86-64).
  - Compiled with AVX-512 allowed: **C**. Gain over A 3.0-7.2x, B 0.79-1.69x, D 0.91-1.94x, E 0.74-1.47x, F 0.98-1.02x. Slower than B in "block of 4096, one differs: ns per block" (compiled with AVX-512), E in "block of 4096, one differs: ns per block" (compiled with AVX-512).
- Anything else: **B**, the best over all measured cases without special needs. Gain over A 0.55-5.3x. Slower than A in "block of 4096, random: ns per block" (compiled for plain x86-64).

## Notes

- See the path `buffer-that-holds-one-known-value` if the value is known before.
- See the path `equal-numbers-of-a-group-with-a-mask` if a mask says which numbers count.
- See the path `two-masks-of-lanes-equal` if two vectors are compared with each other.
- D and F as measured look at whole vectors only: compare the last numbers one by one if the length is no multiple of 8.
- All versions compare bits. For real numbers 0 and -0 then differ, and a NaN equals itself.
- An empty block has no first number: answer it before.
- For secret data take C or F, which never leave early; the others show in their time where the first difference is.
