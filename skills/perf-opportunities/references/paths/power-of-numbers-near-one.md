# Power of numbers near one

Problem: Raise a float between a half and two to a fixed power.

Search words: powf, gamma, exponent, srgb

## Versions

- **A**: the power function of the library
- **B** `volk-002`: one line: a number plus a number times x. Not exact.
- **C** `volk-002`: the quotient of two lines. Not exact.
- **D** `volk-002`: a polynomial of degree 3. Not exact.

## Go straight to

- use: the time counts: **B** (`volk-002`). Gain over A 7.8-8.0x, C 1.04x, D 1.01-1.02x.
  - If the result must be exact: **A**.
- use: a small error is allowed, but the smallest one counts (lowest share): **D** (`volk-002`). Gain over B 28-34x, C 4.6-8.1x.

## Notes

- See the path `exponential-of-array` if the function is e^x of any number.
- See the path `power-curve-on-floats` if the values go down to 1/16384.
- The numbers in the formulas hold only for this power and this range. Fit them again for others, and limit the input to the range.
- Not exactly the same result: within a few percent for B, about one percent for C, about a tenth of a percent for D.
