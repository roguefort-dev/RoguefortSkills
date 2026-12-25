# Table of 16 numbers

Problem: Replace every index of a list by one of 16 whole numbers or floats of 32 bits.

Search words: vpermd, permute, lut

## Versions

- **A**: a load for each index
- **B**: a gather instruction with 8 indexes. Needs AVX2. Not if an index can be 16 or more and is not limited before.
- **C** `ispc-050`: each half of the table lies in a register; two permutes and a select by bit 3 of the index. Needs AVX2.
- **D**: the whole table lies in one register, and one permute instruction looks up 16 numbers. Needs AVX-512.

## Go straight to

- size: any: **D**. Gain over A 4.2-9.7x, B 3.6-8.8x, C 0.99-1.34x.
  - On a processor without AVX-512: **C** (`ispc-050`). Gain over A 4.0-7.2x, B 3.6-6.5x.
    - On a processor without AVX2: **A**.

## Notes

- See the path `small-table-for-every-byte` for entries of one byte.
- See the path `small-float-table-for-each-lane` for a table of 8 entries, and for byte shuffles with 16.
- The last vector ends with the last index and does some twice. This needs a list of at least 16 indexes and an output of its own.
