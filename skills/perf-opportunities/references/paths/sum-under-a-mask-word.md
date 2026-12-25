# Sum under a mask word

Problem: Add up the values of a column whose bit is set; the bits stand in words of 32 or 64.

Search words: selection vector, set bits, null bitmap

## Versions

- **A**: for each value a mask is made from its bit by a shift with its number; the value is added under the mask
- **B**: the same, but the mask with one bit is moved on by one place for each value
- **C**: the same, but the word of bits is moved on
- **D** `polars-070`: eight running sums; the masks are made from the numbers of the values
- **E** `polars-070`: eight running sums; the masks are moved on
- **F** `polars-116`: the lowest set bit of the word is found and cleared until the word is empty; a full word is added as a block

## Go straight to

- hits: about half of the bits are set; shape: numbers of 32 bits: **F** (`polars-116`). Gain over A 1.18-6.2x, B 1.18-6.2x, C 1.19-6.2x, D 1.17-6.7x, E 1.17-6.7x.
- hits: about 1 bit in 100 is set: **F** (`polars-116`). Gain over A 5.5-25x, B 5.5-32x, C 5.5-24x, D 8.0-25x, E 8.0-25x.
- hits: nearly all bits are set; shape: floats of 32 bits: **E** (`polars-070`). Gain over A 2.2-2.9x, B 2.2-2.9x, C 2.2-2.9x, D 1.00-1.01x, F 2.2-2.9x.
- hits: nearly all bits are set; shape: whole numbers of 32 bits: **F** (`polars-116`). Gain over A 1.22-2.8x, B 1.21-2.8x, C 1.22-2.8x, D 1.73-2.7x, E 1.79-2.7x.
- hits: half of the bits or more are set; shape: whole numbers of 64 bits:
  - Compiled for plain x86-64: **F** (`polars-116`). Gain over A 1.17-7.4x, B 1.19-7.4x, C 1.19-7.2x, D 1.03-7.3x, E 1.37-7.4x.
  - Compiled with AVX-512 allowed: **A**. Gain over B 2.7-25x, C 2.6-24x, D 4.4-5.2x, E 4.2-26x, F 2.0-2.3x.
- Anything else: **F** (`polars-116`), the best over all measured cases without special needs. Gain over A 0.44-25x. Slower than A in "262144 64-bit numbers, words of 64, half set" (compiled with AVX-512).

## Notes

- See the path `aggregate-with-missing-values` if the bits tell which values are missing.
- See the path `sum-of-numbers-with-missing-ones` if a missing value is marked in the value itself.
- See the path `smallest-of-a-column-with-missing-values` if the smallest value is wanted.
- See the path `sums-per-group-with-rare-gaps` if each group has a sum of its own.
- Bits behind the last value must be 0. The loops take whole words; a rest of values needs a loop of its own.
- Not exactly the same result: within rounding for floats: D and E add in eight lanes; whole numbers are the same.
