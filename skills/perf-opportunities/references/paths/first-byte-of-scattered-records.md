# First byte of scattered records

Problem: A loop with vectors of 8 numbers needs the first byte of eight records that lie anywhere in memory.

Search words: gather, vpgatherdd, avx2, lanes

## Versions

- **A**: eight loads of one byte are put together into a vector. Needs AVX2.
- **B**: when the layout is set up it is decided once whether every record has four bytes there; if so, one vector read of eight scattered numbers of 4 bytes, and the rest is masked away; else as A. Needs AVX2.
- **C**: the same decision, but eight single loads of 4 bytes are put together. Needs AVX2.
- **D**: the lengths of the eight records are compared for each group; if all are long enough, the vector read, else as A. Needs AVX2.
- **E**: the addresses are compared for each group; if no read of 4 bytes reaches the next page, the vector read, else as A. Needs AVX2. Not if the program may not read bytes that belong to somebody else (rules of the language, memory checkers).
- **F**: no vectors: the whole loop works on one record at a time

## Go straight to

- shape: every record has at least 4 bytes:
  - Compiled for plain x86-64: **A**. Gain over B 1.11-1.32x, C 0.90-0.97x, D 1.18-1.33x, E 1.15-1.33x, F 1.20-1.45x.
    - On a processor without AVX2: **F**.
  - Compiled with AVX-512 allowed: **F**. Gain over A 1.33-1.54x, B 1.51-2.0x, C 1.52-1.93x, D 1.65-2.1x, E 1.59-2.1x.
- shape: some records have only 1 to 3 bytes:
  - Compiled for plain x86-64: **A**. Gain over B 1.00x, C 1.00x, D 1.17-1.28x, E 1.15-1.34x, F 1.20-1.45x.
    - On a processor without AVX2: **F**.
  - Compiled with AVX-512 allowed: **F**. Gain over A 1.34-1.54x, B 1.34-1.54x, C 1.34-1.54x, D 1.64-1.99x, E 1.60-2.1x.
- Anything else: **F**, the best over all measured cases without special needs. Gain over A 0.69-1.54x. Slower than A in "64 MB of records, some of 1 to 3 bytes" (compiled for plain x86-64).

## Notes

- See the path `first-three-bytes-of-scattered-records` if the key has three bytes.
- After the byte the loop did three look-ups in a small table, each with the result of the one before. A loop with more arithmetic gains more from vectors.
- Measured on a Ryzen 9 7900X, where a vector read of scattered places is slow. Test F before you write any vector code for scattered bytes.
- In the build with AVX-512 the compiler made vectors of 16 numbers out of the plain loop of F, and one vector read out of the eight loads of C. So F wins there as simple code, not as code without vectors, and C lost its advantage: look at the machine code.
- The vector read takes places as signed numbers of 32 bits: all records must lie within 2 GB behind the start.
