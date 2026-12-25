# Sort with missing values

Problem: Sort a column of 64-bit whole numbers in which some are marked as missing; the missing ones come last.

Search words: radix sort, sentinel, nulls last

## Versions

- **A**: the comparison looks at the marks of both sides first, then at the values
- **B**: mark and value are joined to one number of 128 bits, and these are sorted
- **C** `polars-049`: the values that are there are moved together, sorted as plain numbers, and the missing ones are added at the end
- **D** `highway-026`: missing values are replaced by the largest number and all are sorted; the last ones are marked as missing by their count

## Go straight to

- order: sorted already; hits: no value is missing: **A**. Gain over B 1.55-2.1x, C 0.95-1.43x, D 1.00-1.45x.
- order: any other, or some values are missing: **C** (`polars-049`). Gain over A 1.42-16x, B 1.35-14x, D 0.95-9.2x.
- Anything else: **C** (`polars-049`), the best over all measured cases without special needs. Gain over A 0.70-16x. Slower than A in "1,000,000 values, sorted, 0% missing" (compiled for plain x86-64).

## Notes

- The moving in C has no branch: each value is written, and the place moves on only if the value is there.
- D is right also if the largest number occurs as a value: it then stands before the missing ones, and equal numbers look alike.
- To sort row numbers instead of values, keep the missing rows in their order.
