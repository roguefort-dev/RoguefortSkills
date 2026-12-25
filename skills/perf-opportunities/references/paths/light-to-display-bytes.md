# Light to display bytes

Problem: Turn linear light, as 32-bit numbers from 0 to 1, into bytes with the curve of a display (sRGB).

Search words: gamma, power

## Versions

- **A**: the power function for each value
- **B** `libvips-034`: exponent and top bits of the number choose a straight piece from a table
- **C** `libvips-034`: the same with a parabola for each piece
- **D** `libvips-033`: a table with 4,096 even steps, and a straight line between two entries
- **E** `libvips-034`: straight pieces with 8 lanes and gathers. Needs AVX2.
- **F** `libvips-034`: parabolas with 8 lanes and gathers. Needs AVX2.
- **G** `libvips-033`: even steps with 8 lanes and gathers. Needs AVX2.
- **H** `filament-028`: a rough logarithm and power from the bits of the number, 8 lanes, no table. Needs AVX2. Not exact.

## Go straight to

- size: any: **E** (`libvips-034`). Gain over A 12-13x, B 2.1-2.2x, C 2.3-2.5x, D 3.5-3.7x, F 1.47-1.48x, G 1.07-1.11x, H 1.00-1.12x.
  - On a processor without AVX2: **B** (`libvips-034`). Gain over A 5.7-6.0x, C 1.13x, D 1.77x.

## Notes

- See the path `display-bytes-to-light` if bytes must be turned into light.
- See the path `power-curve-on-floats` if the result stays a float.
- See the path `steep-function-from-a-small-table` if the result is a real number from a costly function.
- Even steps in D and G are the most exact of the tables, then the parabolas; straight pieces miss the nearest byte for a few values in a hundred. H can be wrong by more than one step.
- Not exactly the same result: within one step of a byte; only A gives the nearest byte almost always.
