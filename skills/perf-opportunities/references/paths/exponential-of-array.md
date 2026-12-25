# Exponential of array

Problem: e to the power of x for every item of a list.

Search words: range reduction

## Versions

- **A**: the function of the library
- **B** `cmsisdsp-028`: the power of two is split off with a rounding function, and a polynomial does the rest. Not exact. Not if x can be very large or very small, infinite or not a number, and is not tested before.
- **C** `cmsisdsp-028` + `highway-049`: the same; adding a large constant rounds and builds the power of two. Not exact. Not if x can be very large or very small, infinite or not a number, and is not tested before.
- **D** `cmsisdsp-028` + `highway-049` + `highway-039`: the same, with the polynomial evaluated in pairs. Not exact. Not if x can be very large or very small, infinite or not a number, and is not tested before.
- **E** `v8-083` + `highway-049`: a table of 2,048 steps and a polynomial of a few terms. Not exact. Not if x can be very large or very small, infinite or not a number, and is not tested before.
- **F** `cmsisdsp-028` + `highway-049`: the polynomial for 32-bit floats. Not exact. Not if x can be very large or very small, infinite or not a number, and is not tested before.

## Go straight to

- size: 64-bit floats; use: a list:
  - Compiled for plain x86-64: **E** (`v8-083` + `highway-049`). Gain over A 3.0x, B 2.2x, C 1.61-1.66x, D 1.24-1.27x.
    - If the result must be exact: **A**.
  - Compiled with AVX-512 allowed: **C** (`cmsisdsp-028` + `highway-049`). Gain over A 7.4-7.6x, B 2.3-2.4x, D 1.09-1.10x, E 1.33-1.37x.
    - If the result must be exact: **A**.
- size: 64-bit floats; use: each result feeds the next: **D** (`cmsisdsp-028` + `highway-049` + `highway-039`). Gain over A 1.09-1.21x, B 1.26-1.43x, C 1.33-1.50x, E 1.11-1.15x.
  - If the result must be exact: **A**.
- size: 32-bit floats; use: a list: **F** (`cmsisdsp-028` + `highway-049`). Gain over A 2.5-9.8x.
  - If the result must be exact: **A**.
- size: 32-bit floats; use: each result feeds the next: **A**. Gain over F 1.24-1.50x.
- Anything else: **A**, the best over all measured cases without special needs.

## Notes

- See the path `two-to-the-power-of-x` if the base is 2, or an error of about one unit in the last place is needed.
- B to F write the exponent bits directly: outside the range of normal numbers the result is wrong without any sign of it.
- Not exactly the same result: within a relative error of 0.0000001 for 64-bit floats and 0.000003 for 32-bit floats, for x between -80 and 80.
