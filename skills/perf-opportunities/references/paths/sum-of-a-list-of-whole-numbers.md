# Sum of a list of whole numbers

Problem: Add up a long list of whole numbers: bytes with or without a sign, or numbers of 32 bits.

Search words: widen, psadbw, accumulator, reduction, vpdpbusd

## Versions

- **A**: one after the other, in a loop that the compiler does not put into lanes
- **B** `polars-070`: a plain loop that widens each number to 64 bits
- **C**: the bytes are widened to lanes of 32 bits, with four running vectors. Needs AVX2.
- **D** `highway-073`: bytes: sums in lanes of 16 bits, which are widened after 128 rounds at most. Needs AVX2.
- **E**: the bytes are multiplied by one and neighbours are added, twice, up to lanes of 32 bits. Needs AVX2.
- **F** `ispc-052`: bytes: the instruction for sums of absolute differences, against zero; for bytes with a sign the top bit is turned over first and the difference taken off at the end. Needs AVX2.
- **G**: numbers of 32 bits: one vector at a time; its lanes are added to one number in every round. Needs AVX2. Not if the sum of a lane can pass 32 bits.
- **H** `redis-116`: numbers of 32 bits: one running vector with lanes of 32 bits; the lanes are joined at the end. Needs AVX2. Not if the sum of a lane can pass 32 bits.
- **I**: numbers of 32 bits: four running vectors with lanes of 64 bits. Needs AVX2.
- **J** `soundtouch-012` + `redis-116`: numbers of 32 bits: four running vectors with lanes of 32 bits. Needs AVX2. Not if the sum of a lane can pass 32 bits.

## Go straight to

- shape: bytes: **F** (`ispc-052`). Gain over A 4.7-37x, B 0.99-17x, C 1.01-2.5x, D 1.00-1.58x, E 0.99-1.69x.
  - On a processor without AVX2: **B** (`polars-070`). Gain over A 1.34-2.2x.
- shape: numbers of 32 bits:
  - Compiled for plain x86-64: **H** (`redis-116`). Gain over A 2.6-8.0x, B 1.35-3.8x, G 1.05-2.0x, I 0.95-1.31x, J 1.00-1.02x.
    - On a processor without AVX2: **B** (`polars-070`). Gain over A 1.93-2.1x.
  - Compiled with AVX-512 allowed: **B** (`polars-070`). Gain over A 2.9-6.5x, G 1.06-1.77x, H 0.94-0.95x, I 0.95-1.08x, J 0.89-0.95x. Slower than J in "32 numbers of 32 bits: ns per number" (compiled with AVX-512).
- Anything else: **B** (`polars-070`), the best over all measured cases without special needs. Gain over A 1.34-8.1x.

## Notes

- See the path `magnitudes-added-in-short-runs` if the absolute values are added.
- See the path `aggregate-with-missing-values` if some values are missing.
- See the path `smallest-of-a-column-with-missing-values` if the smallest value is wanted.
- Narrow lanes give a wrong sum without any sign of it when they overflow: join those of 16 and 32 bits in time. The numbers of 32 bits were below 1,000 here.
