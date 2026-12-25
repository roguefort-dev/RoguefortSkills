# Magnitudes added in short runs

Problem: Add up the magnitudes of the 32-bit residuals of each part of a block; the largest possible magnitude is known.

Search words: rice, flac, widen, sum of absolute values

## Versions

- **A** `polars-070`: each magnitude is widened to 64 bits and added
- **B** `highway-073`: one 32-bit sum if the length of the part and the known number of bits prove that it cannot overflow, else 64 bits
- **C** `highway-073`: runs that are just short enough for a 32-bit sum; each run is added to a 64-bit total
- **D** `highway-073`: 32-bit lanes that are widened into the total before they can overflow
- **E**: the low and the high halves of the magnitudes are added in separate 32-bit lanes

## Go straight to

- size: parts of about 16 numbers: **B** (`highway-073`). Gain over A 0.94-1.35x, C 1.18-1.22x, D 1.54-1.58x, E 1.90-2.1x.
- size: parts of 64 numbers or more; shape: the sum of a part fits 32 bits: **B** (`highway-073`). Gain over A 1.08-2.4x, C 1.00-1.18x, D 0.94-1.47x, E 1.14-2.3x.
- size: parts of 256 numbers or more; shape: the sum of a part does not fit 32 bits: **D** (`highway-073`). Gain over A 1.03-1.79x, B 1.02-1.80x, C 0.79-3.0x, E 1.09-1.74x. Slower than C in "values below 2^25, parts of 256" (compiled for plain x86-64).
- Anything else: **B** (`highway-073`), the best over all measured cases without special needs. Gain over A 0.94-2.4x.

## Notes

- See the path `sum-of-a-list-of-whole-numbers` if the bytes themselves are added.
- B, C and D are wrong if a residual has more bits than was promised; A and E do not use the promise.
