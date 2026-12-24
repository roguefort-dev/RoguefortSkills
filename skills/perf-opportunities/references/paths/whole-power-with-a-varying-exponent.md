# Whole power with a varying exponent

Problem: A whole number raised to a small power that differs from value to value.

## Versions

- **A**: squaring with a test for each bit, out when none is left
- **B** `faust-031`: a fixed number of squarings, a selection for each bit
- **C** `cpython-015`: groups of three bits with a table for each base
- **D** `fmt-006`: the factors of two taken out, then a shift
- **E** `ppsspp-156`: a table of all results for small bases

## Go straight to

- many independent pairs: **B** (`faust-031`). Faster than A 1.87-26x, C 1.62-22x, D 2.4-28x.
- bases below 16, build without AVX2: **E** (`ppsspp-156`). Faster than A 2.3-9.3x, B 2.3-3.1x, C 1.29-8.0x, D 3.7-10x.
- each result goes into the next base, or the exponent is nearly always 1: **C** (`cpython-015`). Faster than A 0.84-2.6x, B 0.87-9.5x, D 1.03-3.5x. Slower in some cases than A (most in "the same exponent for all, each result is part of the next base", plain x86-64), B (most in "exponents spread evenly, each result is part of the next base", plain x86-64).
