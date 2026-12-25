# Lanes that a mask selects in memory

Problem: Read only those of a group of neighbouring values that a mask selects.

Search words: masked load, maskload, set bits, blend

## Versions

- **A**: a test and an access for each lane
- **B** `embree-028`: a loop over the set bits of the mask
- **C** `h2o-077`: a full load if the first and the last lane are selected, else a loop over the set bits
- **D** `h2o-077`: a full load unless it would cross into the next page, then the mask applied
- **E**: a full load always, then the mask applied. Not if the lanes that are not selected may lie in memory that is not mapped.
- **F**: a masked load instruction (32-bit or 64-bit lanes). Needs AVX2.
- **G**: a full load if the first and the last lane are selected, else a masked load. Needs AVX2.

## Go straight to

- shape: lanes of 32 bits: **D** (`h2o-077`). Gain over A 2.3-26x, B 6.3-11x, C 0.99-21x, E 0.98-1.00x, F 0.98-1.00x, G 0.99-1.58x.
- shape: lanes of 8 bits: **E**. Gain over A 5.1-80x, B 12-18x, C 1.27-17x, D 1.30-1.50x.
  - If the lanes that are not selected may lie in memory that is not mapped: **D** (`h2o-077`). Gain over A 3.8-53x, B 9.2-12x, C 0.95-11x.
- Anything else: **D** (`h2o-077`), the best over all measured cases without special needs. Gain over A 2.3-53x.

## Notes

- See the path `change-only-the-lanes-that-a-mask-selects` if the values are changed in memory.
- AVX2 has no masked load for bytes.
- C, D and E were measured with AVX2 registers for 32-bit lanes; they work the same way with 16-byte registers.
