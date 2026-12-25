# Functions from small tables

Problem: Compute a rough e^-x for whole numbers with 16 bits behind the point.

Search words: exponential, log2, decay

## Versions

- **A**: the exponential of the library in 64 bits
- **B**: the exponential of the library in 32 bits. Not exact.
- **C** `redis-111`: a table with 16 entries for each whole number, the entry below is read. Not exact.
- **D** `libvips-033`: the same table, two entries are mixed. Not exact.
- **E** `x264-036`: x is turned into a power of two: a shift and a table of 64 entries. Not exact.
- **F** `box2d-035`: 1 / (1 + x). Not if x can be larger than about 0.05. Not exact.
- **G**: 1 - x + x*x / 2. Not if x can be larger than about 0.05. Not exact.

## Go straight to

- use: a list of numbers or one after the other: **C** (`redis-111`). Gain over A 6.8-15x, B 5.5-12x, D 1.62-2.6x, E 1.04-2.8x, F 2.1-7.0x, G 2.0-6.8x.
  - If the result must be exact: **A**.

## Notes

- See the path `logarithm-from-a-small-table` if a logarithm is wanted.
- See the path `rough-root-of-whole-numbers` if a square root is wanted.
- If the error of C is too large, take D: it is far more exact. For x near zero F and G are more exact than C and E.
- x is limited to 7, the end of the table, in all versions.
- Not exactly the same result: within a small error: largest in C, then E, then D; B is nearly exact; F and G are close only near zero.
