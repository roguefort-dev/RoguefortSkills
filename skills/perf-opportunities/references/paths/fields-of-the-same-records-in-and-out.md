# Fields of the same records in and out

Problem: Read one field of many records and write a result beside it; a batch routine may run only if no output lands on an input.

Search words: aliasing, memory overlap

## Versions

- **A**: if the address ranges of input and output overlap, a function is called for each item
- **B** `harfbuzz-122`: only if the two offsets differ by a multiple of the record size, a function is called for each item; else the batch routine runs
- **C** `croaring-059`: if the ranges overlap, the input is copied into a buffer and the batch runs from there

## Go straight to

- shape: input and output are two different fields of the records: **B** (`harfbuzz-122`). Gain over A 0.91-1.76x, C 1.02-1.33x.
- shape: the output is written onto the input: **C** (`croaring-059`). Gain over A 1.09-1.33x, B 1.05-1.33x.
- Anything else: **B** (`harfbuzz-122`), the best over all measured cases without special needs. Gain over A 0.91-1.76x.

## Notes

- B is written for fields of one unit. If fields are wider, compare the distance of the offsets with the width as well.
- C needs room for the input during the call.
- Not exactly the same result: within overlaps shifted by whole records: there A and B read values that were already overwritten, C the old ones.
