# Sum of numbers with missing ones

Problem: Add up a list of 64-bit floats in which one special "not a number" pattern means "missing", and count the missing ones.

Search words: nan, sentinel, pandas

## Versions

- **A**: the bits of every value are compared with the mark, with a branch
- **B** `sqlite-099`: each value is first compared with itself, and only a "not a number" is compared with the mark
- **C** `polars-070`: no branch: zero is selected in place of a missing value
- **D** `highway-026`: a first pass writes a copy with zeros in place of the missing values and counts them; then a plain sum over the copy
- **E** `duckdb-061`: one bit for each value says whether it is missing; it is stored beside the numbers, and not at all if nothing is missing. Needs a storage order of its own.

## Go straight to

- hits: nothing or about 1 value in 100 is missing: **A**. Gain over B 0.97-1.00x, C 1.00-1.10x, D 1.12-1.36x, E 0.95-1.00x.
- hits: 3 values in 10 are missing: **D** (`highway-026`). Gain over A 3.1-3.6x, B 3.1-3.5x, C 0.90-2.6x, E 2.2-2.5x. Slower than C in "500,000 values, 3 in 10 missing, added up" (compiled with AVX-512).
- Anything else: **D** (`highway-026`), the best over all measured cases without special needs. Gain over A 0.74-3.6x. Slower than A in "1,000 values, 1 in 100 missing, added up" (compiled for plain x86-64).

## Notes

- See the path `numbers-with-a-mark-for-missing` if the values are copied.
- See the path `sum-under-a-mask-word` if bits tell which values count.
- See the path `numbers-with-a-mark-added-up` if every NaN means missing and the order of adding may change.
- All versions add in the same order, so the sum is the same to the last bit; only the bits of a "not a number" as the sum can differ. That order also keeps the sum itself out of vectors.
