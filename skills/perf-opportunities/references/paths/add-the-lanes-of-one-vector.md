# Add the lanes of one vector

Problem: Add the eight 32-bit floats of one vector to one number.

Search words: horizontal sum, reduction, hadd

## Versions

- **A**: stored to an array, one lane after the other
- **B**: three times the instruction that adds neighbours in pairs (hadd, needs SSE3)
- **C** `highway-082`: upper half added to the lower half, again and again, until one number is left

## Go straight to

- size: any: **C** (`highway-082`). Gain over A 2.6-3.0x, B 1.14-1.23x.

## Notes

- See the path `sum-of-floats` if a whole list is added.
- Not exactly the same result: within rounding: the order of the additions differs.
