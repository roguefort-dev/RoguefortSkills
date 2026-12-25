# One over the root of many numbers

Problem: Compute 1/sqrt(x) for many positive floats when a small error is allowed.

Search words: rsqrt, newton, normalize, reciprocal

## Versions

- **A**: the root and the division of the language
- **B** `wgn-010`: a straight line, one multiplication and one subtraction. Not if the numbers do not all lie near 1. Not if errors of several percent are too much. Not if an error of half a percent is too much. Not if three to four right digits are not enough. Not if 0 or infinity may come. Not exact.
- **C** `ffx-019`: half the bits of the float are subtracted from a constant. Not if errors of several percent are too much. Not if an error of half a percent is too much. Not if three to four right digits are not enough. Not if 0 or infinity may come. Not exact.
- **D** `ffx-019`: the same, then one Newton step. Not if an error of half a percent is too much. Not if three to four right digits are not enough. Not if 0 or infinity may come. Not exact.
- **E** `volk-045`: the estimate instruction of the processor. Not if three to four right digits are not enough. Not exact.
- **F** `volk-045`: the estimate, then one Newton step. Not if 0 or infinity may come. Not exact.
- **G** `volk-045`: the same, but the estimate is kept where x is 0 or infinity. Not exact.

## Go straight to

- shape: all numbers lie near 1 (0.6 to 1.1):
  - Compiled for plain x86-64: **E** (`volk-045`). Gain over A 7.0-8.3x, B 1.01-1.16x, C 1.01-1.26x, D 1.80-2.4x, F 2.1-2.5x, G 3.0-3.6x.
    - If three to four right digits are not enough: **F** (`volk-045`). Gain over A 3.3x, G 1.39-1.40x.
      - If 0 or infinity may come: **G** (`volk-045`). Gain over A 2.3-2.4x.
        - If the result must be exact: **A**.
  - Compiled with AVX-512 allowed: **C** (`ffx-019`). Gain over A 3.3-6.1x, B 1.00-1.28x, D 0.97-3.5x, E 0.92-1.52x, F 2.0-3.8x, G 2.3-4.3x.
    - If errors of several percent are too much: **E** (`volk-045`). Gain over A 3.3-4.0x, D 0.99-2.3x, F 2.1-2.5x, G 2.3-2.8x.
      - If three to four right digits are not enough: **F** (`volk-045`). Gain over A 1.58-1.60x, G 1.11-1.12x.
        - If 0 or infinity may come: **G** (`volk-045`). Gain over A 1.42-1.43x.
          - If the result must be exact: **A**.
- shape: numbers of any size: **E** (`volk-045`). Gain over A 3.3-8.4x, C 0.69-1.72x, D 0.99-2.4x, F 2.1-2.6x, G 2.3-3.6x. Slower than C in "1/sqrt(x), 256 numbers of 1e-6 to 1e6" (compiled with AVX-512).
  - If three to four right digits are not enough: **F** (`volk-045`). Gain over A 1.58-3.3x, G 1.11-1.41x.
    - If 0 or infinity may come: **G** (`volk-045`). Gain over A 1.40-2.4x.
      - If the result must be exact: **A**.
- Anything else: **A**, the best over all measured cases without special needs.

## Notes

- See the path `approximate-reciprocal` if there is no root, only 1/x.
- See the path `approximate-square-root` if the root itself is wanted.
- See the path `vectors-of-almost-length-one` if every number is close to 1.
- With 0 the Newton step gives "not a number" (F), and the version with bits gives a large number instead of infinity.
- The estimate differs a little between makers of processors: results are not the same on every machine.
- Very small numbers (denormals) go wrong in all versions but A.
- Not exactly the same result: within a relative error: B by up to about a tenth, C by some percent, D by less than one percent, E by some parts in 10,000, F and G by a few units in the last places.
