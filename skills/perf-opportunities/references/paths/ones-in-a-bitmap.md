# Ones in a bitmap

Problem: Count the set bits of a byte array.

## Versions

- **A**: a table load for each byte
- **B**: 4 bytes at a time by shifts and adds
- **C**: 8 bytes at a time by shifts and adds
- **D**: the count_ones or popcount function for each word, in a plain loop (a build that allows AVX-512 makes I of it)
- **E** `haproxy-090`: the popcnt instruction for each word
- **F** `faiss-103`: half bytes looked up with a shuffle, wide sums each time. Needs AVX2.
- **G** `faiss-103`: the same, sums kept in bytes as long as they fit. Needs AVX2.
- **H** `croaring-064`: a carry-save adder tree. Needs AVX2.
- **I**: a vector popcount instruction. Needs AVX-512.

## Go straight to

- size: up to about 100 bytes:
  - Compiled for plain x86-64: **E** (`haproxy-090`). Gain over A 0.81-5.0x, B 1.95-2.4x, C 1.87-2.4x, D 1.33-2.1x, F 1.17-1.28x, G 1.25-1.37x, H 2.1-2.7x, I 1.01-1.28x. Slower than A in "8 bytes, time for 64" (compiled for plain x86-64).
  - Compiled with AVX-512 allowed: **D**. Gain over A 1.01-4.7x, B 1.57-1.71x, C 1.51-2.2x, E 1.06-1.30x, F 1.00-1.20x, G 1.08-1.30x, H 1.75-2.1x, I 1.06-1.10x.
- size: 256 to 1,000 bytes: **I**. Gain over A 11-23x, B 4.3-11x, C 2.7-7.1x, D 0.82-7.2x, E 1.25-2.8x, F 1.33-2.6x, G 1.53-2.7x, H 2.1-2.9x. Slower than D in "256 bytes, time for 64" (compiled with AVX-512).
  - On a processor without AVX-512: **F** (`faiss-103`). Gain over A 8.2-9.3x, B 4.1-4.4x, C 2.7-2.9x, D 2.8-2.9x, E 1.11-1.16x, G 1.03-1.13x, H 1.10-1.60x.
    - On a processor without AVX2: **E** (`haproxy-090`). Gain over A 7.4-8.3x, B 3.6-3.9x, C 2.3-2.7x, D 2.5-2.6x.
- size: 8 KB or more: **I**. Gain over A 20-24x, B 6.2-9.7x, C 3.4-6.1x, D 0.99-7.2x, E 1.38-2.7x, F 1.91-2.3x, G 1.96-2.3x, H 1.41-1.82x.
  - On a processor without AVX-512: **H** (`croaring-064`). Gain over A 13x, B 5.3-5.5x, C 3.4-3.5x, D 3.9-4.1x, E 1.50-1.54x, F 1.24-1.27x, G 1.22-1.28x.
    - On a processor without AVX2: **E** (`haproxy-090`). Gain over A 8.4-8.5x, B 3.6x, C 2.2-2.3x, D 2.6-2.7x.
- Anything else: **E** (`haproxy-090`), the best over all measured cases without special needs.

## Notes

- The build for AVX2 or AVX-512 was measured with AVX-512 allowed. On a machine without AVX-512, D gets no vector instruction: follow the lines of the plain build.
- F, G, H and I are functions written for their instruction set, also in the plain build; choose them at run time.
