# Ids compared field by field

Problem: Sort or search ids that consist of an index and a generation.

Search words: generational index, entity, handle, packed, integer compare

## Versions

- **A**: the two fields are compared one after the other
- **B** `meshopt-039`: both fields are compared as one 64-bit number
- **C** `meshopt-039`: the same, 16 ids at a time

## Go straight to

- use: a sort: **B** (`meshopt-039`). Gain over A 1.64-1.86x.
- use: a search in a list without order:
  - Compiled for plain x86-64: **B** (`meshopt-039`). Gain over A 2.2-7.2x, C 1.08-1.12x.
  - Compiled with AVX-512 allowed: **C** (`meshopt-039`). Gain over A 3.3-18x, B 1.84-2.3x.
- Anything else: **B** (`meshopt-039`), the best over all measured cases without special needs. Gain over A 1.64-7.8x.

## Notes

- See the path `record-of-an-id` if the ids lead to records.
- Compilers join the two comparisons only sometimes; written as one number it is certain. For a sort the more important field goes into the upper half.
