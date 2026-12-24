# Ids compared field by field

Problem: Sort or search ids that consist of an index and a generation.

## Versions

- **A**: the two fields are compared one after the other
- **B** `meshopt-039`: both fields are compared as one 64-bit number
- **C** `meshopt-039`: the same, 16 ids at a time

## Go straight to

- use: a sort: **B** (`meshopt-039`). Gain over A 1.62-1.98x.
- use: a search in a list without order: **C** (`meshopt-039`). Gain over A 1.99-18x, B 0.91-2.3x.
- Anything else: **B** (`meshopt-039`), the best over all measured cases without special needs.

## Notes

- See the path `record-of-an-id` if the ids lead to records.
- Compilers join the two comparisons only sometimes; written as one number it is certain. For a sort the more important field goes into the upper half.
