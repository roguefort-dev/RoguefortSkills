# Hyperbolic sine and tangent

Problem: Compute the hyperbolic sine or tangent of 64-bit floats.

Search words: sinh, tanh, exp

## Versions

- **A**: the function of the library
- **B**: two exponentials with additional digits, since they nearly cancel near zero
- **C**: the same with 4 lanes. Needs AVX2.
- **D**: two plain exponentials. Not exact.
- **E**: two plain exponentials with 4 lanes. Not exact. Needs AVX2.
- **F**: one exponential and its reciprocal; a polynomial for numbers below 1
- **G**: the same with 4 lanes. Needs AVX2.
- **H** `sleef-005`: one exponential less one, from which the result follows with a division
- **I** `sleef-005`: the same with 4 lanes. Needs AVX2.
- **J** `sleef-005` + `highway-039`: one exponential less one, its polynomial evaluated as a tree
- **K** `sleef-005` + `highway-039`: the same with 4 lanes. Needs AVX2.
- **L** `volk-002`: a quotient of two short polynomials with limits (tangent only). Not exact.
- **M** `volk-002`: the same with 4 lanes (tangent only). Not exact. Needs AVX2.

## Go straight to

- use: hyperbolic sine of a list of numbers:
  - Compiled for plain x86-64: **K** (`sleef-005` + `highway-039`). Gain over A 7.6-8.2x, B 9.8-11x, C 3.7-3.9x, D 4.7-5.0x, E 1.45-1.53x, F 4.3-4.6x, G 1.32-1.41x, H 3.3-3.6x, I 1.11-1.15x, J 2.5-2.6x.
    - On a processor without AVX2: **J** (`sleef-005` + `highway-039`). Gain over A 3.1x, B 4.0x, D 1.88x, F 1.74-1.75x, H 1.35-1.36x.
  - Compiled with AVX-512 allowed: **H** (`sleef-005`). Gain over A 11x, B 3.2-3.3x, C 4.8-5.1x, D 1.39-1.45x, E 1.74-1.81x, F 1.32-1.33x, G 1.64-1.73x, I 1.35-1.41x, J 0.98-1.02x, K 1.22-1.27x.
- use: hyperbolic sine, each number depends on the result before: **J** (`sleef-005` + `highway-039`). Gain over A 1.16-1.36x, B 1.60-1.72x, D 1.07-1.31x, F 1.28-1.49x, H 1.24-1.46x.
- use: hyperbolic tangent of a list of numbers:
  - Compiled for plain x86-64: **M** (`volk-002`). Gain over A 16-29x, B 35-40x, C 13-15x, H 8.0-9.2x, I 2.3-2.9x, J 6.1-7.0x, K 2.2-2.6x, L 1.99-2.3x.
    - If the result must be exact: **K** (`sleef-005` + `highway-039`). Gain over A 7.3-11x, B 15-16x, C 5.8x, H 3.5-3.6x, I 1.05-1.13x, J 2.7-2.8x.
      - On a processor without AVX2: **J** (`sleef-005` + `highway-039`). Gain over A 2.6-4.2x, B 5.8x, H 1.32x.
  - Compiled with AVX-512 allowed: **L** (`volk-002`). Gain over A 17-37x, B 8.5-11x, C 14-18x, H 1.75-2.2x, I 2.5-3.1x, J 1.82-2.3x, K 2.1-2.7x, M 1.08-1.19x.
    - If the result must be exact: **H** (`sleef-005`). Gain over A 9.3-17x, B 4.9x, C 7.9-8.0x, I 1.40-1.42x, J 1.04x, K 1.22-1.24x.
- use: hyperbolic tangent, each number depends on the result before; size: numbers below 1:
  - Compiled for plain x86-64: **A**. Gain over B 4.2x, H 2.5x, J 1.69x, L 1.03x.
  - Compiled with AVX-512 allowed: **L** (`volk-002`). Gain over A 1.13x, B 3.8x, H 2.1x, J 1.62x.
    - If the result must be exact: **A**. Gain over B 3.3x, H 1.83x, J 1.44x.
- use: hyperbolic tangent, each number depends on the result before; size: numbers up to about 20: **L** (`volk-002`). Gain over A 2.5-2.8x, B 4.2-4.7x, H 2.3-2.6x, J 1.75-1.77x.
  - If the result must be exact: **J** (`sleef-005` + `highway-039`). Gain over A 1.39-1.59x, B 2.4-2.6x, H 1.29-1.48x.
- Anything else: **J** (`sleef-005` + `highway-039`), the best over all measured cases without special needs. Gain over A 0.59-16x. Slower than A in "each waits for the one before, tangent, numbers from 1e-9 to 1 in size: ns per number" (compiled for plain x86-64).

## Notes

- Checked for numbers up to 20 in size. For large ones the exponential overflows, and a tangent made from it becomes NaN: limit the input first (above about 20 the tangent is 1).
- Not exactly the same result: within a few units in the last place; D and E lose the digits of numbers near zero, L and M have only a few right digits.
