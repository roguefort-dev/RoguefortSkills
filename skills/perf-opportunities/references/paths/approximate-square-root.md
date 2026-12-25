# Approximate square root

Problem: Compute sqrt(x) for many floats from 0 up when a small error is allowed.

Search words: rsqrt, newton

## Versions

- **A**: the root of the language
- **B** `ffx-019`: half the bits of the float are added to a constant. Not if errors of several percent are too much. Not if 0 or infinity may come. Not exact.
- **C** `volk-045`: x times the estimate of 1/sqrt(x), with one Newton step. Not if 0 or infinity may come. Not exact.

## Go straight to

- size: any: **B** (`ffx-019`). Gain over A 1.27-4.9x, C 1.50-4.4x.
  - If errors of several percent are too much:
    - Compiled for plain x86-64: **C** (`volk-045`). Gain over A 1.61-1.63x.
      - If 0 or infinity may come: **A**.
    - Compiled with AVX-512 allowed: **A**. Gain over C 1.18-1.22x.

## Notes

- See the path `one-over-the-root-of-many-numbers` if you divide by the root afterwards.
- See the path `approximate-reciprocal` if there is no root, only 1/x.
- C gives "not a number" for 0; B gives a small number above 0.
- Processors have an instruction for the exact root of several numbers at once: see whether the compiler already uses it before you give up digits.
- Very small numbers (denormals) go wrong in B and C.
- Not exactly the same result: within a relative error: B by some percent, C by a few units in the last places.
