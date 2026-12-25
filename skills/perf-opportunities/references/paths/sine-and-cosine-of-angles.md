# Sine and cosine of angles

Problem: The sine and the cosine of every angle of a list of 32-bit floats.

Search words: sincos, range reduction, trigonometry

## Versions

- **A**: two calls of the library for each angle
- **B**: one call of the library that gives both
- **C** `pffft-005`: the angle becomes a whole number of 32 bits for one turn; its upper bits choose the nearest of 1,024 entries of a sine table, and the cosine stands a quarter further on. Not exact.
- **D** `pffft-005`: the same table with a line between two entries. Not exact.
- **E** `volk-049`: two functions with 8 lanes, each with its own reduction to an eighth of a turn, polynomial and choice of the sign. Needs AVX2.
- **F** `volk-004` + `volk-049`: one function with 8 lanes: one reduction, both polynomials once, sine and cosine selected from them. Needs AVX2.
- **G** `filament-028`: 8 lanes, a parabola with one correction for each of the two. Not exact. Needs AVX2.
- **H** `pffft-005`: an oscillator adds a fixed whole number to its phase, and the phase chooses the table entry; no angle is made. Not exact. Not if the angles do not grow by a fixed step.

## Go straight to

- use: a list of any angles: **G** (`filament-028`). Gain over A 41-67x, B 44-72x, C 4.6-4.7x, D 7.7-7.9x, E 2.4-2.5x, F 1.36-1.44x.
  - If the result must be exact: **F** (`volk-004` + `volk-049`). Gain over A 29-49x, B 31-53x, E 1.70-1.75x.
    - On a processor without AVX2: **A**. Gain over B 1.06-1.10x.
- use: an oscillator whose angle grows by a fixed step:
  - Compiled for plain x86-64: **H** (`pffft-005`). Gain over A 10x, F 1.13x.
    - If the result must be exact: **F** (`volk-004` + `volk-049`). Gain over A 9.1x.
      - On a processor without AVX2: **A**.
  - Compiled with AVX-512 allowed: **F** (`volk-004` + `volk-049`). Gain over A 18x, H 1.33x.
- Anything else: **A**, the best over all measured cases without special needs.

## Notes

- See the path `sine-and-cosine-of-every-angle` if the angles are 64-bit floats.
- See the path `sine-and-cosine-of-small-angles` if nearly all angles are small and 64-bit floats.
- See the path `sum-of-many-sine-components` if each angle grows by a fixed step.
- See the path `cosine-of-every-angle` if only the cosine is wanted, in 64-bit floats.
- See the path `tangent-of-angles` if the tangent is wanted.
- The errors were checked for angles up to about 1,000 turns. E, F and G lose digits for far larger ones; infinite and missing numbers were not tested.
- E, F and G also use fused multiply-add.
- Without AVX2, C and D are the fast ways if their error is allowed.
- In H the step is rounded to a whole number, so the pitch is off by a tiny part of a turn for each step.
- The errors are absolute: a sine or cosine close to zero has fewer right digits.
- Not exactly the same result: within the error of the method: E and F are right to about the last digit of a 32-bit float, D to five digits, C, G and H to two or three.
