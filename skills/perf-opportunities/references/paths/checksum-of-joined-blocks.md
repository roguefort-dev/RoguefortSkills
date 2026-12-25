# Checksum of joined blocks

Problem: Two blocks have a CRC-32 each; find the CRC-32 of both together without reading the bytes.

Search words: carry-less, matrix, concatenate

## Versions

- **A**: a matrix for one zero bit is made in each call and squared for each bit of the length (older zlib)
- **B** `zlibng-010`: stored powers of x, one for each bit of the length; the products are made bit by bit
- **C** `zlibng-010`: stored powers, one product without carries for each, reduced with four tables. Not if the processor has no instruction for products without carries.
- **D** `zlibng-010`: stored powers, three products without carries for each, no tables. Not if the processor has no instruction for products without carries.
- **E** `zlibng-010`: one factor kept for the one length of the second block, then a single product. Not if the length of the second block changes. Not if the processor has no instruction for products without carries.

## Go straight to

- size: the second block has a length that is a power of two: **D** (`zlibng-010`). Gain over A 609-2681x, B 3.8-4.6x, C 0.93-2.0x, E 1.00-1.02x.
  - If the processor has no instruction for products without carries: **B** (`zlibng-010`). Gain over A 160-585x.
- size: the second block has any other length: **E** (`zlibng-010`). Gain over A 1003-3163x, B 22-86x, C 5.1-39x, D 6.0-23x.
  - If the length of the second block changes:
    - Compiled for plain x86-64: **C** (`zlibng-010`). Gain over A 137-196x, B 4.3-4.4x, D 1.17-1.18x.
      - If the processor has no instruction for products without carries: **B** (`zlibng-010`). Gain over A 31-45x.
    - Compiled with AVX-512 allowed: **D** (`zlibng-010`). Gain over A 140-207x, B 3.8x, C 1.74x.
      - If the processor has no instruction for products without carries: **B** (`zlibng-010`). Gain over A 37-54x.
- Anything else: **B** (`zlibng-010`), the best over all measured cases without special needs. Gain over A 31-585x.

## Notes

- See the path `checksum-of-more-bytes` if the second block has no checksum yet.
- The time of B, C and D grows with the number of ones in the length, not with the length.
- Hand checksums on between the parts of a program (`rocksdb-122`), so that there is something to join.
