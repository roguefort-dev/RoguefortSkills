# Cosine of every angle

Problem: The cosine of every angle of a list of 64-bit floats.

Search words: trigonometry, range reduction, sincos

## Versions

- **A**: the function of the library
- **B**: the angle is reduced to a quarter turn, then a branch to one of two polynomials
- **C** `volk-049`: both polynomials are computed and one is selected
- **D** `volk-049` + `cmsisdsp-028`: the same, with an exact product in the reduction in place of a constant in several parts
- **E** `volk-049` + `highway-039`: both polynomials, each evaluated as a tree
- **F** `sleef-002`: the angle is reduced to a half turn with a shift, so that one polynomial serves all
- **G** `sleef-002` + `highway-039`: the same, the polynomial as a tree
- **H** `ffmpeg-035`: one step of reduction and a short polynomial. Not if an error of a millionth is too large.
- **I** `volk-049`: as C with 4 lanes. Needs AVX2.
- **J** `volk-049` + `cmsisdsp-028`: as D with 4 lanes. Needs AVX2.
- **K** `volk-049` + `highway-039`: as E with 4 lanes. Needs AVX2.
- **L** `sleef-002`: as F with 4 lanes. Needs AVX2.
- **M** `sleef-002` + `highway-039`: as G with 4 lanes. Needs AVX2.
- **N** `ffmpeg-035`: as H with 4 lanes. Not if an error of a millionth is too large. Needs AVX2.

## Go straight to

- shape: a list of angles:
  - Compiled for plain x86-64: **N** (`ffmpeg-035`). Gain over A 18-30x, B 22-35x, C 7.0-11x, D 9.9-15x, E 6.6-9.7x, F 6.5-9.4x, G 5.9-8.6x, H 2.2-3.2x, I 2.3-3.4x, J 2.4-3.6x, K 2.4-3.5x, L 1.86-2.7x, M 1.95-2.8x.
    - If an error of a millionth is too large: **L** (`sleef-002`). Gain over A 9.8-12x, B 12-13x, C 3.8-3.9x, D 5.3-5.5x, E 3.5-3.6x, F 3.4-3.5x, G 3.1-3.2x, I 1.22-1.26x, J 1.30-1.32x, K 1.26-1.29x, M 1.03-1.05x.
      - On a processor without AVX2: **F** (`sleef-002`). Gain over A 2.8-3.5x, B 3.3-3.7x, C 1.09-1.14x, D 1.54-1.59x, E 1.02-1.03x, G 0.91-0.92x.
  - Compiled with AVX-512 allowed: **H** (`ffmpeg-035`). Gain over A 19-36x, B 11-23x, C 1.83-2.9x, D 1.90-2.9x, E 1.95-2.9x, F 1.41-2.1x, G 1.67-2.5x, I 2.3-3.7x, J 2.5-3.8x, K 2.5-3.8x, L 1.93-3.0x, M 2.1-3.1x, N 1.06-1.30x.
    - If an error of a millionth is too large: **F** (`sleef-002`). Gain over A 14-17x, B 7.7-11x, C 1.30-1.34x, D 1.35-1.37x, E 1.35-1.40x, G 1.17-1.19x, I 1.66-1.73x, J 1.75-1.79x, K 1.74-1.77x, L 1.37-1.39x, M 1.46-1.47x.
- shape: each angle depends on the result before: **H** (`ffmpeg-035`). Gain over A 1.50-1.91x, B 1.41-1.60x, C 1.49-1.62x, D 1.57-1.79x, E 1.35-1.36x, F 1.85-1.89x, G 1.37-1.49x.
  - If an error of a millionth is too large: **E** (`volk-049` + `highway-039`). Gain over A 1.11-1.42x, B 1.05-1.18x, C 1.10-1.19x, D 1.16-1.32x, F 1.37-1.40x, G 1.01-1.10x.
- Anything else: **F** (`sleef-002`), the best over all measured cases without special needs. Gain over A 0.81-17x. Slower than A in "each waits for the one before, angles within one turn: ns per number" (compiled with AVX-512).

## Notes

- See the path `sine-and-cosine-of-every-angle` if the sine is needed too.
- See the path `sine-and-cosine-of-angles` if both the sine and the cosine are wanted, in 32-bit floats.
- See the path `sine-and-cosine-of-small-angles` if the sine is wanted too, and nearly all angles lie within an eighth of a turn.
- The reductions were checked for angles up to about 1,000 turns; the error grows for far larger ones, where the library is right.
- Not exactly the same result: within two or three units in the last place; H and N are off by up to a millionth.
