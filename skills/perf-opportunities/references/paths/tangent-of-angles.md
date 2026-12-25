# Tangent of angles

Problem: The tangent of every angle of a list of 64-bit floats.

Search words: sincos, range reduction, trigonometry

## Versions

- **A**: the function of the library
- **B**: reduced to a quarter turn, one long polynomial, a reciprocal for every second quarter turn. Not if an error of three units in the last place is too large.
- **C**: as B with 4 lanes. Not if an error of three units in the last place is too large. Needs AVX2.
- **D** `highway-039`: as B, the polynomial as a tree. Not if an error of three units in the last place is too large.
- **E** `highway-039`: as D with 4 lanes. Not if an error of three units in the last place is too large. Needs AVX2.
- **F** `volk-049`: sine and cosine from one reduction, then their quotient. Not if an error of three units in the last place is too large.
- **G** `volk-049`: as F with 4 lanes. Not if an error of three units in the last place is too large. Needs AVX2.
- **H**: tangent of half the angle by a short polynomial, then 2u / (1 - u * u), and a second division for every second quarter turn. Not if an error of three units in the last place is too large.
- **I**: as H with 4 lanes. Not if an error of three units in the last place is too large. Needs AVX2.
- **J** `sleef-003`: as H, but top and bottom of the one quotient are exchanged instead of a second division. Not if an error of three units in the last place is too large.
- **K** `sleef-003`: as J with 4 lanes. Not if an error of three units in the last place is too large. Needs AVX2.
- **L** `sleef-003` + `highway-039`: as J, the polynomial as a tree. Not if an error of three units in the last place is too large.
- **M** `sleef-003` + `highway-039`: as L with 4 lanes. Not if an error of three units in the last place is too large. Needs AVX2.

## Go straight to

- shape: a list of angles:
  - Compiled for plain x86-64: **E** (`highway-039`). Gain over A 8.7-11x, B 3.8-4.1x, C 1.04-1.07x, D 2.6-2.8x, F 3.1-3.4x, G 1.04-1.06x, H 3.2-3.5x, I 1.02-1.04x, J 3.4-3.7x, K 0.94-1.10x, L 2.7-2.9x, M 0.97-1.10x.
    - If an error of three units in the last place is too large: **A**.
  - Compiled with AVX-512 allowed: **J** (`sleef-003`). Gain over A 13-14x, B 0.98-1.12x, C 1.33-1.44x, D 1.14-1.52x, E 1.20-1.33x, F 1.10-1.17x, G 1.28-1.41x, H 1.09-1.24x, I 1.25-1.37x, K 1.16-1.32x, L 0.97-1.13x, M 1.17-1.34x.
    - If an error of three units in the last place is too large: **A**.
- shape: each angle depends on the result before: **D** (`highway-039`). Gain over A 1.39-1.71x, B 1.44-1.85x, F 1.06-1.25x, H 1.43-1.73x, J 1.27-1.64x, L 1.08-1.25x.
  - If an error of three units in the last place is too large: **A**.
- Anything else: **A**, the best over all measured cases without special needs.

## Notes

- See the path `sine-and-cosine-of-every-angle` if sine and cosine are needed.
- See the path `cosine-of-every-angle` if only the cosine is needed.
- See the path `sine-and-cosine-of-angles` if the sine and the cosine are wanted, each for itself.
- The reductions were checked for angles up to about 1,000 turns; the error grows for far larger ones, where the library is right.
- Not exactly the same result: within about three units in the last place; the library (A) is off by about one.
