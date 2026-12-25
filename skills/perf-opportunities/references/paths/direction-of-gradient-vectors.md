# Direction of gradient vectors

Problem: Turn pairs of signed whole numbers x and y into an angle in 256 steps of a turn.

Search words: atan2, octant

## Versions

- **A**: the arc tangent of the library for each pair
- **B** `libvips-036`: a table of 256 entries, read with the upper 4 bits of x and y. Not if an angle must be right to a few steps.
- **C** `volk-050`: the smaller part divided by the larger one, a polynomial, then the result is moved to its eighth of the turn; no branches
- **D** `ffmpeg-070`: a table with an entry for each pair of values

## Go straight to

- size: parts of 8 bits: **D** (`ffmpeg-070`). Gain over A 14-36x, B 1.00-1.08x, C 0.96-4.1x.
- size: parts of 16 bits:
  - Compiled for plain x86-64: **B** (`libvips-036`). Gain over A 13-33x, C 6.2x.
    - If an angle must be right to a few steps: **C** (`volk-050`). Gain over A 2.1-5.4x.
  - Compiled with AVX-512 allowed: **C** (`volk-050`). Gain over A 15-38x, B 1.14-1.15x.
- Anything else: **C** (`volk-050`), the best over all measured cases without special needs. Gain over A 2.1-38x.

## Notes

- See the path `angle-of-two-floats` if x and y are floats.
- See the path `sector-of-a-gradient` if four directions are enough.
- B sees only the upper 4 bits: parts below 1/8 of their largest value can give an angle that is wrong by a quarter of a turn. Take it only if short vectors do not count, as with votes weighted by length.
- D takes 64 KB, which other data in the cache has to pay for. For parts of 16 bits its table would have 4 billion entries.
- Not exactly the same result: within one step for parts of 16 bits, the same for parts of 8 bits; but B is off by up to 18 steps for long vectors and by up to a quarter of a turn for short ones.
