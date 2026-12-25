# Logarithm of array

Problem: Natural logarithm of each 32-bit float of a list of ordinary positive numbers.

Search words: mantissa, exponent, range reduction

## Versions

- **A**: the function of the library, one number after the other
- **B** `volk-046`: exponent from the bits, a short polynomial for the mantissa between 1 and 2. Not exact. Not if zeros, negative numbers, infinity, NaN or denormal numbers can occur.
- **C**: mantissa between 1 and 2, halved by a select if it is above 1.5; a longer polynomial. Not if zeros, negative numbers, infinity, NaN or denormal numbers can occur.
- **D**: mantissa between 0.5 and 1, doubled by a select if it is below 0.707; a longer polynomial. Not if zeros, negative numbers, infinity, NaN or denormal numbers can occur.
- **E** `highway-053`: half a mantissa step is added to the bits before the exponent is cut off, so no select is needed. Not if zeros, negative numbers, infinity, NaN or denormal numbers can occur.
- **F** `highway-053`: the distance of 1 and 0.707 is added to the bits before the exponent is cut off. Not if zeros, negative numbers, infinity, NaN or denormal numbers can occur.

## Go straight to

- size: any: **B** (`volk-046`). Gain over A 7.2-22x, C 2.1-2.3x, D 2.0-2.4x, E 1.89-2.1x, F 1.76-2.0x.
  - If the result must be exact: **F** (`highway-053`). Gain over A 4.0-11x, C 1.11-1.33x, D 1.10-1.34x, E 1.05-1.09x.
    - If zeros, negative numbers, infinity, NaN or denormal numbers can occur: **A**.

## Notes

- See the path `logarithm-of-array-with-odd-values` if zeros, negative numbers, infinity or NaN can occur.
- Not exactly the same result: within an absolute error of about 1e-5; the short polynomial of B only within about 0.02, which is much near 1, where the logarithm is close to 0.
