# Power with a half exponent

Problem: Divide by a number to the power 1.5, as in the angle function of a haze.

Search words: rsqrt, square root, henyey-greenstein, powf, reciprocal

## Versions

- **A**: the general power function
- **B**: exp(-1.5 * ln(d)) with the functions of the library
- **C** `dolphin-048`: d * sqrt(d), then one division
- **D** `ffx-019`: one over the root from the bits of the float and one step of Newton, multiplied by itself twice. Not exact.
- **E** `libvips-033`: a table of 1,024 straight lines over 0.01 to 4, the root and product outside of it. Not exact. Takes more memory.

## Go straight to

- use: a list whose loop the compiler can turn into vectors: **D** (`ffx-019`). Gain over A 29-66x, B 18-42x, C 1.43-1.66x, E 7.6-17x.
  - If the result must be exact: **C** (`dolphin-048`). Gain over A 20-40x, B 13-25x.
- use: one value at a time, and none needs the last one: **D** (`ffx-019`). Gain over A 7.7-7.9x, B 4.6-4.7x, C 1.19-1.22x, E 1.67-1.76x.
  - If the result must be exact: **C** (`dolphin-048`). Gain over A 6.4-6.5x, B 3.9x.
- use: each value needs the last one: **C** (`dolphin-048`). Gain over A 3.1-3.2x, B 2.4x, D 1.01-1.05x, E 1.16-1.34x.
- Anything else: **C** (`dolphin-048`), the best over all measured cases without special needs. Gain over A 3.1-40x.

## Notes

- See the path `power-to-the-quarter` if the power is 1/4.
- See the path `power-curve-on-floats` if the power is any other constant.
- See the path `cube-root-of-array` for the cube root.
- Largest errors: about half a percent for the root from the bits, about 2% for the table.
- The time to make the table is not measured.
- The root from the bits gives nonsense for zero, negative and infinite numbers.
- Not exactly the same result: within a hundred-thousandth of the value, apart from the versions marked as approximate.
