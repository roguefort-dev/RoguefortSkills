# Ones in a bitmap

Problem: Count the set bits of a byte array.

Search words: popcount, harley-seal, population count, carry-save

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

- size: up to about 100 bytes: **E** (`haproxy-090`). Gain over A 0.69-5.0x, B 1.32-2.4x, C 1.24-2.4x, D 0.85-2.1x, F 1.06-1.20x, G 1.06-1.33x, H 1.53-2.2x, I 0.93-1.21x. Slower than A in "8 bytes, time for 64" (compiled for plain x86-64), D in "8 bytes, time for 64" (compiled with AVX-512).
- size: 256 to 1,000 bytes: **I**. Gain over A 12-23x, B 4.6-11x, C 2.9-7.2x, D 0.87-7.3x, E 1.33-2.8x, F 1.41-2.6x, G 1.62-2.7x, H 2.3-2.9x. Slower than D in "256 bytes, time for 64" (compiled with AVX-512).
  - On a processor without AVX-512: **F** (`faiss-103`). Gain over A 8.1-9.3x, B 4.1-4.4x, C 2.7-3.0x, D 2.7-3.0x, E 1.11-1.16x, G 1.03-1.13x, H 1.09-1.59x.
    - On a processor without AVX2: **E** (`haproxy-090`). Gain over A 7.3-8.2x, B 3.6-3.8x, C 2.4-2.7x, D 2.5-2.6x.
- size: 8 KB or more: **I**. Gain over A 19-24x, B 6.0-9.8x, C 3.3-6.2x, D 1.00-7.2x, E 1.35-2.7x, F 1.84-2.3x, G 1.90-2.4x, H 1.38-1.83x.
  - On a processor without AVX-512: **H** (`croaring-064`). Gain over A 13x, B 5.4-5.6x, C 3.4-3.5x, D 3.9-4.1x, E 1.50-1.54x, F 1.24-1.27x, G 1.22-1.27x.
    - On a processor without AVX2: **E** (`haproxy-090`). Gain over A 8.4-8.5x, B 3.6-3.7x, C 2.2-2.3x, D 2.6x.
- Anything else: **E** (`haproxy-090`), the best over all measured cases without special needs. Gain over A 0.69-15x. Slower than A in "8 bytes, time for 64" (compiled for plain x86-64).

## Notes

- See the path `product-with-one-bit-vectors` if the bits are multiplied with small numbers.
- See the path `set-bits-in-part` if only a part of the bitmap is counted.
- The build for AVX2 or AVX-512 was measured with AVX-512 allowed. On a machine without AVX-512, D gets no vector instruction: follow the lines of the plain build.
- F, G, H and I are functions written for their instruction set, also in the plain build; choose them at run time.
