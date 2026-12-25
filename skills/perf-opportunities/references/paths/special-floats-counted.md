# Special floats counted

Problem: Find the floats of a list that are zero, negative, infinite, not a number, or too small to be normal, 8 at a time.

Search words: classify, denormal, isnan, integer compare, exponent

## Versions

- **A**: five compares, their masks joined. Needs AVX2.
- **B** `fmt-029`: the bits are taken as an integer; one subtraction and one comparison cover all five cases. Needs AVX2.

## Go straight to

- size: any: **B** (`fmt-029`). Gain over A 1.21-1.53x.

## Notes

- See the path `floats-that-need-care` if a function of the numbers is computed as well.
