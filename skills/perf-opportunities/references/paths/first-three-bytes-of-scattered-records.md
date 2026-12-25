# First three bytes of scattered records

Problem: A loop with vectors of 8 numbers needs the first three bytes of eight records that lie anywhere in memory.

Search words: gather, vpgatherdd, avx2, unaligned load

## Versions

- **A**: eight loads of one byte are put together into a vector, three times. Needs AVX2.
- **B** `ppsspp-134`: a load of two bytes and one of one byte for each record, put together once; the bytes are cut out with shifts. Needs AVX2.
- **C**: when the layout is set up it is decided once whether every record has four bytes there; if so, one vector read of eight scattered numbers of 4 bytes; else as B. Needs AVX2.
- **D**: the same decision, but eight single loads of 4 bytes are put together. Needs AVX2.
- **E**: the lengths of the eight records are compared for each group; if all are long enough, eight loads of 4 bytes, else as B. Needs AVX2.
- **F**: no vectors: the whole loop works on one record at a time

## Go straight to

- shape: every record has at least 4 bytes; size: records in the caches (128 KB):
  - Compiled for plain x86-64: **F**. Gain over A 1.31x, B 1.29x, C 1.39x, D 1.15x, E 1.24x.
  - Compiled with AVX-512 allowed: **B** (`ppsspp-134`). Gain over A 1.25x, C 1.37x, D 1.39x, E 1.46x, F 1.11x.
- shape: every record has at least 4 bytes; size: records far larger than the caches: **F**. Gain over A 1.12-1.56x, B 1.14-1.26x, C 1.28-1.67x, D 0.98-1.66x, E 1.03-1.63x.
- shape: some records have only 3 bytes; size: records in the caches (128 KB):
  - Compiled for plain x86-64: **F**. Gain over A 1.30x, B 1.28x, C 1.28x, D 1.28x, E 1.28x.
  - Compiled with AVX-512 allowed: **B** (`ppsspp-134`). Gain over A 1.25x, C 1.01x, D 1.01x, E 1.48x, F 1.12x.
- shape: some records have only 3 bytes; size: records far larger than the caches: **F**. Gain over A 1.12-1.57x, B 1.14-1.27x, C 1.14-1.27x, D 1.14-1.27x, E 1.07-1.66x.
- Anything else: **F**, the best over all measured cases without special needs. Gain over A 1.11-1.57x.

## Notes

- See the path `first-byte-of-scattered-records` if only one byte is needed.
- Each byte led to one look-up in a small table, with the result of the one before. A loop with more arithmetic gains more from vectors.
- In the build with AVX-512 the compiler made vectors of 16 numbers out of the plain loop of F, and one vector read out of the eight loads of D: look at the machine code.
- The vector read takes places as signed numbers of 32 bits: all records must lie within 2 GB behind the start.
