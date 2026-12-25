# Equal numbers of a group with a mask

Problem: Are those of 8 numbers that a mask marks all equal?

Search words: uniform, broadcast, blend

## Versions

- **A**: the marked numbers are compared with the first marked one in a loop with an exit
- **B**: every number is XORed with the first marked one, unmarked differences are set to zero, all joined with OR
- **C** `ispc-051`: the first marked number is spread over a vector and compared; the answer bits are joined with the inverted mask. Needs AVX2.
- **D** `eigen-061`: the vector is XORed with the first marked number; one test instruction asks whether any marked lane is not zero. Needs AVX2.
- **E** `highway-082`: unmarked lanes get the largest or the smallest number; smallest and largest are reduced and compared. Needs AVX2.

## Go straight to

- size: any: **D** (`eigen-061`). Gain over A 6.0-18x, B 1.96-2.0x, C 1.47-1.58x, E 2.0x.
  - On a processor without AVX2: **B**. Gain over A 9.0-9.2x.

## Notes

- See the path `all-items-of-a-group-equal` if every number counts and there are many.
- An empty mask gives "no" in all versions as measured: decide what you need for it.
- All versions compare bits: for real numbers 0 and -0 differ, and a NaN equals itself.
