# One field of records with four

Problem: Add up one of the four float fields of all records.

Search words: soa, aos, struct of arrays

## Versions

- **A**: one record at a time
- **B**: the field of eight records is collected with a gather instruction. Needs AVX2.
- **C** `box2d-046`: eight whole records are loaded and turned, and three of the four registers are thrown away. Needs AVX2.
- **D** `faiss-066`: the records are stored in blocks of eight, field after field inside a block. Needs a storage order of its own. Needs AVX2.
- **E**: a column for each field. Needs a storage order of its own. Needs AVX2.

## Go straight to

- size: a few thousand records: **D** (`faiss-066`). Gain over A 18x, B 6.9-7.4x, C 2.9x, E 1.00-1.01x.
  - If the storage order is given: **C** (`box2d-046`). Gain over A 6.3-6.4x, B 2.4-2.6x.
    - On a processor without AVX2: **A**.
- size: a million records: **E**. Gain over A 16x, B 8.3-8.7x, C 3.2x, D 6.6-7.9x.
  - If the storage order is given: **C** (`box2d-046`). Gain over A 5.1x, B 2.6-2.7x.
    - On a processor without AVX2: **A**.
- Anything else: **A**, the best over all measured cases without special needs.

## Notes

- See the path `records-with-four-fields` if all fields are needed.
- See the path `listed-records-with-four-fields` if all fields of records from a list are needed.
- See the path `sum-of-floats` if the field already has a column of its own.
- Two sums of eight numbers were kept side by side in B to E.
- Not exactly the same result: within rounding, because the numbers are added in another order; whole numbers give the same result.
