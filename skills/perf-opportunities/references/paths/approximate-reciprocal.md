# Approximate reciprocal

Problem: Compute 1/x for many floats when a small error is allowed.

Search words: rcp, newton

## Versions

- **A**: the division of the language
- **B** `ffx-019`: the bits of the float are subtracted from a constant. Not if errors of several percent are too much. Not if an error of one or two percent is too much. Not if three to four right digits are not enough. Not if 0 or infinity may come. Not exact.
- **C** `ffx-019`: the same, then one Newton step. Not if an error of one or two percent is too much. Not if three to four right digits are not enough. Not if 0 or infinity may come. Not exact.
- **D** `volk-045`: the estimate instruction of the processor. Not if three to four right digits are not enough. Not exact.
- **E** `volk-045`: the estimate, then one Newton step. Not if 0 or infinity may come. Not exact.
- **F** `volk-045`: the same, but the estimate is kept where x is 0 or infinity. Not exact.

## Go straight to

- size: any: **D** (`volk-045`). Gain over A 1.25-3.0x, B 0.69-1.78x, C 1.01-1.67x, E 1.29-1.60x, F 1.62-2.6x. Slower than B in "1/x, 256 numbers of 0.6 to 1.1" (compiled with AVX-512).
  - If three to four right digits are not enough: **E** (`volk-045`). Gain over A 0.94-1.91x, F 1.25-1.66x.
    - If 0 or infinity may come:
      - Compiled for plain x86-64: **F** (`volk-045`). Gain over A 1.12-1.17x.
        - If the result must be exact: **A**.
      - Compiled with AVX-512 allowed: **A**. Gain over F 1.30-1.43x.

## Notes

- See the path `one-over-the-root-of-many-numbers` if the root of x is divided through.
- With 0 the Newton step gives "not a number" (E), and the version with bits gives a large number instead of infinity.
- Very small numbers (denormals), and numbers so large that 1/x is one, go wrong in all versions but A.
- The estimate differs a little between makers of processors: results are not the same on every machine.
- Not exactly the same result: within a relative error: B by up to about a tenth, C by about 2%, D by some parts in 10,000, E and F by a few units in the last places.
