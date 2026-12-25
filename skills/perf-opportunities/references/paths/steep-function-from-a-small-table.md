# Steep function from a small table

Problem: Work out a costly function that rises without limit towards zero, for each number of a list.

Search words: logarithm, singularity, approximation, log2

## Versions

- **A**: the series for each number
- **B** `speexdsp-019`: a table of 21 entries of the function times the root of x, straight lines between them, divided by the root at each use. Not if no simple factor is known that takes the steep part out.
- **C** `libvips-033`: a table of the function itself with 1,024 even steps and straight lines. Not exact.
- **D** `libvips-034`: exponent and top bits of the float pick one of 16 straight pieces for each power of two

## Go straight to

- size: any: **D** (`libvips-034`). Gain over A 12-209x, B 1.01-2.0x, C 1.01-2.3x.

## Notes

- See the path `power-curve-on-floats` if the function is a power.
- See the path `light-to-display-bytes` if the results are bytes.
- All three tables end at a border; above it a short formula takes over. Fit it so that there is no step at the border.
- Give the tables a length that the compiler knows: a test of the index at each use keeps the loop out of lanes.
- Zero, negative numbers and NaN must be set to the lowest valid number before the index is made.
- Not exactly the same result: within 1% of the value; C only above 0.1, below that it can be off by up to 89%.
