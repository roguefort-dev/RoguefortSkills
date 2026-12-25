# Scaled by the largest of all

Problem: Each row of a picture has a strength; all values are scaled by a factor that depends on the strength of their row and on the largest strength of all rows.

Search words: decoder, encoder

## Versions

- **A**: one pass works out the strength of each row for the largest one; the second pass works it out again and scales
- **B**: the strengths of the first pass are kept in a list, and the second pass uses them
- **C** `brotli-012`: the largest strength is taken from every 16th row only. Not if the factor has to be exact.
- **D** `libjxl-096`: a constant takes the place of the largest strength, and there is one pass only. Not if the factor has to be exact.

## Go straight to

- use: the time: **B**. Gain over A 1.48-1.51x, C 1.06-1.11x, D 1.00-1.03x.
- use: rows that must be held before the first output (fewest rows): **D** (`libjxl-096`). Gain over A 100-8000x, C 100-8000x.
  - If the factor has to be exact: **A**.

## Notes

- C misses a single strong row that is not among those it looks at.
- D is the only one that can write the first row before the last one has come. It gained no time over B.
- Not exactly the same result: within a few percent for usual pictures in C and D, and by far more if all rows are weak or a single one is strong; B is exact.
