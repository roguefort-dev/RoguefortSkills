# Sum of magnitudes with a limit

Problem: Sum the magnitudes of a block of 64-bit numbers, or report that one of them is above a limit of all one bits.

Search words: l1 norm, absolute value, saturating

## Versions

- **A**: a test for each item; the first that is too large ends the loop
- **B**: a flag is cleared by a test for each item, the loop goes to its end
- **C** `opus-065`: the magnitudes are joined with OR and tested once after the loop
- **D** `opus-065`: the largest magnitude is kept and tested once after the loop
- **E** `ffmpeg-085` + `memchr-021`: the magnitudes are joined with OR and tested after every 64 items

## Go straight to

- rate: nearly all blocks fit: **C** (`opus-065`). Gain over A 2.4-7.4x, B 1.27-2.1x, D 0.99-2.3x, E 1.06-1.70x.
- rate: many blocks do not fit: **E** (`ffmpeg-085` + `memchr-021`). Gain over A 1.24-4.2x, B 1.07-119x, C 0.85-58x, D 0.85-132x. Slower than C in "sum of magnitudes, blocks of 4,096, half of the blocks do not fit, seen anywhere" (compiled with AVX-512), D in "sum of magnitudes, blocks of 4,096, half of the blocks do not fit, seen anywhere" (compiled with AVX-512).
- Anything else: **E** (`ffmpeg-085` + `memchr-021`), the best over all measured cases without special needs. Gain over A 1.24-4.4x.

## Notes

- See the path `difference-that-needs-one-more-bit` if differences are computed and stored.
- The OR is right only for a limit of the form 2^k - 1; for another limit keep the largest magnitude.
- The sum runs on after a number that is too large: it must not trap on overflow, and the smallest 64-bit number has no magnitude.
