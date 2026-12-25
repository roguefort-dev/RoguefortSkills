# All codes below a limit

Problem: Test whether all codes of a list are smaller than a limit.

Search words: bounds check, validate

## Versions

- **A**: each code is compared, and the loop ends at the first wrong one
- **B** `arrow-100`: the largest code of 1,024 is found, then one comparison
- **C** `zstd-079`: the results of 1,024 comparisons are joined with "or", then one test

## Go straight to

- size: codes of 16 bits: **B** (`arrow-100`). Gain over A 11-29x, C 3.1-5.2x.
- size: codes of 32 bits: **B** (`arrow-100`). Gain over A 2.5-10x, C 1.53-1.56x.
- Anything else: **B** (`arrow-100`), the best over all measured cases without special needs. Gain over A 2.5-29x.

## Notes

- See the path `codes-checked-in-batches` if each code is used at once.
- The codes were all right. If a wrong one often stands near the start, A ends earlier.
- The limit must fit into the type of the codes, or be compared in a wider one.
