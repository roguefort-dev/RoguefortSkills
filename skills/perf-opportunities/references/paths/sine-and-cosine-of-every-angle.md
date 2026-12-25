# Sine and cosine of every angle

Problem: The sine and the cosine of every angle of a list of 64-bit floats.

Search words: sincos, range reduction, trigonometry

## Versions

- **A**: two calls of the library
- **B** `volk-004` + `volk-049`: one reduction, both polynomials once, and both results selected from them
- **C** `sleef-002`: one polynomial for the sine and one for the cosine, each with its own reduction
- **D** `volk-049`: two separate functions, 4 lanes. Needs AVX2.
- **E** `volk-004` + `volk-049`: as B with 4 lanes. Needs AVX2.
- **F** `sleef-002`: as C with 4 lanes. Needs AVX2.

## Go straight to

- size: any:
  - Compiled for plain x86-64: **E** (`volk-004` + `volk-049`). Gain over A 10-12x, B 3.2x, C 4.3x, D 1.70-1.71x, F 1.23x.
    - On a processor without AVX2: **B** (`volk-004` + `volk-049`). Gain over A 3.3-3.7x, C 1.34-1.37x.
  - Compiled with AVX-512 allowed: **B** (`volk-004` + `volk-049`). Gain over A 17-20x, C 1.31x, D 2.4x, E 1.32x, F 1.63-1.64x.

## Notes

- See the path `cosine-of-every-angle` if only one of the two is needed.
- See the path `sine-and-cosine-of-angles` if the angles are 32-bit floats.
- See the path `sine-and-cosine-of-small-angles` if nearly all angles lie within an eighth of a turn.
- The reductions were checked for angles up to about 1,000 turns; the error grows for far larger ones, where the library is right.
- Not exactly the same result: within two or three units in the last place.
