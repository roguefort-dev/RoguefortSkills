# Equal texts in an arena

Problem: Compare two texts of the same length that lie somewhere in large blocks of memory.

Search words: memcmp, unaligned

## Versions

- **A**: byte by byte
- **B**: the comparison of the library
- **C** `simdjson-021`: 16 bytes at a time; the last load reads behind the end, and its mask is cut. Not if no byte behind the end of a text may be read.
- **D** `luajit-060`: words of eight bytes; the bytes behind the end are shifted out of the last one. Not if no byte behind the end of a text may be read.
- **E** `folly-060`: blocks of 16 and a last one that ends with the text; short texts take the first and the last word
- **F** `h2o-077`: 16 bytes at a time; the last load reads behind the end only if it stays in the same page of memory. Not if no byte behind the end of a text may be read.
- **G** `memchr-013`: loads of eight bytes, then of 4, 2 and 1

## Go straight to

- size: 1 to 15 bytes: **C** (`simdjson-021`). Gain over A 2.4-4.7x, B 1.90-4.9x, D 1.19-1.78x, E 1.05-1.85x, F 1.02-1.40x, G 1.22-3.6x.
  - If no byte behind the end of a text may be read: **E** (`folly-060`). Gain over A 2.1-2.9x, B 1.56-2.8x, G 1.03-2.2x.
- size: 8 bytes: **E** (`folly-060`). Gain over A 1.59-2.8x, B 1.39-1.80x, C 0.85-1.08x, D 0.71-1.07x, F 1.00-1.36x, G 0.67-1.32x. Slower than C in "8 bytes, 0% differ, from memory: ns per pair" (compiled with AVX-512), D in "8 bytes, 0% differ, in cache: ns per pair" (compiled with AVX-512), G in "8 bytes, 100% differ, in cache: ns per pair" (compiled with AVX-512).
- size: 16 to 40 bytes: **E** (`folly-060`). Gain over A 3.7-7.3x, B 1.59-3.8x, C 1.04-1.37x, D 1.27-1.88x, F 1.02-1.41x, G 1.27-3.3x.
- size: 60 to 300 bytes; use: texts in the cache: **E** (`folly-060`). Gain over A 2.9-8.1x, B 1.01-1.64x, C 1.04-1.36x, D 1.07-1.63x, F 0.93-1.16x, G 1.08-2.1x.
- size: 60 to 300 bytes; use: texts from memory: **B**. Gain over A 3.5-4.1x, C 1.26-1.47x, D 1.55-1.73x, E 0.99-1.45x, F 1.04-1.19x, G 1.65-1.81x.
- Anything else: **E** (`folly-060`), the best over all measured cases without special needs. Gain over A 1.59-8.1x.

## Notes

- See the path `equality-of-secret-bytes` if one of the texts is a secret; here the time tells where they differ.
- See the path `equality-of-short-texts` if the texts are kept as a length with their first bytes beside it.
- C and D need 16 and 8 readable bytes behind the last text. F needs none, but tools that check memory accesses report it.
