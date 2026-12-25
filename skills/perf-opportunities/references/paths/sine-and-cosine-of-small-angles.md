# Sine and cosine of small angles

Problem: The sine and the cosine of angles in 64-bit floats that nearly always lie within an eighth of a turn.

Search words: sincos, small angle, trigonometry

## Versions

- **A**: two calls of the library for each angle
- **B** `filament-026`: a short series if the angle lies within an eighth of a turn, else the library. Not if all digits of a 64-bit float are needed.
- **C** `filament-026`: the series for 8 angles of a list at once without a test before; then the library for those that lie outside. Not if all digits of a 64-bit float are needed.
- **D** `volk-004`: one reduction to an eighth of a turn for any angle, two polynomials of full precision, sine and cosine chosen from them
- **E** `pffft-005`: the nearest of 4,096 entries of a sine table; the cosine stands a quarter further on. Not if three digits are not enough. Not if all digits of a 64-bit float are needed.
- **F** `libvips-033` + `pffft-005`: the same table with a line between two entries. Not if all digits of a 64-bit float are needed.

## Go straight to

- use: a list of angles; rate: at most 3 in 100 lie outside:
  - Compiled for plain x86-64: **E** (`pffft-005`). Gain over A 5.1-5.5x, B 2.3-2.5x, C 1.19-1.66x, D 4.9x, F 3.0x.
    - If three digits are not enough: **C** (`filament-026`). Gain over A 3.3-4.3x, B 1.52-1.90x, D 3.0-4.1x, F 1.82-2.5x.
      - If all digits of a 64-bit float are needed: **A**. Gain over D 0.91-0.96x.
  - Compiled with AVX-512 allowed: **C** (`filament-026`). Gain over A 4.3-9.2x, B 2.2-4.4x, D 1.80-4.1x, E 0.84-1.90x, F 2.6-5.8x. Slower than E in "lists of 256, 3% large" (compiled with AVX-512).
    - If all digits of a 64-bit float are needed: **D** (`volk-004`). Gain over A 2.3-2.4x.
- use: a list of angles; rate: 40 in 100 lie outside: **E** (`pffft-005`). Gain over A 11-14x, B 11-12x, C 10x, D 2.1-4.9x, F 3.0-3.1x.
  - If three digits are not enough:
    - Compiled for plain x86-64: **F** (`libvips-033` + `pffft-005`). Gain over A 3.7x, B 3.6x, C 3.3x, D 1.62x.
      - If all digits of a 64-bit float are needed: **D** (`volk-004`). Gain over A 2.3x.
    - Compiled with AVX-512 allowed: **D** (`volk-004`). Gain over A 6.6x, B 5.4x, C 4.7x, F 1.44x.
- use: each angle depends on the result before; rate: at most 3 in 100 lie outside: **E** (`pffft-005`). Gain over A 1.61-1.69x, B 1.66-1.69x, D 2.8-2.9x, F 1.71-1.97x.
  - If three digits are not enough: **A**. Gain over B 1.00-1.03x, D 1.66-1.77x, F 1.03-1.22x.
- use: each angle depends on the result before; rate: 40 in 100 lie outside: **E** (`pffft-005`). Gain over A 2.5-3.0x, B 2.6x, D 2.6x, F 1.64-1.85x.
  - If three digits are not enough: **F** (`libvips-033` + `pffft-005`). Gain over A 1.52-1.62x, B 1.39-1.59x, D 1.40-1.59x.
    - If all digits of a 64-bit float are needed:
      - Compiled for plain x86-64: **D** (`volk-004`). Gain over A 1.16x.
      - Compiled with AVX-512 allowed: **A**. Gain over D 1.05x.
- Anything else: **D** (`volk-004`), the best over all measured cases without special needs. Gain over A 0.57-6.6x. Slower than A in "each waits for the one before, all small" (compiled with AVX-512).

## Notes

- See the path `sine-and-cosine-of-every-angle` if angles of any size are the normal case.
- See the path `sine-and-cosine-of-angles` if the angles are 32-bit floats.
- See the path `sines-with-rare-large-angles` if only the sine is needed, in 32-bit floats.
- See the path `cosine-of-every-angle` if only the cosine is wanted, or the angles have any size.
- Put the library call of B and C into a function of its own that is not inlined. In earlier runs, where it stood in the loop, B was no faster than A with AVX-512 allowed.
- C works on groups of 8; the last angles of a list go the way of B.
- D is for moderate angles: the number of quarter turns must fit into 32 bits, and the error grows with it. E and F give wrong numbers for infinite and missing angles, and F also below minus 16 turns.
- Not exactly the same result: within the error of the method: D is right to about the last digit of a 64-bit float, B and C to eight digits, F to six, E to three.
