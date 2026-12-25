# Angle from a cosine

Problem: The arc cosine of every float of a list.

Search words: acos, square root, trigonometry

## Versions

- **A**: the function acos of the library for each value
- **B** `bevy-071`: one line: a factor and a constant, times the root of 1 - x, mirrored for negative x. Not if an error of up to 0.016 radian is too large. Not exact.
- **C** `volk-050`: the argument is folded with the half-angle rule, then an odd polynomial. Not exact.
- **D** `speexdsp-029`: a polynomial fitted to the square of the angle, then a root. Not exact.
- **E** `libvips-033`: a table of about 1,000 points with mixing between two neighbours. Not if an error of up to 0.016 radian is too large. Not exact.

## Go straight to

- size: any: **B** (`bevy-071`). Gain over A 10-61x, C 2.1-3.2x, D 1.02-1.65x, E 5.1-9.8x.
  - If an error of up to 0.016 radian is too large: **D** (`speexdsp-029`). Gain over A 6.3-60x, C 1.91-2.1x.
    - If the result must be exact: **A**.

## Notes

- See the path `angle-below-a-limit` if the angle is only compared with a limit.
- Not exactly the same result: within the error of each formula: B is off by up to 0.009 radian, E by up to 0.016, D by about 0.00001, C by less than a millionth.
