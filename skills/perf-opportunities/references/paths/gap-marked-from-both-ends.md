# Gap marked from both ends

Problem: Fill a gap with a number that can be read from either end: six bits in each byte, a mark on the first and on the last byte.

Search words: varint, listpack, endian

## Versions

- **A**: one byte after the other
- **B**: the bytes of the number, then zeros
- **C** `scylladb-108`: a number below 4,096 is written with one store of 8 bytes, further zeros by a loop
- **D** `scylladb-108`: the same, further zeros by a second store that ends with the gap
- **E** `tantivy-108`: numbers of up to 48 bits are spread by masks and shifts, then stored as in D
- **F** `folly-154`: the same, spread by the bit deposit instruction. Needs BMI2.
- **G** `folly-154`: the same, and for gaps below 8 bytes the bytes behind are read and written back. Not if the bytes behind the gap can be changed by another thread or are not yours. Needs BMI2.

## Go straight to

- size: gaps of 8 bytes or more; use: numbers below 4,096: **F** (`folly-154`). Gain over A 3.0-8.3x, B 2.6-7.0x, C 1.01-6.8x, D 1.01-1.22x, E 1.53-1.68x, G 0.89-1.11x. Slower than G in "gap 8 to 16, small numbers, 32768" (compiled with AVX-512).
  - On a processor without BMI2: **D** (`scylladb-108`). Gain over A 2.6-7.9x, B 2.3-6.6x, C 0.87-6.2x, E 1.38-1.52x. Slower than C in "gap 8, small numbers, 256" (compiled for plain x86-64).
- size: gaps of 8 bytes or more; use: one number in ten is larger:
  - Compiled for plain x86-64: **G** (`folly-154`). Gain over A 8.9-9.0x, B 8.1-8.2x, C 7.5-7.6x, D 2.5x, E 1.71-1.72x, F 1.11-1.12x.
    - If the bytes behind the gap can be changed by another thread or are not yours: **F** (`folly-154`). Gain over A 7.9-8.0x, B 7.3x, C 6.8-6.9x, D 2.2x, E 1.54-1.55x.
      - On a processor without BMI2: **E** (`tantivy-108`). Gain over A 5.2x, B 4.7x, C 4.4x, D 1.43-1.44x.
  - Compiled with AVX-512 allowed: **F** (`folly-154`). Gain over A 8.2-8.3x, B 7.5-7.6x, C 7.1-7.2x, D 2.3x, E 1.60-1.61x, G 1.05-1.06x.
    - On a processor without BMI2: **E** (`tantivy-108`). Gain over A 5.1-5.2x, B 4.7x, C 4.4-4.5x, D 1.43-1.45x.
- size: gaps of 1 to 16 bytes, many of them below 8; use: numbers below 4,096: **G** (`folly-154`). Gain over A 2.9-3.1x, B 2.3-2.5x, C 2.8-3.0x, D 1.69-1.92x, E 1.82-2.0x, F 1.69-1.88x.
  - If the bytes behind the gap can be changed by another thread or are not yours: **D** (`scylladb-108`). Gain over A 1.60-1.70x, B 1.32-1.34x, C 1.59-1.63x, E 1.06-1.08x, F 0.98-1.00x.
- Anything else: **D** (`scylladb-108`), the best over all measured cases without special needs. Gain over A 1.60-7.9x.

## Notes

- The number must fit into the gap. If it does not, A cuts it and B writes past the end.
- The order of the bytes is right for little-endian stores only.
- A gap of zero bytes must be left out before B and G.
- The bit deposit instruction is slow on AMD processors before Zen 3: take D or E there.
