# Two to the power of x

Problem: 2 to the power of x for every 64-bit float of a list.

Search words: exp2, range reduction, exponent

## Versions

- **A**: the function of the library for base 2
- **B** `opus-053`: the function of the library for base e, of x times a constant. Not if an error of hundreds of units in the last place is too large.
- **C** `opus-053` + `highway-049`: an own polynomial for base e, of x times a constant. Not if an error of hundreds of units in the last place is too large. Not if the result may leave the normal numbers, or x may be NaN or infinite.
- **D** `opus-053` + `highway-049`: the same with 4 lanes. Not if an error of hundreds of units in the last place is too large. Not if the result may leave the normal numbers, or x may be NaN or infinite. Needs AVX2.
- **E** `highway-049`: an own polynomial for base e, the product formed with extra digits. Not if an error of one and a quarter units in the last place is too large. Not if the result may leave the normal numbers, or x may be NaN or infinite.
- **F** `highway-049`: the same with 4 lanes. Not if an error of one and a quarter units in the last place is too large. Not if the result may leave the normal numbers, or x may be NaN or infinite. Needs AVX2.
- **G** `highway-049` + `highway-039`: as E, the polynomial as a tree. Not if an error of one and a quarter units in the last place is too large. Not if the result may leave the normal numbers, or x may be NaN or infinite.
- **H** `highway-049` + `highway-039`: the same with 4 lanes. Not if an error of one and a quarter units in the last place is too large. Not if the result may leave the normal numbers, or x may be NaN or infinite. Needs AVX2.
- **I** `highway-049` + `sleef-019`: a polynomial made for base 2: x minus its nearest whole number needs no product. Not if an error of one and a quarter units in the last place is too large. Not if the result may leave the normal numbers, or x may be NaN or infinite.
- **J** `highway-049` + `sleef-019`: the same with 4 lanes. Not if an error of one and a quarter units in the last place is too large. Not if the result may leave the normal numbers, or x may be NaN or infinite. Needs AVX2.
- **K** `highway-049` + `sleef-019` + `highway-039`: as I, the polynomial as a tree. Not if an error of one and a quarter units in the last place is too large. Not if the result may leave the normal numbers, or x may be NaN or infinite.
- **L** `highway-049` + `sleef-019` + `highway-039`: the same with 4 lanes. Not if an error of one and a quarter units in the last place is too large. Not if the result may leave the normal numbers, or x may be NaN or infinite. Needs AVX2.
- **M** `highway-049` + `v8-083`: a table of 32 steps and a short polynomial. Not if an error of one and a quarter units in the last place is too large. Not if the result may leave the normal numbers, or x may be NaN or infinite.
- **N** `highway-049` + `v8-083`: the same with 4 lanes and a gather instruction. Not if an error of one and a quarter units in the last place is too large. Not if the result may leave the normal numbers, or x may be NaN or infinite. Needs AVX2.

## Go straight to

- shape: a list of numbers:
  - Compiled for plain x86-64: **L** (`highway-049` + `sleef-019` + `highway-039`). Gain over A 5.4-15x, B 5.5-6.0x, C 5.4-5.9x, D 1.39-1.57x, E 6.6-7.1x, F 1.62-1.81x, G 5.0-5.4x, H 1.54-1.67x, I 4.3-4.7x, J 1.06-1.17x, K 2.6-2.8x, M 4.3-4.6x, N 1.15-1.18x.
    - If an error of one and a quarter units in the last place is too large: **D** (`opus-053` + `highway-049`). Gain over A 3.4-11x, B 3.8-4.1x, C 3.7-4.0x.
      - If an error of hundreds of units in the last place is too large: **A**.
  - Compiled with AVX-512 allowed: **I** (`highway-049` + `sleef-019`). Gain over A 6.4-19x, B 8.6-9.2x, C 1.28-1.42x, D 1.73-1.83x, E 1.40-1.53x, F 1.88-2.0x, G 1.61-1.70x, H 1.86-1.98x, J 1.33-1.39x, K 1.07-1.13x, L 1.11-1.24x, M 3.2-3.5x, N 1.30-1.54x.
    - If an error of one and a quarter units in the last place is too large: **C** (`opus-053` + `highway-049`). Gain over A 4.5-15x, B 6.1-6.9x, D 1.26-1.38x.
      - If an error of hundreds of units in the last place is too large: **A**.
- shape: each x depends on the result before: **A**. Gain over B 1.10-1.47x, C 1.50-3.0x, E 1.57-3.2x, G 1.21-2.0x, I 1.33-2.6x, K 0.94-1.47x, M 1.01-1.88x.
- Anything else: **A**, the best over all measured cases without special needs.

## Notes

- See the path `exponential-of-array` if the base is e and a relative error of 0.0000001 is enough.
- The own versions add the whole part of x to the exponent bits: test for large, small and special x before, or bring x into range.
- Not exactly the same result: within about one unit in the last place; B, C and D far more for large x.
