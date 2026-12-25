# Numbers as differences in blocks

Problem: Unpack a column of 64-bit whole numbers that is stored in blocks with as few bits for each number as possible.

Search words: bit packing, frame of reference

## Versions

- **A**: the difference to the number before is stored, minus the smallest difference of the block, which is found without regard to the sign
- **B** `duckdb-070`: the same, but the smallest difference is found with regard to the sign
- **C** `duckdb-070` + `arrow-077`: the same, and a block in which all differences are equal is written out by a formula
- **D** `duckdb-070` + `arrow-077` + `lucene-145`: the same, and a few large differences are stored apart from the block. Not if the stored form is given.
- **E** `duckdb-070`: no differences: only the smallest number of the block is taken off. Not if the stored form is given.

## Go straight to

- use: the time to unpack counts; shape: all steps are equal: **C** (`duckdb-070` + `arrow-077`). Gain over A 1.77-5.9x, B 1.78-5.9x, D 1.00x, E 3.2-13x.
- use: the time to unpack counts; shape: steps are not equal: **E** (`duckdb-070`). Gain over A 1.30-1.38x, B 1.30-1.38x, C 1.23-1.37x, D 1.23-1.40x.
  - If the stored form is given: **A**. Gain over B 1.00x, C 0.95-1.00x.
- use: the size counts; shape: neighbouring numbers are close (fewest bits per number): **D** (`duckdb-070` + `arrow-077` + `lucene-145`). Gain over A 1.00-7.5x, B 1.00-5.3x, E 1.27-34x.
  - If the stored form is given: **B** (`duckdb-070`). Gain over A 1.00-7.5x.
- use: the size counts; shape: random numbers (fewest bits per number): **E** (`duckdb-070`). Gain over A 1.59x, B 1.03x, D 1.03x.
  - If the stored form is given: **B** (`duckdb-070`). Gain over A 1.55x.
- Anything else: **C** (`duckdb-070` + `arrow-077`), the best over all measured cases without special needs. Gain over A 1.00-5.9x.

## Notes

- See the path `packed-numbers-of-one-width` if the packed format is given and only the reading can be changed.
- See the path `numbers-with-a-common-step-in-few-bits` if single rows are read at random, or the numbers have a common step.
- See the path `sorted-ids-in-few-bytes` if the numbers are sorted ids of 32 bits.
- C has the same size as B. The differences may wrap around, as long as the sum wraps in the same way.
- With differences a single number can only be read by unpacking its block from the start. E does not need that.
- Keep the start of the column apart, one step before the first number. If the first number itself is stored as a difference to zero, the first block holds one very large difference and C cannot use the formula for it.
