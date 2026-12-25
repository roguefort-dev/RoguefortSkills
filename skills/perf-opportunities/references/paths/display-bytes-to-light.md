# Display bytes to light

Problem: Turn bytes with the curve of a display (sRGB) into linear light as 32-bit numbers.

Search words: gamma

## Versions

- **A**: a table of 256 numbers
- **B** `ispc-056`: a polynomial, one value at a time
- **C**: the table, read with gathers. Needs AVX2.
- **D** `ispc-056`: the polynomial with 8 lanes. Needs AVX2.

## Go straight to

- size: any: **D** (`ispc-056`). Gain over A 3.9x, B 9.5-11x, C 2.2-2.6x.
  - On a processor without AVX2: **A**. Gain over B 2.5x.

## Notes

- Not exactly the same result: within a thousandth of the value; each byte comes back from its number.
