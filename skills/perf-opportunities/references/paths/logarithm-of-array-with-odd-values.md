# Logarithm of array with odd values

Problem: Natural logarithm of each 32-bit float of a list in which zeros, negative numbers, infinity and NaN may occur.

Search words: special case, denormal

## Versions

- **A**: the function of the library, one number after the other
- **B**: a polynomial for 8 lanes, and selects that repair the odd values in every block. Not if denormal numbers can occur and must come out right.
- **C**: the same with 16 lanes. Not if denormal numbers can occur and must come out right.
- **D** `box2d-030`: one test for 8 lanes; the repairs run only if a value of the block is odd. Not if denormal numbers can occur and must come out right.
- **E** `box2d-030`: one test for 16 lanes; the repairs run only if a value of the block is odd. Not if denormal numbers can occur and must come out right.

## Go straight to

- rate: none or few odd values: **E** (`box2d-030`). Gain over A 3.4-9.5x, B 1.71-1.78x, C 1.13-1.44x, D 1.04-1.44x.
  - If denormal numbers can occur and must come out right: **A**.
- rate: about one odd value in 8: **C**. Gain over A 3.5-12x, B 1.24-1.51x, D 1.65-3.2x, E 1.69-2.1x.
  - If denormal numbers can occur and must come out right: **A**.
- Anything else: **A**, the best over all measured cases without special needs.

## Notes

- See the path `logarithm-of-array` if no odd value can occur.
- The code takes whole blocks: values behind the last whole block need a loop of their own.
- Not exactly the same result: within an absolute error of about 1e-5; zero, negative numbers, infinity and NaN give what the library gives.
