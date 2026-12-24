# Whole power with a varying exponent

Problem: A whole number raised to a small power that differs from value to value.

## Versions

- **A**: squaring with a test for each bit, out when none is left
- **B** `faust-031`: a fixed number of squarings, a selection for each bit
- **C** `cpython-015`: groups of three bits with a table for each base
- **D** `fmt-006`: the factors of two taken out, then a shift
- **E** `ppsspp-156`: a table of all results for small bases

## Go straight to

- use: many independent pairs; shape: any base, exponents of 2 and more are common: **B** (`faust-031`). Gain over A 1.87-26x, C 1.62-22x, D 2.4-28x.
- use: many independent pairs; shape: any base, the exponent is nearly always 1:
  - Compiled for plain x86-64: **C** (`cpython-015`). Gain over A 1.51-2.3x, B 1.76-2.4x, D 1.91-3.1x.
  - Compiled with AVX-512 allowed: **B** (`faust-031`). Gain over A 4.5-5.7x, C 2.8-3.0x, D 5.7-7.5x.
- use: many independent pairs; shape: bases below 16:
  - Compiled for plain x86-64: **E** (`ppsspp-156`). Gain over A 2.3-9.3x, B 2.3-3.1x, C 1.29-8.0x, D 3.7-10x.
  - Compiled with AVX-512 allowed: **B** (`faust-031`). Gain over A 5.7-26x, C 3.0-22x, D 8.0-28x, E 2.1-2.2x.
- use: each result goes into the next base: **C** (`cpython-015`). Gain over A 0.84-2.6x, B 0.87-9.5x, D 1.03-3.5x. Slower than A in "the same exponent for all, each result is part of the next base" (compiled for plain x86-64), B in "exponents spread evenly, each result is part of the next base" (compiled for plain x86-64).
- Anything else: **B** (`faust-031`), the best over all measured cases without special needs.

## Notes

- See the path `power-with-a-public-exponent` if the numbers are hundreds of bits long.
- B is right for exponents up to 31 and C up to 63; larger ones need more steps.
- E is right only for bases and exponents that the table holds: test for others.
- Results that are too large wrap in all versions.
